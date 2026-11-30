"""Compare fixed-cardinality Beam score and PriorTilt eligibility on one frozen Beam state."""
import gzip,json,itertools
from collections import defaultdict
from pathlib import Path
import numpy as np
import pandas as pd
from adversarial_errors.codes import bb_code,surface_code

OUT=Path('results/phase-consistency/interventions')

def partition(code,support,w):
 h=code.hx[:,np.array(support[:w])];h=h[h.any(axis=1)]
 assert np.all(h.sum(axis=1)==2)
 neighbors=[set() for i in range(w)]
 for row in h:
  i,j=np.flatnonzero(row);neighbors[i].add(j);neighbors[j].add(i)
 colors={0:0};todo=[0]
 while todo:
  i=todo.pop()
  for j in neighbors[i]:
   if int(j) not in colors:colors[int(j)]=1-colors[i];todo.append(int(j))
   assert colors[int(j)]!=colors[i]
 assert len(colors)==w and len({len(v) for v in neighbors})==1
 return colors

def main():
 allrows=[]
 for cohort,filename in [('single','cases.jsonl.gz'),('mixed','mixed-cases.jsonl.gz')]:
  cases=list(map(json.loads,gzip.open(OUT/filename,'rt')))
  for r in cases:
   code=bb_code(int(r['code'][2:])) if r['code'].startswith('bb') else surface_code(int(r['code'][5:]))
   history=np.asarray(r['root_history']);assert history.shape[0]==10
   summed=history.sum(axis=0);assert np.allclose(summed,r['beam_sum'],atol=1e-10,rtol=1e-12)
   threshold=2*np.log(9.);signed=history[-5:].sum(axis=0)
   elig=np.flatnonzero(signed<threshold);k=len(elig)
   top=np.argsort(np.abs(summed),kind='stable')[:k]
   n=len(summed);w=n if cohort=='single' else r['active_width']
   colors=partition(code,r['support'],w)
   pattern=np.unpackbits(np.frombuffer(bytes.fromhex(r['balanced_pattern']),np.uint8),bitorder='little')[:n]
   count=sum(int(pattern[i]) for i in range(w) if colors[i]==0)
   orbit=min(count,w//2-count)
   for h in [1,2,5,10,20]:
    utility=np.array([any(b['valid'] and b['sweeps']<=h for b in r['branches'][str(q)]) for q in range(n)])
    for rule,selected in [('eligibility',elig),('beam_top_k',top)]:
     allrows.append(dict(cohort=cohort,code=r['code'],orbit=orbit,case=r['case'],syndrome=r['syndrome'],horizon=h,
       rule=rule,k=k,nonempty=int(k>0),eligible_fraction=k/n,
       overlap=float(len(set(elig)&set(top))/k) if k else np.nan,
       localization=float(np.mean(selected<w)) if k else np.nan,
       utility=float(np.mean(utility[selected])) if k else np.nan,
       all_ineligible=int(k==0)))
 df=pd.DataFrame(allrows);raw=OUT/'matched-set-cases.csv.gz';df.to_csv(raw,index=False,float_format='%.12g')
 rows=[]
 for (cohort,code,orbit,h,rule),g in df.groupby(['cohort','code','orbit','horizon','rule']):
  rows.append(dict(cohort=cohort,code=code,orbit=orbit,horizon=h,rule=rule,cases=len(g),syndromes=g.syndrome.nunique(),
   nonempty_cases=int(g.nonempty.sum()),empty_cases=int(g.all_ineligible.sum()),mean_k=g.k.mean(),
   mean_coverage=g.eligible_fraction.mean(),overlap_given_nonempty=g.overlap.mean(),localization_given_nonempty=g.localization.mean(),
   utility_given_nonempty=g.utility.mean(),unconditional_success_with_no_action=g.utility.fillna(0).mean()))
 pd.DataFrame(rows).to_csv(OUT/'matched-sets.csv',index=False,float_format='%.12g')
 print('validated',len(cases),'last-cohort records',len(df),'paired horizon/set rows')
 print(df[(df.horizon==1)].groupby(['cohort','code','rule'])[['nonempty','k','localization','utility']].mean().to_string())
if __name__=='__main__':main()
