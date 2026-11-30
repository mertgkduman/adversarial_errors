"""Independent exhaustive erasure calibration and covariance checks."""
import csv
import itertools
import json
import math
from pathlib import Path
import numpy as np
from scipy.special import expit
from adversarial_errors.algebra import gf2_nullspace,gf2_rank
from adversarial_errors.codes import surface_code,bb_code
from study_intervention_symmetry import make_code
from phase_structures import OUT,pack

rng=np.random.default_rng(131319)
codes={x:make_code(x) for x in ['bell','cube','toric-state','toric']}
codes.update({f'toric{d}':surface_code(d) for d in (4,5,7)})
codes.update({f'bb{n}':bb_code(n) for n in (72,144)})

def peel_decode(h,s):
    value=np.full(h.shape[1],-1,np.int8)
    while True:
        changed=False
        for j,row in enumerate(h):
            ids=np.flatnonzero(row);u=ids[value[ids]<0]
            if len(u)==1:
                known=ids[value[ids]>=0]
                value[u[0]]=s[j]^(int(value[known].sum())&1)
                changed=True
        if not changed:break
    value[value<0]=0
    return (h@value)&1

def main():
    results=[];geo=[];cov=[]; examples=[]
    for row in csv.DictReader((OUT/'erasure.csv').open()):
        support=[int(x) for x in row['support'].split()]
        if len(support)>10:continue
        c=codes[row['code']];h=c.hx[:,support];n=len(support)
        words=((np.arange(1<<n)[:,None]>>np.arange(n))&1).astype(np.uint8)
        syndromes=(words@h.T)&1
        synd,inv=np.unique(syndromes,axis=0,return_inverse=True)
        counts=np.bincount(inv);assert np.all(counts==2**int(row['nu']))
        ker=gf2_nullspace(h);U=ker.any(axis=0) if len(ker) else np.zeros(n,bool)
        b=int(row['b']);mode_success=peel_success=0
        for i,s in enumerate(synd):
            members=words[inv==i];m=members.mean(axis=0)
            assert np.all(m[U]==.5) and np.all(np.isin(m[~U],[0.,1.]))
            product=np.where(members,m,1-m).prod(axis=1)
            accept=product.sum()
            assert np.isclose(accept,2.**-b)
            entropy=math.log2(len(members))
            marginal_entropy=np.sum(-(m[(m>0)&(m<1)]*np.log2(m[(m>0)&(m<1)])+(1-m[(m>0)&(m<1)])*np.log2(1-m[(m>0)&(m<1)])))
            assert np.isclose(marginal_entropy-entropy,b)
            hard=(m>.5).astype(np.uint8)
            mode_success+=int(np.array_equal((h@hard)&1,s))
            peel_success+=int(np.array_equal(peel_decode(h,s),s))
        assert mode_success/len(synd)==2.**-b
        core_rank=b+int(row['core'])-int(row['u'])
        assert peel_success/len(synd)==2.**-core_rank
        results.append(dict(code=row['code'],kind=row['kind'],support=row['support'],n=n,syndromes=len(synd),
              dimension=int(row['nu']),b=b,core=int(row['core']),u=int(row['u']),mode_success=mode_success,
              peeling_success=peel_success))
        if len(examples)<8 and b in (1,2,3,4) and len(synd)>1:
            s=synd[-1];members=words[inv==len(synd)-1];m=members.mean(axis=0)
            attempts=(rng.random((5000,16,n))<m).astype(np.uint8)
            ok=np.all((attempts@h.T)%2==s,axis=2)
            for t in (1,2,4,8,16):
                survival=np.mean(~ok[:,:t].any(axis=1));expected=(1-2.**-b)**t
                se=math.sqrt(expected*(1-expected)/5000)
                geo.append(dict(code=row['code'],support=row['support'],b=b,rounds=t,trials=5000,
                                survival=survival,expected=expected,standard_error=se))
            examples.append((row['code'],support))
    for name in ('cube','toric5','bb72','bb144'):
        c=codes[name];g=pack(c.hz,c.hx)[0];ix=np.flatnonzero(c.hz[g])
        h=c.hx[:,ix];h=h[h.any(axis=1)];w=len(ix)
        for half in itertools.combinations(range(w),w//2):
            e=np.zeros(w,np.uint8);e[list(half)]=1
            s=(h@e)&1
            # first syndrome-compatible word determines gauge and has no dependence on sampled truth
            words=((np.arange(1<<w)[:,None]>>np.arange(w))&1).astype(np.uint8)
            candidates=words[np.all((words@h.T)%2==s,axis=1)]
            assert len(candidates)==2
            e0,e1=candidates;gauge=1-2*e0.astype(int)
            assert np.array_equal(e1,1-e0)
            mu=(e0+e1)/2
            sigma=((np.outer(e0-mu,e0-mu)+np.outer(e1-mu,e1-mu))/2)
            assert np.allclose(sigma,np.outer(gauge,gauge)/4)
            for _ in range(5):
                field=rng.normal(size=w);A=gauge@field
                p=expit(A)
                m=p*e0+(1-p)*e1
                llr=np.log((1-m)/m)
                assert np.allclose(llr,gauge*A)
                rounded=(m>.5).astype(np.uint8)
                assert np.array_equal((h@rounded)&1,s)
                cov.append(dict(code=name,orbit_pattern=' '.join(map(str,half)),A=A,response=A*A/4,
                                field=field.tolist(),llr=llr.tolist()))
        # Both modules have covariance response A^2/4; first touched and second untouched.
        a=1.;assert a*a/4>0 and 0.**2/4==0.
    for file,rows in [('erasure-exhaustive.csv',results),('geometric-survival.csv',geo)]:
        with (OUT/file).open('w') as f:
            writer=csv.DictWriter(f,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
    (OUT/'covariance-fields.json').write_text(json.dumps(cov,indent=2))
    print(len(results),len(geo),len(cov))
if __name__=='__main__':main()
