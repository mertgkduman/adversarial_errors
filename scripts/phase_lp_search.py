"""Search exact phase syndromes for score-matched unequal 2λ SPA rescue fractions."""
import gzip,json,time
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.special import expit
from adversarial_errors.algebra import gf2_rank
from study_intervention_symmetry import make_code
from size_channel import get_code
from bp_registry.canonical.compiled import CompiledBinaryFlooding,_paper_binary_sweep_into
from run_controller_mechanisms import exact_fibers
from study_degeneracy_cutoff import fiber_features,key

OUT=Path('results/phase-consistency/interventions')
P=.1
def main():
 allrows=[]
 for name in ['bell','cube','toric','toric-state','hgp3']:
  c=get_code(name) if name=='hgp3' else make_code(name)
  # A dual presentation exchanges X and Z constraints and logicals.
  from adversarial_errors.models import CSSCode
  dual=CSSCode(name,c.hz,c.hx)
  graph=CompiledBinaryFlooding.from_check_matrix(c.hx);ptr=graph.row_ptr;var=graph.variables;n=c.n
  L=np.log((1-P)/P);base=np.full(n,L)
  for target,words in exact_fibers(dual):
   s=target[len(dual.hx):]
   old=base[var].copy();new=np.empty_like(old);check=np.empty_like(old);post=np.empty(n);cand=np.zeros(n,np.uint8)
   for t in range(60):
    _paper_binary_sweep_into(ptr,var,base,old,s,check,post,cand,new);old,new=new,old
   matched=bool(np.array_equal((c.hx@cand)&1,s))
   if matched:continue
   f=fiber_features(words,dual.logical_z,c.hx,P,True)
   success=[];times=[]
   for q in range(n):
    prior=base.copy();prior[q]-=2*L;state=old.copy();new=np.empty_like(state);check=np.empty_like(state);post=np.empty(n)
    start=time.perf_counter();first=None
    for i in range(12):
     _paper_binary_sweep_into(ptr,var,prior,state,s,check,post,cand,new);state,new=new,state
     if np.array_equal((c.hx@cand)&1,s):first=i+1;break
    success.append(first);times.append(time.perf_counter()-start)
   allrows.append(dict(code=name,syndrome=key(s),n=n,D=f['D'],D0=f['D0'],H=f['H'],R=f['R'],sw=f['sw'],success=success,times=times))
 groups=defaultdict(list)
 for r in allrows:
  groups[(r['code'],round(r['D'],8),round(r['H'],8))].append(r)
 pairs=[]
 for k,v in groups.items():
  for a in v:
   for b in v:
    x=sum(t is not None for t in a['success']);y=sum(t is not None for t in b['success'])
    if x<y:pairs.append(dict(code=k[0],D=k[1],H=k[2],s1=a['syndrome'],s2=b['syndrome'],rescues1=x,rescues2=y,n=a['n']))
 with gzip.open(OUT/'lp-search.jsonl.gz','wt') as f:
  for r in allrows:f.write(json.dumps(r)+'\n')
 (OUT/'lp-search-pairs.json').write_text(json.dumps(pairs[:50],indent=2)+'\n')
 print(len(allrows),len(pairs),pairs[:2])
if __name__=='__main__':main()
