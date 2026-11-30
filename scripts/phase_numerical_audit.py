"""Audit finite and exactly forced beliefs against recorded phase metric values."""
import gzip,json,math
from pathlib import Path
import numpy as np
from scipy.special import expit
from phase_metric import bp_trace,bounds,bounds_from_logs,code_for,diagnostic,diagnostic_llr,llr_logs
from phase_natural import bounds_llr
from run_controller_mechanisms import exact_fibers
from adversarial_errors.models import CSSCode

ROOT=Path('results/phase-consistency')
examples=[]
for L in [0.,5.,40.,1000.,float('inf')]:
 for b in [0,1]:
  H=np.ones((1,1),np.uint8);s=np.array([b],np.uint8);words=np.array([[b]],np.uint8)
  D,_=diagnostic_llr(words,[L]);v=bounds_from_logs(H,s,*llr_logs([L]))
  assert np.isclose(D,v[0],rtol=1e-13) or (math.isinf(D) and math.isinf(v[0]))
  if L==1000 and b==1:assert np.isfinite(D) and np.isclose(D,1000/np.log(2))
  examples.append(dict(llr=str(L),target=b,D=float(D) if np.isfinite(D) else None,forced_impossible=not np.isfinite(D)))
for m in [0.,1.]:
 for b in [0,1]:
  d=bounds(np.ones((1,1),np.uint8),np.array([b],np.uint8),[m])[0]
  assert (math.isinf(d))==(m!=b)
max_diff=0.;max_one=0.;max_bound=0.;count=0;rounded=0
for name in ['bell','cube','toric-state','toric','color','hgp3','bb18']:
 c=code_for(name);fake=CSSCode('dual',c.hz,c.hx)
 fibers={tuple(t[len(fake.hx):]):words for t,words in exact_fibers(fake)}
 path=ROOT/'metrics'/f'{name}.jsonl.gz'
 with gzip.open(path,'rt') as stream:
  for r in map(json.loads,stream):
   s=np.unpackbits(np.frombuffer(bytes.fromhex(r['s']),np.uint8),bitorder='little')[:len(c.hx)]
   post,_,_,_=bp_trace(c.hx,s,r['p'])
   D,_=diagnostic_llr(fibers[tuple(s)],post)
   m=expit(-post)
   b=bounds(c.hx,s,m) if np.all((m>0)&(m<1)) else bounds_from_logs(c.hx,s,*llr_logs(post))
   max_diff=max(max_diff,abs(D-r['D_ind_syndrome_bp']))
   max_one=max(max_one,abs(b[0]-r['syndrome_lower_bp']));max_bound=max(max_bound,abs(b[1]-r['disjoint_lower_bp']))
   rounded+=int(np.any((expit(-post)==0)|(expit(-post)==1)));count+=1
print('metrics',count,max_diff,max_one,max_bound,rounded,flush=True)
natural=[]
for name in ['bell','cube','toric-state','toric','color','hgp3','bb18','toric4','bb72','bb144']:
 c=code_for(name) if name not in ['toric4','bb72','bb144'] else __import__('phase_natural').code_named(name)
 with gzip.open(ROOT/'natural'/f'{name}.jsonl.gz','rt') as stream:
  for r in map(json.loads,stream):
   s=np.unpackbits(np.frombuffer(bytes.fromhex(r['s']),np.uint8),bitorder='little')[:len(c.hx)]
   if r['early_L'] is None:continue
   lower=bounds_llr(c.hx,s,np.asarray(r['early_L']))
   natural.append([abs(lower[0]-r['early_bp_one_check']),abs(lower[1]-r['early_bp_disjoint'])])
result=dict(edge_cases=examples,exhaustive_metric_records=count,max_difference_old_D=max_diff,
 max_difference_old_one_check=max_one,max_difference_old_disjoint=max_bound,rounded_bp_posteriors=rounded,natural_records=len(natural),
 max_difference_natural_bounds=float(np.max(natural)))
(ROOT/'metrics'/'numerical-audit.json').write_text(json.dumps(result,indent=2)+'\n')
print(result,flush=True)
