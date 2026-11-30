"""Syndrome-grouped decoder selection and held-out failure-criterion calibration."""
import argparse
from collections import defaultdict
from hashlib import sha256
import gzip
import json
from pathlib import Path

import numpy as np
import pandas as pd
from analyze_degeneracy_cutoff import isotonic_fit

SOURCE=Path('results/degeneracy-cutoff')
OUT=Path('results/tuned-cutoff')
KEY=['population','code','p','family']
SINGLE=['D','D0','R','H','logM','sw','Dsyn','class_risk','J','depth']
JOINT={'D+J':('D','J'),'D0+J':('D0','J')}
ENDPOINTS=['invalid','error']

def read(path):
    with gzip.open(path,'rt') as stream:return list(map(json.loads,stream))

def stable_folds(rows):
    labels=sorted({r['s'] for r in rows},key=lambda x:sha256(('cutoff-12/'+x).encode()).digest())
    return {s:i%4 for i,s in enumerate(labels)}

def features(r,pop,eq):
    f=r['f'];iid=pop.startswith('bb-iid')
    scores={k:f.get(k,np.nan) if not iid or k=='D0' else np.nan for k in SINGLE}
    scores['sw']=sum(b.bit_count() for b in bytes.fromhex(r['s']))
    if not iid:
        scores['class_risk']=max(0.,1-max(f['pi'].values()))
        v=f['bit_random_valid']
        if v is not None:scores['Dsyn']=max(0.,-np.log2(v))
    if r['kind']!='exact-pauli':
        d,j=eq[r['code'],r['kind']=='flagged',r['s']]
        scores.update(J=j,depth=999 if d<0 else d)
    return scores

def prob_loss(y,p):
    return p*p+(1-2*p)*y

def fit_score(name,x,y,w,tr,te):
    base=np.average(y[tr],weights=w[tr])
    if name=='constant':return np.full(te.sum(),base)
    def mono(score,t,e):
        knots,heights=isotonic_fit(x[score][t],y[t],w[t])
        return np.interp(x[score][e],knots,heights)
    if name not in JOINT:return mono(name,tr,te)
    score,key=JOINT[name]
    # Fit separate monotone curves for obstructed and open syndromes.
    # Unseen stratum falls back to the score-only training curve.
    obstructed=x[key]>0
    pred=mono(score,tr,te)
    for g in (obstructed,~obstructed):
        if (tr&g).any() and (te&g).any():
            pred[g[te]]=mono(score,tr&g,te&g)
    return pred

def auc(x,y,w):
    _,ix=np.unique(np.round(x,10),return_inverse=True)
    pos=np.bincount(ix,w*y);neg=np.bincount(ix,w*(1-y))
    den=pos.sum()*neg.sum()
    return np.sum(pos*(np.cumsum(neg)-neg/2))/den if den>1e-13 else np.nan

def risks(r,draws,actual):
    valid=[z is not None for z,t in draws]
    err=[int(z!=r['actual']) if actual else 1-r['f']['pi'].get(z,0.) for z,t in draws]
    return [1-np.mean(valid),np.clip(np.mean(err),0,1),np.mean([t for z,t in draws])]

def tail_threshold(x,y,w):
    """Maximize sensitivity minus false-positive rate; prefer smaller admission on ties."""
    grid,ix=np.unique(np.round(x,10),return_inverse=True)
    pos=np.bincount(ix,w*y);neg=np.bincount(ix,w*(1-y))
    if min(pos.sum(),neg.sum())<1e-12:
        return np.inf
    advantage=np.cumsum((pos/pos.sum()-neg/neg.sum())[::-1])
    if advantage.max()<1e-12:
        return np.inf
    return grid[::-1][np.flatnonzero(advantage>=advantage.max()-1e-12)[0]]


def evaluate(rows,opts,folds,pop,meta,eq,store):
    w=np.array([r['weight'] for r in rows])
    fold=np.array([folds[r['s']] for r in rows])
    configs=list(opts[0])
    val=np.array([[risks(r,opts[i][cfg],pop.startswith('bb-iid')) for i,r in enumerate(rows)] for cfg in configs])
    obs=pd.DataFrame([features(r,pop,eq) for r in rows])
    if pop=='bb-iid':
        cohorts=[(pop,np.ones(len(w),bool)),('bb-iid-certified',obs.D0.notna().to_numpy())]
    else:cohorts=[(pop,np.ones(len(w),bool))]
    for target,endpoint in enumerate(ENDPOINTS):
        avg_all=np.average(val,axis=1,weights=w)
        chosen=min(range(len(avg_all)),key=lambda j:(round(avg_all[j,target],12),round(avg_all[j,1-target],12),round(avg_all[j,2],9),j))
        store['refit'].append(dict(**meta,population=pop,target=endpoint,config=configs[chosen],
            n=len(w),fit_invalid=avg_all[chosen,0],fit_error=avg_all[chosen,1],fit_sweeps=avg_all[chosen,2]))
        settings=np.zeros((2,len(w)),int)
        selected={}
        for fold_id in np.unique(fold):
            tr=fold!=fold_id;te=~tr
            if not tr.any():return
            avg=np.average(val[:,tr,:],axis=1,weights=w[tr])
            best=min(range(len(avg)),key=lambda j:(round(avg[j,target],12),round(avg[j,1-target],12),round(avg[j,2],9),j))
            selected[fold_id]=best
            settings[1,te]=best
            for j,cfg in enumerate(configs):
                store['grid'].append(dict(**meta,population=pop,target=endpoint,fold=fold_id,
                    config=cfg,selected=j==best,train_rows=tr.sum(),test_rows=te.sum(),
                    train_invalid=avg[j,0],train_error=avg[j,1],train_sweeps=avg[j,2]))
        for variant,indices in zip(('default','tuned'),settings):
            held=val[indices,np.arange(len(w))]
            for cohort,mask in cohorts:
                if len(set(fold[mask]))<2:continue
                x={k:obs[k].to_numpy() for k in SINGLE if obs.loc[mask,k].notna().all()}
                names=['constant',*x,*[k for k,(s,j) in JOINT.items() if s in x and j in x]]
                preds={n:np.full(len(w),np.nan) for n in names+['train-selected']}
                choices={}
                for fold_id in np.unique(fold[mask]):
                    tr=mask&(fold!=fold_id);te=mask&(fold==fold_id)
                    j=0 if variant=='default' else selected[fold_id]
                    y=val[j,:,target]
                    best=None;bestloss=np.inf
                    for n in names:
                        preds[n][te]=fit_score(n,x,y,w,tr,te)
                        loss=0.
                        for fi in np.unique(fold[tr]):
                            it=tr&(fold!=fi);iv=tr&(fold==fi)
                            if not it.any():
                                loss=np.inf;break
                            pred=fit_score(n,x,y,w,it,iv)
                            loss+=np.dot(w[iv],prob_loss(y[iv],pred))
                        if best is None or loss<bestloss-1e-12:
                            bestloss=loss;best=n
                    if variant=='tuned':
                        for n in x:
                            threshold=tail_threshold(x[n][tr],y[tr],w[tr])
                            sel=te&(np.round(x[n],10)>=threshold)
                            store['cutoffs'].append(dict(**meta,population=cohort,target=endpoint,
                                fold=fold_id,criterion=n,threshold=threshold,config=configs[j],
                                weight=sum(w[te]),admitted=sum(w[sel]),fail=w[te]@y[te],
                                hit=w[sel]@y[sel]))
                    choices[fold_id]=best
                    preds['train-selected'][te]=preds[best][te]
                obs_y=held[mask,target];weights=w[mask]
                base=dict(**meta,population=cohort,target=endpoint,variant=variant)
                risk=np.average(held[mask],axis=0,weights=weights)
                default=val[0,mask,:]
                delta=held[mask,target]-default[:,target]
                # Fixed-fit paired cluster SE; repeated draws of one syndrome share a cluster.
                labels=[r['s'] for r,m in zip(rows,mask) if m]
                _,idx=np.unique(labels,return_inverse=True);ng=len(set(labels))
                cluster=np.bincount(idx,weights=weights*(delta-np.average(delta,weights=weights)))
                se=np.sqrt(ng/(ng-1)*np.sum(cluster**2))/weights.sum() if ng>1 else np.nan
                store['risks'].append(dict(**base,n=int(mask.sum()),syndromes=ng,
                    scored_fraction=w[mask].sum()/sum(w),invalid=risk[0],error=risk[1],sweeps=risk[2],
                    paired_delta=np.average(delta,weights=weights),paired_cluster_se=se))
                for n,v in preds.items():
                    p=v[mask]
                    base_loss=prob_loss(obs_y,preds['constant'][mask])
                    loss=prob_loss(obs_y,p)
                    store['ranking'].append(dict(**base,criterion=n,n=len(p),brier=np.average(loss,weights=weights),
                        gain=np.average(base_loss-loss,weights=weights),auc=auc(p,obs_y,weights)))
                if variant=='tuned':
                    for i in np.flatnonzero(mask):
                        store['oof'].append(dict(**base,id=rows[i]['id'],s=rows[i]['s'],weight=w[i],fold=fold[i],
                            config=configs[indices[i]],invalid=held[i,0],error=held[i,1],sweeps=held[i,2],
                            selected_criterion=choices[fold[i]],**{n:round(v[i],10) for n,v in preds.items()}))

def main(file):
    prefix,source=file.name.split('-',1)
    refs={(r['code'],r['p'],r['id']):r for r in read(SOURCE/source)}
    eq=pd.read_csv(SOURCE/'equitable.csv',dtype={'s':str}).set_index(['code','reduced','s'])
    lookup={k:tuple(v) for k,v in zip(eq.index,eq[['first','pins_exact']].to_numpy())}
    buckets=defaultdict(list)
    for code,p,shot,configs in read(file):
        r=refs[code,p,shot]
        for family,opt in configs.items():
            assert next(iter(opt))=='default'
            if not (prefix=='marginal' and r['kind']=='bb-iid'):
                buckets[r['kind'],code,p,family].append((r,opt))
            if r['kind']=='bb-iid' and r['error_w']<=4:
                buckets['bb-weight4',code,p,family].append((r,opt))
    out=defaultdict(list)
    for (pop,code,p,family),pairs in buckets.items():
        rows,opts=zip(*pairs)
        folds=stable_folds([r for r in refs.values() if r['code']==code and r['p']==p])
        evaluate(rows,opts,folds,pop,dict(code=code,p=p,family=family),lookup,out)
    dest=OUT/'analysis';dest.mkdir(exist_ok=True)
    for name,data in out.items():
        pd.DataFrame(data).to_csv(dest/(file.name[:-9]+'-'+name+'.csv.gz'),index=False,float_format='%.12g')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('file',type=Path);main(p.parse_args().file)
