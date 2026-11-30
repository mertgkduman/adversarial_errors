"""Summarize paired decoder results and generate survival plots."""
import csv
import gzip
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
OUT=Path('results/phase-consistency/interventions')
def main():
 rows=list(map(json.loads,gzip.open(OUT/'cases.jsonl.gz','rt')))
 summary=[]
 fig,axes=plt.subplots(1,2,figsize=(10,4),layout='constrained')
 for name in sorted({r['code'] for r in rows}):
  data=[r for r in rows if r['code']==name]
  print(name,len(data))
  for method in ('SPA','MS10','MS50','BPGD','Beam','PriorTilt','Relay'):
   entries=[v for r in data for v in r['native'][method]]
   summary.append(dict(code=name,method=method,cases=len(data),seed_runs=len(entries),
    valid=np.mean([v[0] is not None for v in entries]),mean_sweeps=np.mean([v[2] for v in entries]),
    capped=np.mean([v[0] is None for v in entries])))
   if method in ('Beam','PriorTilt','Relay'):
    axes[0].plot(range(0,51,5),[np.mean([(v[0] is None or v[2]>t) for v in entries]) for t in range(0,51,5)],label=name+' '+method)
  for rule in ('beam','signed_sum_surrogate','random','oracle'):
   for horizon in (1,2,5,10,20):
    wins=[]
    for r in data:
     util=[any(v['valid'] and v['sweeps']<=horizon for v in pair) for pair in r['branches'].values()]
     q=r['choices'].get(rule)
     wins.append(any(util) if rule=='oracle' else util[q])
    summary.append(dict(code=name,method=rule+'_pin_h'+str(horizon),cases=len(data),
                        seed_runs=len(wins),valid=np.mean(wins),mean_sweeps='',capped=1-np.mean(wins)))
  family_order=['toric3','bb72','bb144']
  selectors=[('beam','Beam','#075f58'),('signed_sum_surrogate','Signed window','#76a89d'),
             ('random','Indexed random','#be733c'),('oracle','Coordinate oracle','#735991')]
  for i,(rule,label,color) in enumerate(selectors):
   rate=next(x['valid'] for x in summary if x['code']==name and x['method']==rule+'_pin_h1')
   x=family_order.index(name)+(i-1.5)*.16
   axes[1].plot(x,rate,'o',color=color,label=label if name=='bb144' else None)
 with open(OUT/'summary.csv','w') as f:
  w=csv.DictWriter(f,fieldnames=['code','method','cases','seed_runs','valid','mean_sweeps','capped']);w.writeheader();w.writerows(summary)
 axes[0].set(xlabel='Executed sweeps',ylabel='Probability still unresolved',ylim=(-.03,1.03),title='Native controller survival')
 axes[0].legend(fontsize=6,ncol=2)
 axes[1].set(ylabel='Syndrome-valid by one branch sweep',ylim=(-.03,1.03),title='Matched root, identical pin action')
 axes[1].set(xticks=range(3),xticklabels=['Toric d=3','BB72','Gross144'])
 axes[1].legend(fontsize=8,loc='center left')
 fig.savefig(OUT/'interventions.png',dpi=180)
if __name__=='__main__':main()
