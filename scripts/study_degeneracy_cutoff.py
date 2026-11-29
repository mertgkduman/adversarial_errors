"""Posterior-defined difficulty channels on complete fibers, BB faults and restricted supports."""
import argparse
from collections import defaultdict
from itertools import combinations
import json
import math
from pathlib import Path
import gzip

import numpy as np
from bp_registry.canonical.compiled import CompiledBinaryFlooding
from bp_registry.canonical.fair_legs import FairLegConfig
from bp_registry.canonical.prior_tilt import PriorTiltDecoder, PriorTiltSpec
from bp_registry.canonical.schedules import EdgeTable
from bp_registry.circuit.paper_decoders import relay

from adversarial_errors.algebra import gf2_nullspace, gf2_rank
from adversarial_errors.codes import bb_code, surface_code
from run_controller_mechanisms import exact_fibers
from study_beam_convergence import RecordedBeam
from study_intervention_symmetry import make_code

OUT=Path('results/degeneracy-cutoff')
OLD=Path('results/intervention-symmetry')
SEED=26112911
RATES=(.02,.06,.10)
BOUNDS=(.5,1.,2.,4.,8.,16.)


def key(bits):
    return np.packbits(bits,bitorder='little').tobytes().hex()


def num(bits):
    return int.from_bytes(np.packbits(bits,bitorder='little').tobytes(),'little')


def product_mass(marg,words):
    return float(np.where(words,marg,1-marg).prod(axis=1).sum())


def affine_mass(marg,anchor,checks):
    """Sum independent Bernoulli mass in an affine space, including posterior-zero words."""
    free=(marg>0)&(marg<1)
    if not free.any():
        return 1.
    matrix=checks[:,free]
    basis=gf2_nullspace(matrix)
    if len(basis)>20:
        raise ArithmeticError('affine kernel exceeds exact enumeration budget')
    a=anchor[free].copy()[None,:]
    for row in basis:
        a=np.concatenate((a,a^row))
    return product_mass(marg[free],a)


def neglog(x):
    assert 0<x<=1+1e-9,x
    return max(0.,-math.log2(min(1.,x)))


def fiber_features(words,lz,h,p,complete):
    weights=words.sum(axis=1).astype(int)
    smallest=weights.min()
    prior=(p/(1-p))**(weights-smallest)
    prior/=prior.sum()
    labels=[key(z) for z in (words@lz.T)&1] if len(lz) else ['']*len(words)
    classes=defaultdict(list)
    for i,z in enumerate(labels):
        classes[z].append(i)
    result={}
    logh=ratio=multiplicity=qmix=lowmix=0.
    pi={}
    global_marg=prior@words
    hard=(global_marg>.5+1e-12).astype(np.uint8)
    s=(h@words[0])&1
    hardvalid=np.array_equal((h@hard)&1,s)
    sig=np.vstack((h,lz))
    # Class-revealed product, ordinary syndrome-product and tie-only bit MAP.
    tieprob=np.where(abs(global_marg-.5)<=1e-12,.5,hard.astype(float))
    oracle_valid=oracle_correct=tievalid=tiecorrect=0.
    for z,indices in classes.items():
        arr=words[indices]
        mass=float(prior[indices].sum())
        pi[z]=mass
        inside=prior[indices]/mass
        m=inside@arr
        m=np.where(arr.min(axis=0)==arr.max(axis=0),arr[0],m)
        total=(product_mass(m,arr) if complete else affine_mass(m,arr[0],sig))
        qmix+=mass*total
        logh-=mass*float(inside@np.log2(inside))
        member_w=weights[indices];w=member_w.min()
        leaders=arr[member_w==w]
        multiplicity+=mass*math.log2(len(leaders))
        if len(indices)>1:
            w1,w2=np.partition(member_w,1)[:2]
            ratio+=mass*(p/(1-p))**int(w2-w1)
        if w==smallest:
            marg=leaders.mean(axis=0)
            prob=product_mass(marg,arr) if complete else affine_mass(marg,leaders[0],sig)
            lowmix+=len(leaders)*prob
        if complete:
            val=product_mass(global_marg,arr)
            ties=product_mass(tieprob,arr)
            oracle_valid+=val;oracle_correct+=mass*val
            tievalid+=ties;tiecorrect+=mass*ties
    if not complete:
        # Only the syndrome constraint enters the hard-decision check. Class weights are known under truncation.
        oracle_valid=tievalid=oracle_correct=tiecorrect=None
    result.update(D=neglog(qmix),D0=neglog(lowmix/(weights==smallest).sum()),R=ratio,H=logh,
                  logM=multiplicity,sw=int(s.sum()),min_weight=int(smallest),
                  bit_map_valid=int(hardvalid),bit_map_success=pi.get(key((lz@hard)&1),0.)*hardvalid,
                  bit_random_valid=oracle_valid,bit_random_success=oracle_correct,
                  bit_tie_valid=tievalid,bit_tie_success=tiecorrect,pi=pi)
    return result


class Runs:
    def __init__(self,h,lz,p):
        self.h=h;self.lz=lz;self.p=p
        self.graph=CompiledBinaryFlooding.from_check_matrix(h)
        table=EdgeTable.from_check_matrix(h)
        L=np.full(h.shape[1],np.log((1-p)/p))
        self.tilt=PriorTiltDecoder(table,L,PriorTiltSpec(initial=10,round_len=5,rounds=8),SEED)
        cfg=FairLegConfig(initial_iterations=10,extra_iterations_per_unit=5,beam_width=2,beam_rounds=4,
            max_extra_units=16,max_extra_c2v_updates=100*int(h.sum()),solution_limit=1,v2c_gamma=1.)
        self.beam=RecordedBeam(h,p,cfg)

    def run(self,s,shot,seeds=4):
        out={}
        def store(method,candidate,valid,stage,cap,steps):
            valid=bool(valid)
            if valid:
                assert np.array_equal((self.h@candidate)&1,s)
            out.setdefault(method,[]).append([key((self.lz@candidate)&1) if valid else None,
                                              int(stage) if valid else cap+1,int(steps)])
        g=self.graph
        r=g.run_paper_bp(s,error_rate=self.p,max_iterations=50)
        store('SPA',r.candidate,r.converged,r.iterations,50,r.iterations)
        self.beam.reset(s)
        root=self.beam.initial_bp()
        store('MS10',root.candidate,root.converged,root.iterations,10,root.iterations)
        ms=self.beam._bp_segment(fixed=(),iterations=50,stage_id='MS50')
        store('MS50',ms.candidate,ms.converged,ms.iterations,50,ms.iterations)
        b=self.beam.run_beam(root)
        children=[u.segment for u in b.units if u.segment is not None]
        valid=root.converged or any(x.converged for x in children)
        depth=next((len(x.fixed) for x in children if x.converged),0)
        store('Beam',b.candidate,valid,depth,4,root.iterations+sum(x.iterations for x in children))
        cap=min(9,self.h.shape[1])
        gd=g.run_paper_bpgd(s,error_rate=self.p,sweeps_per_round=5,round_limit=cap)
        store('BPGD',gd.candidate,gd.converged,gd.rounds-1,cap-1,gd.iterations)
        d=self.tilt
        for j in range(seeds):
            seed=shot+1000000*j
            pt=d.decode(s,shot=seed)
            store('PriorTilt',pt.candidate,pt.converged,len(pt.trace),8,pt.iterations)
            rr=relay(d.rows,d.variables,d.prior,s,10,5,8,0.,-.24,.66,SEED,seed)
            store('Relay',rr[0],rr[2],len(rr[5])-1,8,rr[3])
        return out


def small(name):
    if name=='hgp3':
        from size_channel import get_code
        code=get_code(name)
    else:
        code=make_code(name)
    fibers=exact_fibers(code)
    for p in RATES:
        engine=Runs(code.hz,code.logical_z,p)
        if name=='hgp3':
            for shot,(target,words) in enumerate(fibers):
                s=target[len(code.hx):]
                f=fiber_features(words,code.logical_z,code.hz,p,True)
                w=words.sum(axis=1).astype(int)
                yield dict(code=name,kind='exact',p=p,weight=float(np.sum(p**w*(1-p)**(code.n-w))),
                           id=shot,s=key(s),f=f,runs=engine.run(s,shot))
            continue
        previous=OLD/f'{name}-{p:.2f}.jsonl.gz'
        with gzip.open(previous,'rt') as archive:
            for shot,((target,words),old) in enumerate(zip(fibers,map(json.loads,archive),strict=True)):
                s=target[len(code.hx):]
                assert key(s)==old['syndrome']
                f=fiber_features(words,code.logical_z,code.hz,p,True)
                runs=engine.run(s,shot)
                # Native aSCED evaluates a fixed batch in parallel; depth is uninformative.
                ac=old['asced']['candidate']
                az=None
                if ac is not None:
                    bit=np.unpackbits(np.frombuffer(bytes.fromhex(ac),np.uint8),bitorder='little')[:code.n]
                    az=key((code.logical_z@bit)&1)
                runs['aSCED']=[[az,None,sum(e['steps'] for e in old['asced']['events'])]]
                w=words.sum(axis=1).astype(int)
                mass=float(np.sum(p**w*(1-p)**(code.n-w)))
                assert abs(mass-old['population_weight'])<1e-11
                yield dict(code=name,kind='exact',p=p,weight=mass,id=shot,s=key(s),f=f,runs=runs)
                if p==.06 and name=='cube':
                    if shot==0:
                        dup=Runs(np.vstack((code.hz,code.hz[0])),code.logical_z,p)
                    yield dict(code='cube-redundant',kind='exact',p=p,weight=mass,id=shot,s=key(s),f=f,
                               runs=dup.run(np.r_[s,s[0]],shot))


def packing(code):
    hits=(code.hx.astype(int)@code.hz.T)>0
    conflict=hits.astype(int)@hits.T
    rng=np.random.default_rng(SEED)
    best=[]
    for _ in range(256):
        chosen=[]
        for i in rng.permutation(len(hits)):
            if not np.any(conflict[i,chosen]):
                chosen.append(int(i))
        if len(chosen)>len(best):
            best=chosen
    return sorted(best[:8])


def flagged(name):
    code=(make_code('bell') if name=='bell' else surface_code(int(name[5:])) if name.startswith('toric') else bb_code(int(name[2:])))
    rows=packing(code)
    groups=[np.flatnonzero(code.hx[i]) for i in rows]
    active=np.concatenate(groups)
    assert len(set(active))==len(active)
    h=code.hz[:,active];h=h[h.any(axis=1)]
    count=len(groups);w=len(groups[0])
    assert gf2_rank(h)==len(active)-count and np.all(h.sum(axis=1)==2)
    for i in range(count):
        assert np.all(h[:,i*w:(i+1)*w].sum(axis=1)%2==0)
    p=.06
    lz=code.logical_z[:,active];engine=Runs(h,lz,p)
    q=p/(1-p);z=q**w/(1+q**w)
    clean_prob=(1-z)**w+z**w
    rng=np.random.default_rng(SEED)
    hbin=lambda v: -(v*np.log2(v)+(1-v)*np.log2(1-v))
    for m in range(count+1):
        for shot in range(96):
            e=np.zeros((count,w),np.uint8)
            for i in rng.choice(count,m,replace=False):
                e[i,rng.choice(w,w//2,replace=False)]=1
            # Zero/full companions produce the same syndrome and same class.
            s=(h@e.ravel())&1
            label=key((lz@e.ravel())&1)
            D=m*(w-1)+(count-m)*neglog(clean_prob)
            prod=2.**(-D)
            f=dict(D=D,D0=m*(w-1),R=1. if m else q**w,H=m+(count-m)*hbin(z),logM=m,sw=int(s.sum()),
                   bit_map_valid=int(m==0),bit_map_success=int(m==0),bit_random_valid=prod,bit_random_success=prod,
                   bit_tie_valid=2.**(-m*(w-1)),bit_tie_success=2.**(-m*(w-1)),pi={label:1.})
            yield dict(code=name,kind='flagged',p=p,weight=1./(96*(count+1)),id=m*96+shot,
                       s=key(s),m=m,rows=rows,w=w,f=f,runs=engine.run(s,m*96+shot))


class Shell:
    """All errors through weight four for one syndrome, via unique ordered splits."""
    def __init__(self,h):
        self.n=h.shape[1]
        self.cols=[num(col) for col in h.T]
        self.pairs=defaultdict(list)
        for i,j in combinations(range(self.n),2):
            self.pairs[self.cols[i]^self.cols[j]].append((i,j))

    def words(self,s):
        sig=num(s)
        found=[()] if sig==0 else []
        found.extend((i,) for i,x in enumerate(self.cols) if x==sig)
        found.extend(self.pairs.get(sig,()))
        for i,col in enumerate(self.cols):
            found.extend((i,j,k) for j,k in self.pairs.get(sig^col,()) if j>i)
        for k,left in self.pairs.items():
            right=self.pairs.get(sig^k,())
            if right:
                found.extend((a,b,c,d) for a,b in left for c,d in right if b<c)
        arr=np.zeros((len(found),self.n),np.uint8)
        for i,supp in enumerate(found):
            arr[i,list(supp)]=1
        return arr


def bb(name):
    code=bb_code(int(name[2:]));shell=Shell(code.hz)
    rng=np.random.default_rng(SEED+code.n);cache={}
    for p in (.02,.04,.06):
        engine=Runs(code.hz,code.logical_z,p)
        for shot in range(768):
            e=(rng.random(code.n)<p).astype(np.uint8)
            s=(code.hz@e)&1
            k=key(s)
            if k not in cache:
                cache[k]=shell.words(s)
            words=cache[k]
            if e.sum()<=4:
                assert np.any(np.all(words==e,axis=1))
            f=fiber_features(words,code.logical_z,code.hz,p,False) if len(words) else {}
            yield dict(code=name,kind='bb-iid',p=p,weight=1/768,id=shot,s=k,error=key(e),
                       actual=key((code.logical_z@e)&1),error_w=int(e.sum()),f=f,runs=engine.run(s,shot,2))



def targeted(name):
    """Equal mixture of planted half and half plus one outside flip, on the full Tanner graph."""
    code=bb_code(int(name[2:]))
    p=.06;engine=Runs(code.hz,code.logical_z,p);shell=Shell(code.hz)
    rng=np.random.default_rng(SEED+2*code.n)
    cache={}
    for shot in range(768):
        gen=code.hx[rng.integers(len(code.hx))]
        half=rng.choice(np.flatnonzero(gen),3,replace=False)
        e=np.zeros(code.n,np.uint8);e[half]=1
        if shot%2:
            e[rng.choice(np.flatnonzero(gen==0))]=1
        s=(code.hz@e)&1;k=key(s)
        if k not in cache:
            words=shell.words(s)
            assert np.any(np.all(words==e,axis=1))
            cache[k]=fiber_features(words,code.logical_z,code.hz,p,False)
        yield dict(code=name,kind='bb-targeted',p=p,weight=1/768,id=shot,s=k,error=key(e),
                   generator=key(gen),error_w=int(e.sum()),f=cache[k],runs=engine.run(s,shot,4))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('kind',choices=['small','flagged','bb','targeted']);parser.add_argument('code')
    args=parser.parse_args()
    dest=OUT/f'{args.kind}-{args.code}.jsonl.gz'
    tmp=dest.with_suffix('.tmp')
    with gzip.open(tmp,'wt',compresslevel=3) as f:
        for row in {'small':small,'flagged':flagged,'bb':bb,'targeted':targeted}[args.kind](args.code):
            f.write(json.dumps(row,separators=(',',':'),allow_nan=False)+'\n')
    tmp.replace(dest)
