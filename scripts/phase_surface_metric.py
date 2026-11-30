"""Exact phase posterior on sampled toric syndromes by enumerating stabilizer cosets."""
import gzip
import json
import math
import time
from pathlib import Path

import numpy as np
from scipy.special import expit,logsumexp,xlogy
from adversarial_errors.algebra import gf2_rank,gf2_row_basis
from adversarial_errors.codes import surface_code
from cutoff_surface import BITS,POPCOUNT,span
from phase_metric import bounds,bounds_from_logs,llr_logs,entropy,hbits
from study_degeneracy_cutoff import key,num

OUT=Path('results/phase-consistency/natural')
def unpack(s,n):
    return np.unpackbits(np.frombuffer(bytes.fromhex(s),np.uint8),bitorder='little')[:n]

class PhaseFiber:
    def __init__(self,c):
        self.c=c
        self.base=span(gf2_row_basis(c.hz))[None,:]^span(c.logical_z)[:,None]
        assert gf2_rank(np.vstack((c.hx,c.logical_x)))==c.n-gf2_rank(c.hz)
        assert self.base.shape==(4,2**gf2_rank(c.hz))

    def metrics(self,e,p,llr=None):
        c=self.c
        vals=(self.base^num(e)).astype('<u4')
        arr=vals.view('u1').reshape(*vals.shape,4)
        w=POPCOUNT[arr].sum(axis=2).astype(int)
        logw=w*np.log(p)+(c.n-w)*np.log1p(-p)
        lognorm=logsumexp(logw)
        q=np.exp(logw-lognorm)
        class_mass=q.sum(axis=1)
        labels=[]
        for x in arr[:,0]:
            rep=np.unpackbits(x,bitorder='little')[:c.n]
            labels.append(key((c.logical_x@rep)&1))
        assert len(set(labels))==4
        pn=int(round(100*p));den=100
        integers=[pn**j*(den-pn)**(c.n-j) for j in range(c.n+1)]
        exact=[sum(int(v)*integers[j] for j,v in enumerate(np.bincount(wi,minlength=c.n+1))) for wi in w]
        best=min((j for j in range(4) if exact[j]==max(exact)),key=lambda j:labels[j])
        def marg(a,pr):
            return np.concatenate([np.bincount(a[:,:,j].ravel(),weights=pr.ravel(),minlength=256)@BITS for j in range(4)])[:c.n]
        def product(a,m=None,llr=None):
            # Per-byte log probabilities avoid underflow and handle m=0 or 1 exactly.
            table=np.empty((4,256))
            if llr is not None:
                log0,log1=llr_logs(llr)
                log0=np.r_[log0,np.zeros(32-len(log0))].reshape(4,8)
                log1=np.r_[log1,np.full(32-len(log1),-np.inf)].reshape(4,8)
                for j in range(4):
                    table[j]=np.where(BITS,log1[j],log0[j]).sum(axis=1)
            else:
                m=np.r_[m,np.zeros(32-len(m))].reshape(4,8)
                for j in range(4):
                    table[j]=(xlogy(BITS,m[j])+xlogy(1-BITS,1-m[j])).sum(axis=1)
            lp=np.zeros(a.shape[:-1])
            for j in range(4):lp+=table[j,a[...,j]]
            return -float(logsumexp(lp))/np.log(2),lp
        m=marg(arr,q);qc=q[best:best+1]/class_mass[best];ac=arr[best:best+1];mc=marg(ac,qc)
        ds,lps=product(arr,m);dc,lpc=product(ac,mc)
        HL=entropy(class_mass);HE=entropy(q.ravel())
        hclasses=[entropy((q[j]/class_mass[j]).ravel()) for j in range(4)]
        HD=float(np.dot(class_mass,hclasses));HS=hclasses[best]
        tcs=hbits(m)-HE;tcc=hbits(mc)-HS
        for pr,lp,A,D,tc in [(q,lps,ds,ds,tcs),(qc,lpc,dc,dc,tcc)]:
            positive=pr>0
            kl=float(np.sum(pr[positive]*(np.log(pr[positive])-lp[positive]))/np.log(2)-D)
            assert abs(kl-(tc-D))<1e-8
            assert D<=tc+1e-8
        assert abs(HE-HL-HD)<1e-8
        s=(c.hx@e)&1
        for mm,D,target in [(m,ds,None),(mc,dc,labels[best])]:
            mode=(mm>.5+1e-12).astype(np.uint8)
            inside=np.array_equal((c.hx@mode)&1,s)
            if target is not None:inside &= key((c.logical_x@mode)&1)==target
            assert inside or D>=1-1e-8
        dlow,ddis=bounds(c.hx,s,m)
        assert dlow<=ds+1e-8 and ddis<=ds+1e-8
        out=dict(code='toric4',n=c.n,k=c.k,p=p,s=key(s),weight=float(np.exp(lognorm)),
                 pi=dict(zip(labels,map(float,class_mass))),pi_star=float(class_mass[best]),
                 c_star=labels[best],tie_rule='lexicographically smallest packed logical-X label at exact rational BSC class-mass tie',
                 H_L=HL,H_D=HD,H_D_star=HS,H_E=HE,D_ind_syndrome_exact=ds,D_ind_class_exact=dc,
                 TC_syndrome=tcs,TC_class=tcc,syndrome_lower_exact=dlow,disjoint_lower_exact=ddis)
        if llr is not None:
            mbp=expit(-np.array(llr));out['D_ind_syndrome_bp_5']=product(arr,llr=np.array(llr))[0]
            out['syndrome_lower_bp_5'],out['disjoint_lower_bp_5']=bounds(c.hx,s,mbp) if np.all((mbp>0)&(mbp<1)) else bounds_from_logs(c.hx,s,*llr_logs(llr))
        return out

def verify():
    import json
    from phase_metric import code_for
    c=surface_code(3);model=PhaseFiber(c)
    # Independent earlier exhaustive phase-fiber enumeration, including exact class labels.
    old={}
    with gzip.open('results/phase-consistency/metrics/toric.jsonl.gz','rt') as src:
        for r in map(json.loads,src):
            if r['p']==.06:old[r['s']]=r
    rng=np.random.default_rng(31814)
    for _ in range(20):
        e=rng.integers(2,size=c.n,dtype=np.uint8)
        r=model.metrics(e,.06);ref=old[r['s']]
        for name in ['weight','pi_star','H_L','H_D','H_D_star','H_E','D_ind_syndrome_exact','D_ind_class_exact','TC_syndrome','TC_class']:
            assert np.isclose(r[name],ref[name],atol=1e-9),(name,r[name],ref[name])
        assert r['c_star']==ref['c_star']
        assert all(np.isclose(v,ref['pi'][k]) for k,v in r['pi'].items())
    print('20 independent distance-3 comparisons passed',flush=True)

def main():
    verify();model=PhaseFiber(surface_code(4));cache={}
    dest=OUT/'toric4-metrics.jsonl.gz';tmp=dest.with_suffix('.tmp');start=time.time()
    with gzip.open(OUT/'toric4.jsonl.gz','rt') as src,gzip.open(tmp,'wt') as dst:
        for r in map(json.loads,src):
            k=(r['p'],r['s'])
            if k not in cache:
                e=unpack(r['error'],32)
                cache[k]=model.metrics(e,r['p'],r['early_L'])
            dst.write(json.dumps(dict(cache[k],id=r['id']),separators=(',',':'),allow_nan=False)+'\n')
    tmp.replace(dest);print('records',len(cache),'unique; seconds',time.time()-start,flush=True)
if __name__=='__main__':main()
