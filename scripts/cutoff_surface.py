"""Exact finite-noise class marginals and product probabilities for toric IID shots."""
import gzip
import json
import numpy as np
from adversarial_errors.algebra import gf2_row_basis
from adversarial_errors.codes import surface_code
from study_degeneracy_cutoff import OUT, Runs, SEED, fiber_features, key, neglog, num

BITS=np.unpackbits(np.arange(256,dtype=np.uint8)[:,None],axis=1,bitorder='little')
POPCOUNT=BITS.sum(axis=1).astype(np.uint8)


def span(rows):
    words=np.array([0],dtype='<u4')
    for row in rows:
        words=np.concatenate((words,words^num(row)))
    return words


class PackedFiber:
    def __init__(self,code):
        self.code=code
        self.stab=span(gf2_row_basis(code.hx))
        self.logical=span(code.logical_x)
        self.base=self.stab[None,:]^self.logical[:,None]

    def features(self,e,p):
        code=self.code
        reps=(self.base^num(e)).astype('<u4')
        words=reps.view('u1').reshape(*reps.shape,4)
        w=POPCOUNT[words].sum(axis=2)
        lo=int(w.min())
        odds=p/(1-p)
        prob=odds**(w.astype(int)-lo)
        mass=prob.sum(axis=1)
        pi=mass/mass.sum()
        def probits(arr,weights):
            return np.concatenate([np.bincount(byte,weights=weights,minlength=256)@BITS for byte in arr.T])
        def prod(arr,marg):
            lookup=np.where(BITS[None,:,:],marg.reshape(4,1,8),1-marg.reshape(4,1,8)).prod(axis=2)
            return np.prod([lookup[j,b] for j,b in enumerate(arr.T)],axis=0).sum()
        # There are four logical classes on the torus. Full enumeration includes every word.
        labels=[]
        margs=[]
        valid=lowvalid=lowcount=ratio=entropy=mult=0.
        for i,(arr,weights,ws,pr) in enumerate(zip(words,prob,w,pi,strict=True)):
            representative=np.unpackbits(arr[0],bitorder='little')[:code.n]
            labels.append(key((code.logical_z@representative)&1))
            v=weights/mass[i]
            m=probits(arr,v).clip(0.,1.)
            margs.append(m)
            valid+=pr*prod(arr,m)
            entropy-=pr*(v@np.log2(v))
            ww=np.partition(ws,1)[:2]
            ratio+=pr*odds**(int(ww[1])-int(ww[0]))
            ids=ws==ww[0]
            count=int(ids.sum())
            mult+=pr*np.log2(count)
            if ww[0]==lo:
                lowvalid+=count*prod(arr,probits(arr[ids],np.full(count,1/count)).clip(0.,1.))
                lowcount+=count
        marg=pi@np.array(margs)
        hard=(marg[:code.n]>.5+1e-12).astype(np.uint8)
        good=int(np.array_equal((code.hz@hard)&1,(code.hz@e)&1))
        classes=dict(zip(labels,pi,strict=True))
        ties=np.where(abs(marg-.5)<=1e-12,.5,(marg>.5).astype(float))
        rand=np.array([prod(arr,marg) for arr in words])
        tied=np.array([prod(arr,ties) for arr in words])
        return dict(D=neglog(valid),D0=neglog(lowvalid/lowcount),H=entropy,R=ratio,logM=mult,
                    min_weight=lo,sw=int(((code.hz@e)&1).sum()),pi=classes,bit_map_valid=good,
                    bit_map_success=good*classes.get(key((code.logical_z@hard)&1),0.),
                    bit_random_valid=rand.sum(),bit_random_success=pi@rand,
                    bit_tie_valid=tied.sum(),bit_tie_success=pi@tied)


def verify():
    rng=np.random.default_rng(SEED)
    code=surface_code(3);model=PackedFiber(code)
    for _ in range(8):
        e=rng.integers(2,size=code.n,dtype=np.uint8)
        arr=(model.base^num(e)).astype('<u4').ravel().view('u1').reshape(-1,4)
        words=np.unpackbits(arr,axis=1,bitorder='little')[:,:code.n]
        f=fiber_features(words,code.logical_z,code.hz,.06,True)
        g=model.features(e,.06)
        for k in f:
            if k=='pi':
                assert all(np.isclose(m,g[k][z],atol=1e-11) for z,m in f[k].items())
            else:
                assert np.isclose(f[k],g[k],atol=1e-10),(k,f[k],g[k])


if __name__=='__main__':
    verify()
    code=surface_code(4);model=PackedFiber(code);cache={}
    rng=np.random.default_rng(SEED+code.n)
    dest=OUT/'iid-toric4.jsonl.gz';tmp=dest.with_suffix('.tmp')
    with gzip.open(tmp,'wt') as out:
        for p in (.02,.06,.10):
            engine=Runs(code.hz,code.logical_z,p)
            for shot in range(768):
                e=(rng.random(code.n)<p).astype(np.uint8)
                s=(code.hz@e)&1
                k=(p,key(s))
                if k not in cache:
                    cache[k]=model.features(e,p)
                row=dict(code='toric4',kind='surface-iid',weight=1/768,id=shot,s=k[1],p=p,
                         error=key(e),actual=key((code.logical_z@e)&1),f=cache[k],runs=engine.run(s,shot))
                out.write(json.dumps(row,separators=(',',':'),allow_nan=False)+'\n')
    tmp.replace(dest)
