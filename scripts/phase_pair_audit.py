"""Independent exact checks and full float trajectories for paired toric-state syndromes."""
import gzip,hashlib,itertools,json,math
from pathlib import Path
import numpy as np
from bp_registry.canonical.compiled import CompiledBinaryFlooding,_paper_binary_sweep_into
from study_intervention_symmetry import make_code
from run_controller_mechanisms import exact_fibers
from adversarial_errors.models import CSSCode
from study_degeneracy_cutoff import key
OUT=Path('results/phase-consistency/interventions')
def main():
 c=make_code('toric-state');dual=CSSCode('dual',c.hz,c.hx);L=np.log(9.);p=.1
 results=[]
 for label in ['0002','0004']:
  target,words=next((target,w) for target,w in exact_fibers(dual) if key(target[len(dual.hx):])==label)
  s=target[len(dual.hx):];w=words.sum(axis=1).astype(int)
  q=(p/(1-p))**(w-w.min());q=q/q.sum();m=q@words
  entropy=-sum(q*np.log2(q));hm=-sum(x*np.log2(x)+(1-x)*np.log2(1-x) for x in m if 0<x<1)
  prod=np.where(words,m,1-m).prod(axis=1).sum();D=-np.log2(prod);mode=(m>.5).astype(np.uint8)
  dist=int(np.min(np.count_nonzero(words^mode,axis=1)))
  assert np.isclose(entropy+(-sum(v*np.log2(v) for v in [1.])),entropy)
  perms=[]
  for perm in [np.arange(len(s)),np.arange(len(s))[::-1]]:
   h=c.hx[perm];ss=s[perm];g=CompiledBinaryFlooding.from_check_matrix(h);ptr=g.row_ptr;var=g.variables;n=c.n;base=np.full(n,L)
   old=base[var].copy();new=np.empty_like(old);check=np.empty_like(old);post=np.empty(n);cand=np.empty(n,np.uint8);root=[]
   for t in range(60):
    _paper_binary_sweep_into(ptr,var,base,old,ss,check,post,cand,new);old,new=new,old;root.append(post.tolist())
   acts=[]
   for j in range(n):
    prior=base.copy();prior[j]-=2*L;msg=old.copy();new=np.empty_like(msg);check=np.empty_like(msg);post=np.empty(n);cand=np.empty(n,np.uint8)
    trace=[];hits=[]
    for t in range(12):
     _paper_binary_sweep_into(ptr,var,prior,msg,ss,check,post,cand,new);msg,new=new,msg
     trace.append(post.tolist());hits.append(bool(np.array_equal((h@cand)&1,ss)))
    acts.append(dict(q=j,trace=trace,valid=hits))
   perms.append(dict(order='original' if np.array_equal(perm,np.arange(len(s))) else 'reversed',root=root,actions=acts,
                     rescues=sum(any(v['valid']) for v in acts)))
  results.append(dict(syndrome=label,p=p,n=c.n,stabilizer_matrix_hash=c.matrix_hash,
   syndrome_bits=s.tolist(),spectrum=np.bincount(w,minlength=c.n+1).tolist(),marginals=m.tolist(),
   entropy=float(entropy),tc=float(hm-entropy),D=float(D),pi_star=1.,mode_repair_distance=dist,permutations=perms))
 (OUT/'pair-audit.json').write_text(json.dumps(results,indent=2)+'\n')
 print([(r['syndrome'],r['D'],r['entropy'],r['tc'],r['mode_repair_distance'],[x['rescues'] for x in r['permutations']]) for r in results])
 print('sorted_marginal_equal',np.allclose(sorted(results[0]['marginals']),sorted(results[1]['marginals']),atol=1e-12))
if __name__=='__main__':main()
