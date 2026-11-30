"""Weighted natural-noise strata and held-out predictions of capped native decoder cost."""
import gzip
import json
from hashlib import sha256
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path('results/phase-consistency');NAT=ROOT/'natural';OUT=ROOT/'evaluation'
CFG=json.loads((NAT/'config.json').read_text())
DS='D_ind_syndrome_exact';DC='D_ind_class_exact';DB='D_ind_syndrome_bp'
KEY=['code','p','method']
FAMILY={'toric':'toric','toric4':'toric','toric-state':'toric','bb18':'BB','bb72':'BB','bb144':'BB'}
def read(file):
    with gzip.open(file,'rt') as src:return list(map(json.loads,src))
def build():
    from phase_natural import code_named
    out=[];times=[]
    for code in CFG['small']+CFG['sampled']:
        check=code_named(code).hx.astype(int)
        adjacent=np.triu(check@check.T>0,1)
        exact=code not in ('bb72','bb144')
        if exact:
            file=(NAT/'toric4-metrics.jsonl.gz') if code=='toric4' else ROOT/'metrics'/(code+'.jsonl.gz')
            features={(r['p'],r['s']):r for r in read(file)}
        for r in read(NAT/(code+'.jsonl.gz')):
            p=r['p'];s=r['s'];f=features[p,s] if exact else {}
            w=(1/CFG['shots'][code] if code in CFG['sampled'] else f['weight'])
            base={k:r[k] for k in ('code','p','id','s','k','n','orbit','sw','early_residual','early_uncertainty','early_bp_one_check','early_bp_disjoint')}
            base.update(weight=w,exact=exact,family=FAMILY.get(code,code))
            bits=np.unpackbits(np.frombuffer(bytes.fromhex(s),dtype=np.uint8),bitorder='little')[:len(check)]
            base['adjacent_violations']=int(bits@adjacent@bits.astype(int))
            base['D_ind_syndrome_bp_5']=f.get('D_ind_syndrome_bp_5',np.nan)
            for k in [DS,DC,DB,'H_L','H_D','H_D_star','TC_syndrome','TC_class','pi_star','exact_marginal_uncertainty','syndrome_lower_exact','disjoint_lower_exact']:
                base[k]=f.get(k,np.nan)
            # A coarse orbit grouping finer than neither identity nor exact symmetry is needed:
            # identical colored graphs always have the same three-round WL digest.
            for m,trials in r['runs'].items():
                ys=[];work=[];caps=[];valid=[];correct=[];updates=[];ms=[]
                for v in trials:
                    t=v['sweeps'];b=v['cap'];ok=v['valid']
                    success=(f['pi'].get(v['label'],0.) if exact else float(v['label']==r['actual'])) if ok else 0.
                    success=np.clip(success,0,1)
                    ys.append(t if ok else b);work.append(t);caps.append(b);valid.append(ok)
                    correct.append(success);updates.append(v['updates']);ms.append(v['ns']/1e6)
                valid=np.array(valid,float);correct=np.array(correct);work=np.array(work);ms=np.array(ms)
                b=caps[0];assert all(z==b for z in caps) and max(work)<=b
                # Stop-on-valid policies issue one terminal correction. An incorrect terminal output
                # has no correct hit before B. Conditional class success is integrated when exact.
                rmcorrect=np.mean(correct*work+(1-correct)*b);hit=np.mean(valid)
                native_stalled=(trials[0].get('branches',0)>0 if m=='Beam' else
                    trials[0]['rounds']>1 if m=='BPGD' else trials[0]['rounds']>0 if m in ('Relay','PriorTilt') else None)
                item=dict(native_root_stalled=native_stalled,**base,method=m,cap=b,invalid=1-hit,wrong=hit-correct.mean(),correct=correct.mean(),
                          rm_valid=np.mean(ys),rm_correct=rmcorrect,frac_valid=np.mean(ys)/b,frac_correct=rmcorrect/b,
                          actual_sweeps=np.mean(work),updates=np.mean(updates),runtime_ms=ms.mean(),seed_var=np.var(ys),
                          seed_var_unbiased=np.var(ys,ddof=1) if len(ys)>1 else 0.,nseed=len(ys))
                for v in CFG['work_budgets']:
                    if v<=b:
                        item['valid_by_'+str(v)]=np.mean(valid*(work<=v))
                        item['correct_by_'+str(v)]=np.mean(correct*(work<=v))
                for j,t in enumerate([.05,.1,.5,1,2,5,10]):
                    item['wall_survival_'+str(j)]=1-np.mean(valid*(ms<=t))
                item['rm_wall10']=np.mean(np.where(valid,np.minimum(ms,10),10))
                out.append(item)
            times.append(dict(code=code,p=p,id=r['id'],early_ns=r['early_ns'],bounds_ns=r['bounds_ns'],
                   mc_ns=r.get('mc_ns'),zero_mc=(r.get('accepted',1)==0),lower=r['early_bp_disjoint'],
                   mc_A=r.get('A'),mc_D=r.get('D_ind_syndrome_bp_mc')))
    df=pd.DataFrame(out);pd.DataFrame(times).to_csv(OUT/'online.csv.gz',index=False)
    assert np.allclose(df.groupby(KEY).weight.sum(),1) and (df.wrong>=-1e-12).all()
    df.to_csv(OUT/'instances.csv.gz',index=False,float_format='%.12g')
    return df
def weighted(x,w):return float(np.average(x,weights=w))
def stats(b,total):
    w=b.weight.to_numpy()
    out=dict(rows=len(b),syndromes=b.s.nunique(),mass=w.sum()/total)
    for n in ['invalid','wrong','correct','rm_valid','rm_correct','actual_sweeps','updates','runtime_ms','rm_wall10','seed_var','seed_var_unbiased']+[c for c in b if c.startswith(('valid_by_','correct_by_','wall_survival_'))]:
        if b[n].notna().all():out[n]=weighted(b[n],w)
    # First average replicate draws/seeds of the same fixed syndrome, then measure between-syndrome spread.
    per=b.assign(v=b.rm_valid*w).groupby('s')[['weight','v']].sum()
    y=(per.v/per.weight).to_numpy();ww=per.weight.to_numpy()
    order=y.argsort();a,bq=np.searchsorted(np.cumsum(ww[order])/ww.sum(),[.1,.9])
    out.update(q10=y[order[a]],q90=y[order[bq]],between_sd=np.sqrt(weighted((y-weighted(y,ww))**2,ww)))
    return out

def strata(df):
    bins=[];summary=[];cross=[]
    edges=np.array([*CFG['bin_edges'],np.inf])
    for keys,g in df.groupby(KEY):
        ident=dict(zip(KEY,keys))
        for gate in CFG['gates'] if g.exact.iloc[0] else [0]:
            b=g[g.pi_star>=gate-1e-12] if gate else g
            if b.empty:continue
            summary.append(dict(**ident,gate=gate,**stats(b,g.weight.sum())))
            for score in ([DS,DC,'H_D_star',DB,'D_ind_syndrome_bp_5'] if b.exact.iloc[0] else ['early_bp_disjoint']):
                prev=None
                for j,v in b.dropna(subset=[score]).groupby(np.searchsorted(edges[1:],b.loc[b[score].notna(),score],side='right')):
                    st=stats(v,b.weight.sum())
                    bins.append(dict(**ident,gate=gate,score=score,lo=edges[j],hi=edges[j+1],**st))
                    if st['mass']>=.01:
                        if prev is not None:
                            cross.append(dict(**ident,gate=gate,score=score,lo_prev=prev[0],lo=edges[j],delta_rm=st['rm_valid']-prev[1],
                                              delta_invalid=st['invalid']-prev[2]))
                        prev=edges[j],st['rm_valid'],st['invalid']
    for name,data in [('strata',bins),('gates',summary),('crossings',cross)]:
        pd.DataFrame(data).to_csv(OUT/(name+'.csv.gz'),index=False,float_format='%.12g')

def fold(label):return int.from_bytes(sha256(str(label).encode()).digest()[:4],'little')%4
def forecasts(df):
    results=[]
    for method,g in df.groupby('method'):
        g=g.copy().reset_index(drop=True)
        # Within each training/test design, give each included code-rate cell the same physical weight.
        g['rate']=g.p;g['length']=np.log2(g.n);g['check_weight']=g.sw/g.n
        g['risk']=1-g.pi_star;g['residual']=g.early_residual/g.n;g['uncertainty']=g.early_uncertainty/g.n
        g['adjacent']=g.adjacent_violations/g.n
        g['orbit_fold']=[fold((c,o)) for c,o in zip(g.code,g.orbit)]
        g['syndrome_fold']=[fold((c,s)) for c,s in zip(g.code,g.s)]
        g['exact_uncertainty']=g.exact_marginal_uncertainty/g.n
        base=['rate','length','check_weight','risk']
        models={'constant':[],'basic':base,'syndrome_only':[DS],'class_only':[DC],'entropy_only':['H_D_star'],
                'basic+syndrome':base+[DS],'basic+class':base+[DC],
                'basic+entropy':base+['H_D_star'],'basic+graph':base+['adjacent'],
                'basic+residual':base+['residual'],'basic+uncertainty':base+['uncertainty'],
                'basic+response':base+['residual','uncertainty','early_bp_disjoint'],
                'basic+class+entropy':base+[DC,'H_D_star'],
                'basic+class+response':base+[DC,'residual','uncertainty','early_bp_disjoint'],
                'online-basic':['rate','length','check_weight'],
                'online-response':['rate','length','check_weight','residual','uncertainty','early_bp_disjoint']}
        for gate in [0.,.99]:
            keep=g.exact&(g.pi_star>=gate-1e-12)
            splits=[]
            for typ in ('syndrome_fold','orbit_fold'):
                for i in range(4):splits.append((typ,str(i),keep&(g[typ]!=i),keep&(g[typ]==i)))
            for p in CFG['rates']:splits.append(('rate',str(p),keep&(g.p!=p),keep&(g.p==p)))
            for code in sorted(set(g.loc[keep,'code'])):
                splits.append(('code',code,keep&(g.code!=code),keep&(g.code==code)))
            if method in ('BPGD','Beam','PriorTilt','Relay'):
                active=keep&g.native_root_stalled.eq(True)
                for i in range(4):
                    splits.append(('orbit_after_native_root',str(i),active&(g.orbit_fold!=i),active&(g.orbit_fold==i)))
            splits.extend([('size','toric3-to-toric4',keep&(g.code=='toric'),keep&(g.code=='toric4')),
                           ('logical','k0-to-encoded',keep&(g.k==0),keep&(g.k>0)),
                           ('family','surface-to-bb18',keep&g.code.isin(['cube','toric','toric4','toric-state']),keep&(g.code=='bb18'))])
            if gate==0:
                splits.append(('online-family','small-to-published-BB',g.exact,g.code.isin(['bb72','bb144'])))
            for typ,tag,tr,te in splits:
                if not tr.any() or not te.any():continue
                for name,cols in models.items():
                    if typ=='online-family' and name not in ('constant','online-basic','online-response'):continue
                    # Bounded monotone transforms for bit and entropy features; unconstrained ridge fit.
                    X=np.array([np.log1p(np.maximum(0,g[n].to_numpy())) for n in cols]).T if cols else np.empty((len(g),0))
                    if typ in ('syndrome_fold','orbit_fold','rate','orbit_after_native_root') and name.startswith('basic'):
                        X=np.column_stack((X,pd.get_dummies(g.code).to_numpy(dtype=float)))
                    cellmass=g[tr|te].groupby(['code','p']).weight.transform('sum')
                    w=(g.weight[tr]/cellmass[tr]).to_numpy()
                    w=w/sum(w)
                    wt=(g.weight[te]/cellmass[te]).to_numpy()
                    mu=w@X[tr];std=np.sqrt(w@((X[tr]-mu)**2));std[std<1e-7]=1
                    train=(X[tr]-mu)/std;test=(X[te]-mu)/std
                    for ycol in ('invalid','frac_valid','frac_correct'):
                        y=g[ycol].to_numpy();y0=w@y[tr]
                        coef=np.linalg.solve(train.T@(w[:,None]*train)+.015*np.eye(len(cols) if X.shape[1]==len(cols) else X.shape[1]),
                            train.T@(w*(y[tr]-y0))) if X.shape[1] else np.array([])
                        pred=np.clip(y0+test@coef,0,1)
                        loss=pred**2+(1-2*pred)*y[te] if ycol=='invalid' else (pred-y[te])**2
                        results.append(dict(method=method,gate=gate,split=typ,holdout=tag,model=name,target=ycol,n=int(te.sum()),
                              train_n=int(tr.sum()),loss=weighted(loss,wt),mean=weighted(y[te],wt),wt=wt.sum()))
    pd.DataFrame(results).to_csv(OUT/'transfer.csv.gz',index=False,float_format='%.12g')

if __name__=='__main__':
    OUT.mkdir(exist_ok=True);d=build();strata(d);forecasts(d)
