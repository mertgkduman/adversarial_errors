"""Phase-sector GF(2) erasure and balanced-module calibrations."""
import csv
from fractions import Fraction
from itertools import combinations, product
import json, math
from pathlib import Path
import numpy as np
from scipy.stats import beta
from adversarial_errors.algebra import gf2_rank, gf2_nullspace
from adversarial_errors.codes import bb_code, surface_code
from study_intervention_symmetry import make_code

OUT=Path('results/phase-consistency/structures')
OUT.mkdir(parents=True,exist_ok=True)
SEED=131318
rng=np.random.default_rng(SEED)

def peeling(h):
    alive=np.ones(h.shape[1],bool)
    while True:
        a=h[:,alive]
        degree=a.sum(axis=1)
        rows=np.flatnonzero(degree==1)
        if len(rows)==0:return alive
        loc=np.flatnonzero(alive)
        alive[loc[np.argmax(a[rows[0]])]]=False

def pack(g,h):
    chosen=[];used=np.zeros(len(h),bool)
    for i,row in enumerate(g):
        hit=(h@row.astype(int)) # overlap counts without mod 2
        active=hit>0
        if np.any(used&active):continue
        if not np.all(hit[active]==2):continue
        chosen.append(i);used|=active
    return chosen

def support_stats(code,support):
    h,g=code.hx,code.hz
    a=h[:,support];kernel=gf2_nullspace(a)
    u=kernel.any(axis=0) if len(kernel) else np.zeros(len(support),bool)
    core=peeling(a)
    rank=gf2_rank(a);nu=len(support)-rank;b=int(u.sum())-nu
    assert np.all(~u|core)
    assert gf2_rank(a[:,core])==b+int((core&~u).sum())
    complement=np.ones(code.n,bool);complement[support]=False
    stab_inside=gf2_rank(g)-gf2_rank(g[:,complement])
    return dict(n=len(support),rank=rank,nu=nu,u=int(u.sum()),core=int(core.sum()),b=b,
                stab_inside=stab_inside,logicals=nu-stab_inside,
                correctable=nu==stab_inside,acceptance=2.**-b,
                bp_readout_acceptance=2.**-gf2_rank(a[:,core]))

def steps(h,s,prior,count,fields):
    rows,cols=np.nonzero(h);v=[Fraction(prior) for _ in rows];hist=[]
    for t in range(count):
        c=[]
        for j,i in zip(rows,cols):
            edges=[k for k,x in enumerate(rows) if x==j and cols[k]!=i]
            assert len(edges)==1
            c.append((-1 if s[j] else 1)*v[edges[0]])
        L=[Fraction(prior)+fields[t][i]+sum(c[k] for k in range(len(c)) if cols[k]==i) for i in range(h.shape[1])]
        new=[L[i]-c[k] for k,i in enumerate(cols)]
        hard=np.array([int(x<=0) for x in L],np.uint8)
        hist.append((v,L,hard,bool(np.array_equal((h@hard)&1,s))))
        v=new
    return hist

def main():
    codes={x:make_code(x) for x in ['bell','cube','toric-state','toric']}
    codes.update({f'toric{d}':surface_code(d) for d in (4,5,7)})
    codes.update({f'bb{n}':bb_code(n) for n in (72,144)})
    stats=[];modules=[];traces=[]
    for name,code in codes.items():
        h,g=code.hx,code.hz
        # Independent random support plus nested generator supports.
        idx=pack(g,h);selected=[]
        sets=[('empty',[])]
        for j in idx[:8]:
            selected=sorted(set(selected)|set(np.flatnonzero(g[j])))
            sets.append(('generator-union',selected.copy()))
        for rep in range(60):
            sets.append(('random',sorted(rng.choice(code.n,int(rng.integers(0,min(code.n,24)+1)),replace=False).tolist())))
        previous=-1
        for kind,support in sets:
            x=support_stats(code,support)
            if kind=='generator-union':
                assert x['b']>=previous
                previous=x['b']
                assert x['core']==x['u']==x['n'] and x['logicals']==0
            stats.append(dict(code=name,hash=code.matrix_hash,kind=kind,support=' '.join(map(str,support)),**x))
        for gen in idx[:2]:
            active=np.flatnonzero(g[gen]);a=h[:,active];a=a[a.any(axis=1)]
            w=len(active)
            degrees=a.sum(axis=0)
            rank=gf2_rank(a)
            # Connectedness follows from rank w-1 for incidence matrices.
            regular=len(set(degrees))==1
            if rank!=w-1 or not regular or w%2:continue
            count=0
            for half in combinations(range(w),w//2):
                e=np.zeros(w,np.uint8);e[list(half)]=1;s=(a@e)&1
                # equal-weight pair, g sign determined by syndrome, not error information
                solution=next(np.array(x,np.uint8) for x in product((0,1),repeat=w)
                              if np.array_equal((a@np.array(x,np.uint8))&1,s))
                gauge=1-2*solution.astype(int)
                trace=steps(a,s,Fraction(1),7,[[Fraction(0)]*w for _ in range(7)])
                for t,(_,L,hard,valid) in enumerate(trace):
                    assert sum(int(gauge[i])*L[i] for i in range(w))==0 and not valid
                    if name in ('toric','bb72','bb144') and gen==idx[0] and count==0:
                        traces.append(dict(code=name,kind='ideal',t=t,posterior=[str(x) for x in L],hard=hard.tolist(),valid=valid))
                assert np.all((a@np.ones(w,dtype=np.uint8))%2==0)
                count+=1
            modules.append(dict(code=name,generator=int(gen),w=w,edges=len(a),degree=int(degrees[0]),patterns=count,rank=rank,checks=list(map(int,np.flatnonzero((h[:,active]).any(axis=1))))))
    # K3,3 reference from a real Gross matrix. Find bipartition and exact gauge.
    code=codes['bb144'];gen=pack(code.hz,code.hx)[0]
    active=np.flatnonzero(code.hz[gen]);a=code.hx[:,active];a=a[a.any(axis=1)]
    s=np.ones(len(a),np.uint8);w=len(active);assert w==6 and np.all(a.sum(axis=0)==3)
    solution=next(np.array(x,np.uint8) for x in product((0,1),repeat=w) if sum(x)==3 and np.array_equal((a@np.array(x,np.uint8))&1,s))
    gauge=1-2*solution.astype(int);o=[Fraction(1,4)]+[Fraction(0)]*(w-1)
    A=sum(gauge[i]*o[i] for i in range(w));assert A
    base=steps(a,s,Fraction(1),9,[[Fraction(0)]*w for _ in range(9)])
    for kind in ('static','alternating'):
        field=[o if kind=='static' or t%2==0 else [-x for x in o] for t in range(9)]
        pert=steps(a,s,Fraction(1),9,field)
        for t,((v,L,_,_),(pv,pL,hard,valid)) in enumerate(zip(base,pert)):
            dv=max(abs(x-y) for x,y in zip(v,pv));dl=max(abs(x-y) for x,y in zip(L,pL))
            assert dv<=Fraction(1,4)*(2**t-1) and dl<=Fraction(1,4)*(3*2**t-2)
            assert not valid
            traces.append(dict(code='bb144',kind=kind,t=t,dv=str(dv),dl=str(dl),valid=valid,hard=hard.tolist(),
                               exact_tilt_llr=[str(int(g)*sum(gauge[i]*field[t][i] for i in range(w))) for g in gauge]))
    # Conditional iid product proposals and coupled activation, module-local rescue ablation.
    levels=[];survival=[];coupled=[]
    for name in ('cube','toric5','toric7','bb72','bb144'):
        c=codes[name];ids=pack(c.hz,c.hx)[:8];L=len(ids);w=int(c.hz[ids[0]].sum())
        uniforms=rng.random((20000,L))
        for q in (0.,.1,.25,.5,.75,1.):
            mask=uniforms<q;m=mask.sum(axis=1)
            coupled.append(dict(code=name,L=L,q=q,empirical_mean=float(m.mean()),expected_mean=L*q,
                 empirical_failure=float(np.mean(m>0)),expected_failure=1-(1-q)**L,
                 max_nested_violation=int(np.sum((uniforms<q)&~(uniforms<min(1.,q+.01))))))
        for M in range(L+1):
            theoretical=2.**(-(w-1)*M)
            proposals=20000
            accept=int(rng.binomial(proposals,theoretical))
            # One local geometric event per module per round; repeated draws are paired by prefix.
            local=rng.random((10000,max(1,L),16))
            hits=local[:,:M,:]<.35
            first=np.argmax(hits,axis=2)+1 if M else np.empty((10000,0),int)
            if M:first=np.where(hits.any(axis=2),first,17)
            for t in (1,2,4,8,16):
                frozen=float(np.mean(np.all(first<=t,axis=1)))
                simultaneous=float(np.mean(np.all(hits[:,:,t-1],axis=1)))
                survival.append(dict(code=name,M=M,round=t,frozen_cdf=frozen,
                     frozen_theory=(1-.65**t)**M,unfrozen_simultaneous=simultaneous,
                     unfrozen_theory=.35**M))
            levels.append(dict(code=name,M=M,w=w,D=(w-1)*M,entropy=M,
                 acceptance=theoretical,proposal_trials=proposals,proposal_successes=accept,
                 hard_pin_actions=M))
    # Direct product proposals against actual parent matrix checks, on selected supports.
    proposals_data=[]
    for name in ('toric5','bb72','bb144'):
        c=codes[name];ids=pack(c.hz,c.hx)[:3]
        for M in range(1,len(ids)+1):
            active=np.concatenate([np.flatnonzero(c.hz[i]) for i in ids[:M]])
            h=c.hx[:,active];h=h[h.any(axis=1)]
            w=len(active)//M
            representatives=np.zeros(len(active),np.uint8)
            for i in range(M):representatives[i*w:i*w+w//2]=1
            s=(h@representatives)&1
            draws=rng.integers(0,2,size=(100000,len(active)),dtype=np.uint8)
            success=int(np.sum(np.all((draws@h.T)%2==s,axis=1)))
            assert np.array_equal((h@representatives)&1,(h@(representatives^np.ones(len(active),np.uint8)))&1)
            for i in range(M):
                block=h[:,i*w:(i+1)*w];block=block[block.any(axis=1)]
                for pin in (0,1):
                    solved=np.full(w,-1,dtype=np.int8);solved[0]=pin
                    target=(block@representatives[i*w:(i+1)*w])&1
                    while np.any(solved<0):
                        changed=False
                        for check,row in enumerate(block):
                            sites=np.flatnonzero(row);unknown=sites[solved[sites]<0]
                            if len(unknown)==1:
                                known=sites[solved[sites]>=0]
                                solved[unknown[0]]=target[check]^(int(solved[known].sum())&1)
                                changed=True
                        assert changed
                    assert np.array_equal((block@solved)&1,target)
            lo=beta.ppf(.025,success,len(draws)-success+1) if success else 0.
            hi=beta.ppf(.975,success+1,len(draws)-success) if success<len(draws) else 1.
            proposals_data.append(dict(acceptance_ci_lo=lo,acceptance_ci_hi=hi,
                   D_ci_lo=-math.log2(hi),D_ci_hi=-math.log2(lo) if lo else math.inf,code=name,M=M,w=w,trials=len(draws),accepted=success,
                   expected=2.**(-(w-1)*M),stderr=math.sqrt(2.**(-(w-1)*M)*(1-2.**(-(w-1)*M))/len(draws))))
    for filename,data in [('direct-proposals.csv',proposals_data),('levels.csv',levels),('coupled.csv',coupled),('survival.csv',survival)]:
        with (OUT/filename).open('w') as f:
            writer=csv.DictWriter(f,fieldnames=data[0].keys());writer.writeheader();writer.writerows(data)
    for filename,data in [('erasure.csv',stats),('modules.csv',modules)]:
        with (OUT/filename).open('w') as f:
            writer=csv.DictWriter(f,fieldnames=data[0].keys());writer.writeheader();writer.writerows(data)
    (OUT/'traces.json').write_text(json.dumps(traces,indent=2))
    (OUT/'config.json').write_text(json.dumps(dict(seed=SEED,syndrome='HX',stabilizers='HZ',p0=.1,
          support_random_samples=60,maximum_packed_modules=8,ideal_iterations=7,bias_iterations=9,
          amplitude='delta=lambda/4',syndrome_sweep='all balanced patterns for first two greedily packed generators',cpu_threads=1),indent=2))
    print(len(stats),len(modules),len(traces))

if __name__=='__main__':main()
