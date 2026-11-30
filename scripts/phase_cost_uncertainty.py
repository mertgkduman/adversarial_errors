"""Paired post-hoc CPU costs, binomial intervals and per-syndrome dispersion."""
import gzip,json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import beta

ROOT=Path('results/phase-consistency');OUT=ROOT/'evaluation'

def wilson(k,n):
 z=1.959963984540054;q=k/n;d=1+z*z/n
 return ((q+z*z/(2*n)-z*np.sqrt(q*(1-q)/n+z*z/(4*n*n)))/d,
         (q+z*z/(2*n)+z*np.sqrt(q*(1-q)/n+z*z/(4*n*n)))/d)

def main():
 raw=[]
 for code in ['bb72','bb144']:
  for r in map(json.loads,gzip.open(ROOT/'natural'/f'{code}.jsonl.gz','rt')):
   base=r['runs']['SPA'][0]
   raw.append(dict(code=code,p=r['p'],id=r['id'],s=r['s'],spa_ns=base['ns'],early_ns=r['early_ns'],
       bounds_ns=r['bounds_ns'],mc_ns=r['mc_ns'],accepted=r['accepted'],proposals=r['proposals'],
       A=r['A'],A_lo=r['A_interval'][0],A_hi=r['A_interval'][1],
       D=r['D_ind_syndrome_bp_mc'],D_lo=r['D_interval'][0],D_hi=r['D_interval'][1],
       syndrome_failure=int(not base['valid']),total_failure=int(not base['valid'] or base['label']!=r['actual'])))
 df=pd.DataFrame(raw);assert len(df)==1536 and df.proposals.eq(2048).all()
 df['spa_plus_bound_ms']=(df.spa_ns+df.early_ns+df.bounds_ns)/1e6
 df['spa_plus_mc_ms']=(df.spa_ns+df.early_ns+df.bounds_ns+df.mc_ns)/1e6
 df.to_csv(OUT/'cost-shot-intervals.csv.gz',index=False,float_format='%.12g')
 cost=[];rates=[]
 for (code,p),g in df.groupby(['code','p']):
  d=dict(code=code,p=p,n=len(g),zero_hits=int((g.accepted==0).sum()))
  for col in ['spa_ns','early_ns','bounds_ns','mc_ns']:
   d['median_'+col.removesuffix('_ns')+'_ms']=g[col].median()/1e6
  d['median_paired_spa_plus_bound_ms']=g.spa_plus_bound_ms.median()
  d['median_paired_spa_plus_mc_ms']=g.spa_plus_mc_ms.median()
  d['median_ratio_paired_bound_to_spa']=(g.spa_plus_bound_ms/(g.spa_ns/1e6)).median()
  d['median_ratio_paired_mc_to_spa']=(g.spa_plus_mc_ms/(g.spa_ns/1e6)).median()
  cost.append(d)
  for endpoint in ['syndrome_failure','total_failure']:
   k=int(g[endpoint].sum());lo,hi=wilson(k,len(g))
   rates.append(dict(code=code,p=p,endpoint=endpoint,failures=k,n=len(g),rate=k/len(g),lo95=lo,hi95=hi))
 pd.DataFrame(cost).to_csv(OUT/'cost-paired.csv',index=False,float_format='%.12g')
 pd.DataFrame(rates).to_csv(OUT/'iid-spa-wilson.csv',index=False,float_format='%.12g')
 # Full exact toric-state population: one syndrome per row, 4 policy seeds.
 inst=pd.read_csv(OUT/'instances.csv.gz',dtype={'s':str})
 rows=[]
 for method in ['PriorTilt','Relay']:
  g=inst[(inst.code=='toric-state')&(inst.p==.06)&(inst.method==method)]
  assert len(g)==1024 and g.s.nunique()==len(g) and g.nseed.eq(4).all()
  score=g.D_ind_syndrome_exact
  for lo,hi in [(0,.5),(.5,1),(1,2),(2,4),(4,8),(8,16),(16,np.inf)]:
   b=g[(score>=lo)&(score<hi)]
   if b.empty:continue
   w=b.weight.to_numpy();w=w/w.sum();y=b.rm_valid.to_numpy();s2=b.seed_var_unbiased.to_numpy()
   between_means=np.sum(w*(y-np.sum(w*y))**2)
   noise=np.sum(w*s2/4)
   rows.append(dict(method=method,lo=lo,hi=hi,syndromes=len(b),mass=b.weight.sum(),
                    mean_restricted_sweeps=np.sum(w*y),between_observed_sd=np.sqrt(between_means),
                    mean_seed_sd=np.sqrt(np.sum(w*s2)),seed_mean_noise_sd=np.sqrt(noise),
                    between_noise_corrected_sd=np.sqrt(max(0,between_means-noise))))
 pd.DataFrame(rows).to_csv(OUT/'dispersion-by-bin.csv',index=False,float_format='%.12g')
 assert df[df.accepted.eq(0)].D.isna().all() and df[df.accepted.eq(0)].D_hi.isna().all()
 # Confirm intervals were saved from exact Clopper-Pearson calculations.
 for r in df.itertuples():
  hi=beta.ppf(.975,r.accepted+1,r.proposals-r.accepted) if r.accepted<r.proposals else 1.
  assert abs(hi-r.A_hi)<1e-12
 print(pd.DataFrame(cost).to_string(index=False));print(pd.DataFrame(rates).to_string(index=False));print(pd.DataFrame(rows).to_string(index=False))

if __name__=='__main__':main()
