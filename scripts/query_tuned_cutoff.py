"""Query held-out tuned decoder outcomes on any raw-score interval."""
import argparse
import json
import numpy as np
import pandas as pd
from rank_tuned_cutoff import OUT, SOURCE, SINGLE, features, read

def query(pop,code,p,family,target,criterion,lo,hi):
    df=pd.concat(g[g.population.eq(pop)&g.code.eq(code)&g.p.eq(p)&g.family.eq(family)&g.target.eq(target)]
                 for g in pd.read_csv(OUT/'oof.csv.gz',chunksize=30000,dtype={'s':str}))
    if df.empty:raise ValueError('No matching tuned cohort')
    eq=pd.read_csv(SOURCE/'equitable.csv',dtype={'s':str}).set_index(['code','reduced','s'])
    eq={k:tuple(v) for k,v in zip(eq.index,eq[['first','pins_exact']].to_numpy())}
    values={}
    for file in SOURCE.glob('*.jsonl.gz'):
        for r in read(file):
            if r['code']!=code or r['p']!=p:continue
            if r['kind']!=('bb-iid' if pop in ['bb-weight4','bb-iid-certified'] else pop):continue
            if pop=='bb-weight4' and r['error_w']>4:continue
            values[r['id']]=features(r,pop,eq)[criterion]
    x=df.id.map(values);g=df[(x>=lo)&(x<hi)]
    data=dict(reference_rows=len(df),scored_rows=int(x.notna().sum()),rows=len(g),distinct_syndromes=g.s.nunique(),
              mass=g.weight.sum()/df.weight.sum(),criterion=criterion,target=target)
    if len(g):
        for col in ('invalid','error','sweeps'):data[col]=np.average(g[col],weights=g.weight)
    return data

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    for name in ['population','code','family']:a.add_argument('--'+name,required=True)
    a.add_argument('--p',type=float,required=True);a.add_argument('--target',choices=['invalid','error'],required=True)
    a.add_argument('--criterion',choices=SINGLE,required=True);a.add_argument('--lo',type=float,default=0)
    a.add_argument('--hi',type=float,default=np.inf)
    args=a.parse_args()
    if args.lo>=args.hi:a.error('lo must be below hi')
    print(json.dumps(query(args.population,args.code,args.p,args.family,args.target,args.criterion,args.lo,args.hi),indent=2))
