"""Automorphism stratification and ideal/modified finite-horizon module trajectories."""
import csv,json,math
from itertools import combinations,permutations
from pathlib import Path
import numpy as np
from adversarial_errors.codes import bb_code,surface_code
from study_intervention_symmetry import make_code
from phase_structures import OUT,pack

def sweep(h,s,prior,old,alpha=1.,damp=0.,clip=np.inf,layered=False):
    rows,cols=np.nonzero(h);new=old.copy();c=np.zeros(len(rows))
    if layered:
        # Sequential check-to-variable updates with posterior retained across layers.
        post=prior.copy()
        for j in range(len(h)):
            ix=np.flatnonzero(rows==j)
            for e in ix:
                other=ix[ix!=e][0]; c[e]=(-1 if s[j] else 1)*old[other]*alpha
            for e in ix:post[cols[e]]+=c[e]
            for e in ix:new[e]=np.clip(post[cols[e]]-c[e],-clip,clip)
    else:
        for e,j in enumerate(rows):
            ix=np.flatnonzero(rows==j);other=ix[ix!=e][0]
            c[e]=(-1 if s[j] else 1)*old[other]*alpha
        post=prior.copy()
        for e,i in enumerate(cols):post[i]+=c[e]
        fresh=post[cols]-c
        new=np.clip(damp*old+(1-damp)*fresh,-clip,clip)
    return new,post

def layered_sweep(h,s,prior,old_c,order):
    """Persistent layered min-sum with current posterior and C2V replacement."""
    rows,cols=np.nonzero(h)
    post=prior.copy()
    for edge,i in enumerate(cols):
        post[i]+=old_c[edge]
    c=old_c.copy()
    for j in order:
        edges=np.flatnonzero(rows==j)
        incoming=post[cols[edges]]-c[edges]
        fresh=np.empty(len(edges))
        for pos in range(len(edges)):
            other=np.delete(incoming,pos)
            fresh[pos]=(-1 if s[j] else 1)*np.prod(np.sign(other))*np.min(np.abs(other))
        post[cols[edges]]+=fresh-c[edges]
        c[edges]=fresh
    return c,post

def main():
    mods=[];orbits=[];abl=[];paths=[];recovery=[];seeds=128;horizon=24
    for name,c in [('cube',make_code('cube')),('toric5',surface_code(5)),('bb72',bb_code(72)),('bb144',bb_code(144))]:
        ids=pack(c.hz,c.hx)
        for gen in ids[:1]:
            active=np.flatnonzero(c.hz[gen]);h=c.hx[:,active];h=h[h.any(axis=1)];w=len(active)
            edges={tuple(np.flatnonzero(row)) for row in h}
            autos=[p for p in permutations(range(w)) if {tuple(sorted((p[a],p[b]))) for a,b in edges}==edges]
            patterns=list(combinations(range(w),w//2));remaining=set(patterns);partition=[]
            while remaining:
                a=min(remaining);orbit={tuple(sorted(p[i] for i in a)) for p in autos};orbit &= set(patterns)
                partition.append(orbit);remaining-=orbit
            graph='K3,3' if w==6 and len(edges)==9 and any(all((i in side)!=(j in side) for i,j in edges) for side in combinations(range(w),3)) else 'C4' if w==4 and len(edges)==4 else 'other'
            mods.append(dict(code=name,gen=int(gen),graph=graph,automorphisms=len(autos),orbits=[len(x) for x in partition]))
            for oi,orbit in enumerate(partition):
                for k in sorted(orbit):orbits.append(dict(code=name,generator=int(gen),orbit=oi,half=' '.join(map(str,k))))
            for oi,orbit in enumerate(partition):
                for k in sorted(orbit):
                    e=np.zeros(w,np.uint8);e[list(k)]=1;s=(h@e)&1
                    for label,alpha,damp,clip,layer in [('ideal',1.,0.,np.inf,False),('clip',1.,0.,4.,False),('nms',.75,0.,np.inf,False),('damping',1.,.5,np.inf,False),('sequential-reference',1.,0.,np.inf,True),('layered-forward',1.,0.,np.inf,False),('layered-reverse',1.,0.,np.inf,False)]:
                        old=np.ones(int(h.sum()));first=None
                        for t in range(12):
                            if label.startswith('layered-'):
                                if t==0:old=np.zeros(int(h.sum()))
                                order=range(len(h)) if label=='layered-forward' else range(len(h)-1,-1,-1)
                                old,post=layered_sweep(h,s,np.ones(w),old,order)
                            else:
                                old,post=sweep(h,s,np.ones(w),old,alpha,damp,clip,layer)
                            hard=(post<=0).astype(np.uint8);valid=bool(np.array_equal((h@hard)&1,s))
                            if valid and first is None:first=t+1
                            if k==min(orbit):paths.append(dict(code=name,orbit=oi,rule=label,t=t+1,llr=post.tolist(),valid=valid))
                        abl.append(dict(code=name,orbit=oi,half=' '.join(map(str,k)),rule=label,first=first))
            # Local restart-free dynamic fields using immutable streams for each module and trial.
            if name not in ('toric5','bb144'):continue
            patterns=[np.array([int(i in k) for i in range(w)],np.uint8) for k in patterns]
            for M in (1,2,4):
                random=np.random.default_rng(419).random((seeds,4,horizon,w))
                validity=np.zeros((seeds,M,horizon),bool)
                for r in range(seeds):
                    for j in range(M):
                        e=patterns[0];sy=(h@e)&1;old=np.ones(int(h.sum()))
                        for t in range(horizon):
                            # independent replacement field on each site, +/- 3 lambda
                            prior=1+3*np.where(random[r,j,t]<.5,-1,1)
                            old,post=sweep(h,sy,prior,old,clip=4.)
                            validity[r,j,t]=np.array_equal((h@(post<=0).astype(np.uint8))&1,sy)
                first=np.maximum.accumulate(validity,axis=2)
                for t in (1,2,4,8,12,24):
                    # Pattern choice couples modules deterministically; compare empirical product per-module CDF.
                    F=first[:,:,t-1].mean(axis=0);frozen=np.all(first[:,:,t-1],axis=1).mean()
                    actual=np.all(validity[:,:,t-1],axis=1).mean()
                    first_simultaneous=np.any(np.all(validity[:,:,:t],axis=1),axis=1).mean()
                    lost=np.mean(np.any(first[:,:,:t]&~validity[:,:,:t],axis=(1,2)))
                    recovery.append(dict(code=name,M=M,t=t,trials=seeds,frozen=frozen,
                                         independent_product=float(np.prod(F)),
                                         iid_power=float(F[0]**M),
                                         iid_power_mc_se=float(np.sqrt((F[0]**M)*(1-F[0]**M)/seeds)),
                                         binomial_se=float(np.sqrt(frozen*(1-frozen)/seeds)),
                                         simultaneous=actual,first_simultaneous_cdf=first_simultaneous,ever_lost=lost))
    (OUT/'graph-orbits.json').write_text(json.dumps(mods,indent=2))
    (OUT/'production-convention-traces.json').write_text(json.dumps(paths,indent=2))
    for file,data in [('orbits.csv',orbits),('update-ablations.csv',abl),('local-bp-survival.csv',recovery)]:
        with (OUT/file).open('w') as f:
            writer=csv.DictWriter(f,fieldnames=data[0]);writer.writeheader();writer.writerows(data)
if __name__=='__main__':main()
