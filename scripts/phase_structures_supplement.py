"""Coupled masks, local BP prefix trajectories and module-resolved field comparisons."""
import csv,json,math
import numpy as np
from adversarial_errors.codes import bb_code,surface_code
from phase_structures import OUT,pack,steps
from phase_structures_dynamics import sweep
from fractions import Fraction

def main():
 rng=np.random.default_rng(131320)
 records=[];fields=[];trajectory=[];checks=[]
 for name,c in [('toric5',surface_code(5)),('bb144',bb_code(144))]:
  ids=pack(c.hz,c.hx)[:8];L=len(ids);w=int(c.hz[ids[0]].sum())
  U=rng.random((20000,L));previous=np.zeros_like(U,bool)
  for q in [0,.1,.25,.5,.75,1]:
   masks=U<q
   assert np.all(~previous|masks)
   previous=masks
   count=masks.sum(axis=1)
   for m in range(L+1):
    expected=math.comb(L,m)*q**m*(1-q)**(L-m)
    records.append(dict(code=name,L=L,q=q,M=m,trials=len(U),count=int(np.sum(count==m)),
                        probability=float(np.mean(count==m)),expected=expected))
  active=np.flatnonzero(c.hz[ids[0]]);h=c.hx[:,active];h=h[h.any(axis=1)]
  # Derive representative from the observed all-one check syndrome for BB, and a fixed balanced pattern for surface.
  e=np.r_[np.ones(w//2,dtype=np.uint8),np.zeros(w-w//2,dtype=np.uint8)]
  if name=='bb144':
   from itertools import combinations
   e=next(np.array([int(i in z) for i in range(w)],np.uint8)
       for z in combinations(range(w),w//2) if np.all((h@np.array([int(i in z) for i in range(w)],np.uint8))%2==1))
  syndrome=(h@e)&1
  words=((np.arange(1<<w)[:,None]>>np.arange(w))&1).astype(np.uint8)
  e0=words[np.all((words@h.T)%2==syndrome,axis=1)][0]
  gauge=1-2*e0.astype(int)
  # Prefix coupling, separately run M=1,2,4 from identical indexed fields.
  random=np.random.default_rng(131321).random((64,4,12,w))
  outputs={}
  for M in (1,2,4):
   histories=np.empty((64,M,12,w));valid=np.zeros((64,M,12),bool)
   for r in range(64):
    for j in range(M):
     old=np.ones(int(h.sum()))
     for t in range(12):
      prior=1+3*np.where(random[r,j,t]<.5,-1,1)
      old,post=sweep(h,syndrome,prior,old,clip=4.)
      histories[r,j,t]=post
      valid[r,j,t]=np.array_equal((h@(post<=0).astype(np.uint8))&1,syndrome)
   outputs[M]=(histories,valid)
  for a,b in [(1,2),(2,4)]:
   assert np.array_equal(outputs[a][0],outputs[b][0][:,:a])
   assert np.array_equal(outputs[a][1],outputs[b][1][:,:a])
   checks.append(dict(code=name,smaller=a,larger=b,trajectories=64,updates=12,llr_prefix_identical=True))
  # Static fields have identical sum of squared projected LLRs.
  for case,A in [('concentrated',(3.,0.)),('covered',(3/math.sqrt(2),3/math.sqrt(2)))]:
   assert np.isclose(sum(x*x for x in A),9)
   states=[np.ones(int(h.sum())) for _ in range(2)];val=[[],[]]
   for t in range(12):
    for j in range(2):
     field=gauge*A[j]/w
     # prior field is static and added after the original outgoing-message initialization.
     states[j],post=sweep(h,syndrome,1+field,states[j],clip=4.)
     ok=bool(np.array_equal((h@(post<=0).astype(np.uint8))&1,syndrome));val[j].append(ok)
     trajectory.append(dict(code=name,case=case,module=j,round=t+1,A=A[j],llr=post.tolist(),valid=ok))
   for j in range(2):
    first=next((t+1 for t,v in enumerate(val[j]) if v),None)
    loss=any(val[j][t] and not val[j][t+1] for t in range(11))
    fields.append(dict(code=name,case=case,module=j,A=A[j],covariance_response=A[j]**2/4,
          first_nonzero_field_round=1 if A[j] else None,covered=bool(A[j]),first_valid=first,
          later_loss=loss,final_valid=val[j][-1]))
   allvalid=[all(val[j][t] for j in range(2)) for t in range(12)]
   first_global=next((t+1 for t,v in enumerate(allvalid) if v),None)
   fields.append(dict(code=name,case=case,module='global',A=None,covariance_response=sum(x*x for x in A)/4,
         first_nonzero_field_round=1,covered=all(x!=0 for x in A),first_valid=first_global,
         later_loss=any(allvalid[t] and not allvalid[t+1] for t in range(11)),final_valid=allvalid[-1]))
  if name=='bb144':
   hist=steps(h,syndrome,Fraction(1),9,[[Fraction(0)]*w for _ in range(9)])
   # Bipartition gauge yields alternating uniform raw posterior.
   assert all(all(v==-2*((-2)**t) for v in L) for t,(_,L,_,_) in enumerate(hist))
   checks.append(dict(code=name,uncontrolled_formula='-2 lambda (-2)^t',iterations=9,verified=True))
 for file,rows in [('coupled-histogram.csv',records),('module-field.csv',fields)]:
  with (OUT/file).open('w') as f:
   writer=csv.DictWriter(f,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
 (OUT/'module-field-trajectories.json').write_text(json.dumps(trajectory,indent=2))
 (OUT/'prefix-verification.json').write_text(json.dumps(checks,indent=2))
if __name__=='__main__':main()
