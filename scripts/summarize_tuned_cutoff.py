"""Merge tuning shards, compare matched cohorts, and verify out-of-fold totals."""
import gzip
import json
import numpy as np
import pandas as pd
from rank_tuned_cutoff import OUT, SOURCE, KEY

CORE=['BP','Beam','BPGD','PriorTilt','Relay','BP4','aSCED']
NATURAL=['bell','cube','toric-state','toric','color','hgp3','toric4']
ALL=['constant','D','D0','R','H','logM','sw','Dsyn','class_risk','J','depth','D+J','D0+J','train-selected']

def merge(name,raw):
    files=sorted((OUT/'analysis').glob('*-'+name+'.csv.gz'))
    assert len(files)==len(raw),(name,len(files),len(raw))
    d=pd.concat([pd.read_csv(f,dtype={'s':str}) for f in files],ignore_index=True)
    d.to_csv(OUT/(name+'.csv.gz'),index=False,float_format='%.12g')
    return d

def summarize():
    raw=sorted(OUT.glob('*.jsonl.gz'))
    assert len(raw)==47,len(raw)
    inventory=[]
    for f in raw:
        counts={}
        with gzip.open(f,'rt') as stream:
            for code,p,shot,methods in map(json.loads,stream):
                for name,configs in methods.items():
                    entry=counts.setdefault((code,p,name),[0,0,0,len(configs)])
                    entry[0]+=1;entry[1]+=len(configs);entry[2]+=sum(len(v) for v in configs.values())
        inventory+=[dict(shard=f.name,code=c,p=p,family=m,observations=n,config_observations=k,
                         outcomes=seeded,grid_size=size) for (c,p,m),(n,k,seeded,size) in counts.items()]
    pd.DataFrame(inventory).to_csv(OUT/'inventory.csv',index=False)
    grid=merge('grid',raw)
    assert grid.groupby(KEY+['target','fold']).selected.sum().eq(1).all()
    risks=merge('risks',raw);refit=merge('refit',raw);oof=merge('oof',raw);ranking=merge('ranking',raw)
    cut=merge('cutoffs',raw)
    assert not oof.duplicated(KEY+['target','id']).any()
    assert oof.groupby(KEY+['s']).fold.nunique().eq(1).all()
    for target in ('invalid','error'):
        rec=oof[oof.target==target].copy()
        assert (rec.error+1e-9>=rec.invalid).all()
        rec['wloss']=rec.weight*rec[target]
        summed=rec.groupby(KEY)[['wloss','weight']].sum()
        rr=risks[(risks.target==target)&(risks.variant=='tuned')].set_index(KEY).loc[summed.index]
        assert np.allclose(summed.wloss/summed.weight,rr[target])
    c=cut.groupby(KEY+['target','criterion'])[['weight','admitted','fail','hit']].sum()
    c['coverage']=c.admitted/c.weight;c['recall']=c.hit/c.fail;c['precision']=c.hit/c.admitted
    c['specificity']=1-(c.admitted-c.hit)/(c.weight-c.fail)
    c.reset_index().to_csv(OUT/'cutoff-metrics.csv',index=False,float_format='%.12g')
    designs={
        'natural-X':(ranking.population.isin(['exact','surface-iid'])&ranking.code.isin(NATURAL),ALL,CORE),
        'natural-X-marginal':(ranking.population.isin(['exact','surface-iid'])&ranking.code.isin(NATURAL),ALL,['marginal']),
        'depolarizing':(ranking.population=='exact-pauli',[k for k in ALL if k not in ['J','depth','D+J','D0+J']],['BP4','sector','aSCED','marginal']),
        'BB-IID':(ranking.population=='bb-iid',['constant','J','depth','sw','train-selected'],CORE),
        'BB-certified':(ranking.population=='bb-iid-certified',['constant','J','depth','sw','D0','D0+J','train-selected'],CORE),
        'BB-weight4':(ranking.population=='bb-weight4',[k for k in ALL if k!='Dsyn'],CORE+['marginal']),
        'BB-planted':(ranking.population=='bb-targeted',[k for k in ALL if k!='Dsyn'],CORE+['marginal']),
        'isolated':(ranking.population=='flagged',ALL,['BP','Beam','BPGD','Relay','PriorTilt','marginal'])}
    macro=[]
    for name,(mask,criteria,families) in designs.items():
        block=ranking[mask&ranking.family.isin(families)&ranking.criterion.isin(criteria)]
        for (target,variant),g in block.groupby(['target','variant']):
            for family in ['all',*families]:
                q=g if family=='all' else g[g.family==family]
                losses=q.pivot(index=['code','p','family'],columns='criterion',values='brier')[criteria].dropna()
                # Give every matched code/rate/family one vote. Training and test rates are never mixed.
                avg=losses.mean()
                for criterion in criteria:
                    other=losses.drop(columns=['constant','train-selected']).min(axis=1)
                    macro.append(dict(design=name,target=target,variant=variant,family=family,criterion=criterion,
                                      cells=len(losses),brier=avg[criterion],gain=avg['constant']-avg[criterion],
                                      tied_or_best=int((losses[criterion]<=other+1e-10).sum())))
    pd.DataFrame(macro).to_csv(OUT/'macro-ranks.csv',index=False,float_format='%.12g')
    # Check leverage of the zero syndrome and of individual code presentations.
    natural=oof[oof.code.isin(NATURAL)&oof.population.isin(['exact','surface-iid'])&oof.family.isin(CORE)]
    sensitivity=[]
    for subset,g in [('all',natural),('nonzero',natural[natural.s.map(lambda v:int(v,16)!=0)])]:
        for target,rec in g.groupby('target'):
            cells=[]
            for (code,p,family),b in rec.groupby(['code','p','family']):
                y=b[target].to_numpy()[:,None];pred=b[ALL].to_numpy()
                avg=np.average(pred**2+(1-2*pred)*y,axis=0,weights=b.weight)
                cells.append(dict(code=code,p=p,family=family,**dict(zip(ALL,avg))))
            cells=pd.DataFrame(cells)
            for omitted in ['none',*NATURAL]:
                use=cells if omitted=='none' else cells[cells.code!=omitted]
                for n,v in use[ALL].mean().items():
                    sensitivity.append(dict(subset=subset,omitted=omitted,target=target,criterion=n,brier=v))
    pd.DataFrame(sensitivity).to_csv(OUT/'sensitivity.csv',index=False,float_format='%.12g')
    g=oof[(oof.population=='bb-targeted')&(oof.code=='bb144')].copy()
    geom=pd.read_csv(SOURCE/'equitable.csv',dtype={'s':str})
    g=g.merge(geom[(geom.code=='bb144')&~geom.reduced][['s','first']],on='s',validate='many_to_one')
    g['outside_flip']=g.id%2;g['obstructed']=g['first']==-1
    slices=[]
    for col in ('outside_flip','obstructed'):
        for (target,family,level),b in g.groupby(['target','family',col]):
            slices.append(dict(target=target,family=family,split=col,level=int(level),n=len(b),
                               invalid=b.invalid.mean(),error=b.error.mean(),sweeps=b.sweeps.mean()))
    pd.DataFrame(slices).to_csv(OUT/'fixed-five-bits.csv',index=False,float_format='%.12g')
    return risks,ranking

if __name__=='__main__':
    summarize()
