"""Tabulate the cutoff study or query an arbitrary half-open score interval."""
import argparse
import gzip
import json
from pathlib import Path

import numpy as np
import pandas as pd

OUT=Path('results/degeneracy-cutoff')
SCORES=['D','D0','R','H','logM','sw','Dsyn','class_risk']
EDGES=[0,.5,1,2,4,8,16,np.inf]
KEYS=['population','code','p','method']
STAGES=[0,1,2,4,8]


def observations(code=None,rate=None):
    for file in sorted(OUT.glob('*.jsonl.gz')):
        with gzip.open(file,'rt') as stream:
            for row in map(json.loads,stream):
                if (code is not None and row['code']!=code) or (rate is not None and row['p']!=rate):
                    continue
                f=row['f']
                cohorts=[row['kind']]
                if row['kind']=='bb-iid':
                    cohorts=['bb-iid']
                    if row['error_w']<=4:
                        cohorts+=['bb-weight4']
                for pop in cohorts:
                    actual=pop=='bb-iid'
                    scores={a:f.get(a,np.nan) if not actual or a=='D0' else np.nan for a in SCORES}
                    if f and not actual:
                        v=f['bit_random_valid']
                        scores['Dsyn']=max(0.,-np.log2(v)) if v is not None and v>0 else np.nan
                        scores['class_risk']=max(0.,1-max(f['pi'].values()))
                    base=dict(population=pop,code=row['code'],p=row['p'],weight=row['weight'],
                              id=row['id'],s=row['s'],m=row.get('m'),**scores)
                    for method,draws in row['runs'].items():
                        invalid=np.array([label is None for label,stage,steps in draws])
                        loss=np.array([label!=row['actual'] if actual else 1-f['pi'].get(label,0.)
                                       for label,stage,steps in draws])
                        stage=np.array([r[1] for r in draws],dtype=float)
                        work=np.array([r[2] for r in draws])
                        max_stage={'Beam':4,'PriorTilt':8,'Relay':8,'BPGD':6 if row['code']=='color' else 8}.get(method,50)
                        yield dict(**base,method=method,invalid=invalid.mean(),error=np.clip(loss.mean(),0,1),
                                   stage=stage.mean(),work=work.mean(),**{'after'+str(j):float(np.mean(stage>j))
                                   if j<=max_stage and np.isfinite(stage[0]) else np.nan for j in STAGES})
                    if actual:
                        continue
                    for stem in ('map','tie','random','class-product'):
                        if stem=='class-product':
                            good=success=2.**-f['D']
                        else:
                            good=f['bit_'+stem+'_valid'];success=f['bit_'+stem+'_success']
                        if good is not None:
                            yield dict(**base,method=stem,invalid=np.clip(1-good,0,1),error=np.clip(1-success,0,1),
                                       stage=np.nan,work=np.nan)


def avg(x,w):
    return np.average(x,weights=w)


def midrank(x,w):
    value,ix=np.unique(np.round(x,10),return_inverse=True)
    size=np.bincount(ix,weights=w,minlength=len(value))
    return (np.cumsum(size)-size/2)[ix]


def correlation(x,y,w):
    a=midrank(x,w);b=midrank(y,w)
    a-=avg(a,w);b-=avg(b,w)
    norm=np.sqrt(avg(a*a,w)*avg(b*b,w))
    return avg(a*b,w)/norm if norm>1e-15 else np.nan


def summarize(g,total):
    w=g.weight.to_numpy();rate=avg(g.invalid,w)
    v=dict(rows=len(g),syndromes=g.s.nunique(),mass=w.sum()/total,invalid=rate,error=avg(g.error,w))
    for col in ['stage','work']+['after'+str(j) for j in STAGES]:
        if g[col].notna().all():
            v[col]=avg(g[col],w)
    for col in ['invalid','stage']:
        y=g[col].to_numpy()
        if np.isfinite(y).all():
            order=np.argsort(y)
            cum=np.cumsum(w[order])/w.sum()
            a,b=np.searchsorted(cum,[.1,.9])
            v[col+'_q10']=y[order][a];v[col+'_q90']=y[order][b]
            v[col+'_sd']=np.sqrt(avg((y-avg(y,w))**2,w))
    if g.population.iloc[0] not in ('exact','exact-pauli') and len(g)>1:
        # IID conditional strata or random half patterns. All policy seeds for one draw share a cluster.
        v['invalid_se']=np.std(g.invalid,ddof=1)/np.sqrt(len(g))
    return v


def write_tables(df):
    bins=[];levels=[];assoc=[];population=[];thresholds=[];homogeneity=[]
    for keys,g in df.groupby(KEYS,sort=False):
        base=dict(zip(KEYS,keys));total=g.weight.sum()
        score='D0' if keys[0]=='bb-iid' else 'D'
        population.append(dict(**base,score_known=float(g.loc[g[score].notna(),'weight'].sum()/total),
                               **summarize(g,total)))
        known=g[g[score].notna()]
        if known.empty:
            continue
        for j,group in known.groupby(np.searchsorted(EDGES[1:],known[score],side='right')):
            bins.append(dict(**base,score=score,lo=EDGES[j],hi=EDGES[j+1],**summarize(group,total)))
        # Within-bin variation of case-level risk or mean censored stage under policy randomness.
        bin_id=np.searchsorted(EDGES[1:],known[score],side='right')
        for col in ['invalid','error','stage']:
            y=known[col].to_numpy();w=known.weight.to_numpy()
            if not np.isfinite(y).all():
                continue
            var=avg((y-avg(y,w))**2,w)
            if var<1e-15:
                continue
            for partition,group_ids in [('fixed',bin_id),('score-1e-10',np.round(known[score],10))]:
                within=0.;prev=None;reversals=0;inspected=0
                for _,block in known.groupby(group_ids):
                    mean=avg(block[col],block.weight)
                    within+=(block.weight*(block[col]-mean)**2).sum()/w.sum()
                    if block.weight.sum()>=.01*total:
                        if prev is not None:
                            reversals+=int(mean<prev-1e-9);inspected+=1
                        prev=mean
                homogeneity.append(dict(**base,score=score,endpoint=col,partition=partition,
                                        unexplained=within/var,adjacent_drops=reversals,comparisons=inspected))
        for a,t in [('D',.5),('D',1.),('D',2.),('D',4.),('D0',1e-8)]:
            mask=g[a].notna()
            if not mask.any():
                continue
            selected=g[mask & (g[a]>=t)]
            allfail=(g.invalid*g.weight).sum();sel_fail=(selected.invalid*selected.weight).sum()
            unknown=g[~mask];miss_fail=(unknown.invalid*unknown.weight).sum()
            thresholds.append(dict(**base,score=a,threshold=t,known_mass=g.loc[mask,'weight'].sum()/total,
                                   mass=selected.weight.sum()/total,invalid=sel_fail/selected.weight.sum() if len(selected) else np.nan,
                                   recall_lower=sel_fail/allfail if allfail else np.nan,
                                   recall_upper=(sel_fail+miss_fail)/allfail if allfail else np.nan))
        if keys[0]=='flagged':
            for m,group in known.groupby('m'):
                levels.append(dict(**base,m=int(m),D=group.D.iloc[0],**summarize(group,total)))
        for a in SCORES:
            good=g[g[a].notna()]
            if good.empty:
                continue
            w=good.weight.to_numpy();x=good[a].to_numpy()
            for col in ['invalid','error','stage']:
                y=good[col].to_numpy()
                if np.isfinite(y).all():
                    assoc.append(dict(**base,score=a,endpoint=col,rho=correlation(x,y,w)))
    for name,data in [('bins',bins),('levels',levels),('associations',assoc),('populations',population),('thresholds',thresholds),('homogeneity',homogeneity)]:
        pd.DataFrame(data).to_csv(OUT/(name+'.csv'),index=False,float_format='%.12g')


def isotonic_fit(x,y,w):
    order=np.argsort(x);x=np.round(x[order],10);y=y[order];w=w[order]
    values,ix=np.unique(x,return_inverse=True)
    blocks=[]
    for i,(wt,sy) in enumerate(zip(np.bincount(ix,weights=w),np.bincount(ix,weights=w*y))):
        blocks.append([i,i,wt,sy])
        while len(blocks)>1 and blocks[-2][3]/blocks[-2][2]>blocks[-1][3]/blocks[-1][2]:
            l,r=blocks[-2:];blocks[-2:]=[[l[0],r[1],l[2]+r[2],l[3]+r[3]]]
    fitted=np.empty(len(values))
    for a,b,wt,sy in blocks:
        fitted[a:b+1]=sy/wt
    return values,fitted


def transfer(df):
    rows=[]
    for method,g in df[(df.p==.06)&df.population.isin(['exact','surface-iid','bb-weight4'])].groupby('method'):
        train=g[(g.population=='exact')&g.code.isin(['cube','bell'])]
        if train.empty:
            continue
        w=train.weight.to_numpy();y=train.invalid.to_numpy()
        baseline=avg(y,w)
        for a in ['D','D0','H','R','logM','sw','Dsyn','class_risk']:
            knots,fit=isotonic_fit(train[a].to_numpy(),y,w)
            for (pop,code),test in g[~g.code.isin(['cube','bell','cube-redundant'])].groupby(['population','code']):
                if test[a].isna().any():
                    continue
                wt=test.weight;observed=test.invalid
                predict=np.interp(test[a],knots,fit)
                # Expected Brier under binary validity (also works for randomized policies).
                brier=avg(predict**2+(1-2*predict)*observed,wt)
                const=avg(baseline**2+(1-2*baseline)*observed,wt)
                rows.append(dict(population=pop,code=code,method=method,score=a,brier=brier,
                                 training_constant_brier=const,improvement=const-brier))
    pd.DataFrame(rows).to_csv(OUT/'transfer.csv',index=False,float_format='%.12g')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--population');parser.add_argument('--code');parser.add_argument('--method')
    parser.add_argument('--geometry',choices=['obstructed','open']);parser.add_argument('--min-pins',type=int)
    parser.add_argument('--p',type=float);parser.add_argument('--lo',type=float,default=0)
    parser.add_argument('--hi',type=float,default=np.inf);parser.add_argument('--score',choices=SCORES)
    args=parser.parse_args()
    if args.population and (args.code is None or args.method is None or args.p is None or args.lo>=args.hi):
        parser.error('query needs code, method, p and lo < hi')
    df=pd.DataFrame(observations(args.code,args.p) if args.population else observations())
    if args.population:
        if df.empty:
            parser.error('no matching code and rate')
        score=args.score or ('D0' if args.population=='bb-iid' else 'D')
        g=df[(df.population==args.population)&(df.code==args.code)&(df.method==args.method)&(df.p==args.p)]
        interval=g[(g[score]>=args.lo)&(g[score]<args.hi)]
        if args.geometry or args.min_pins is not None:
            if args.population=='exact-pauli':
                parser.error('geometry was measured only for binary channels')
            eq=pd.read_csv(OUT/'equitable.csv',dtype={'s':str})
            eq=eq[(eq.code==args.code)&(eq.reduced==(args.population=='flagged'))]
            interval=interval.merge(eq,on=['code','s'],validate='many_to_one')
            if args.geometry:
                interval=interval[(interval['first']==-1)==(args.geometry=='obstructed')]
            if args.min_pins is not None:
                interval=interval[interval.pins_lower>=args.min_pins]
        if g.empty:
            parser.error('no matching population')
        print(json.dumps(dict(score=score,reference_rows=len(g),unknown_rows=int(g[score].isna().sum()),
                              **(summarize(interval,g.weight.sum()) if len(interval) else dict(rows=0,mass=0))),
                         indent=2))
    else:
        write_tables(df);transfer(df)
