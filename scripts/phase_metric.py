"""Exact phase-error posterior consistency metrics, GF(2) coset audits and BP diagnostics."""
import gzip
import json
import math
from pathlib import Path
import time
import numpy as np
from scipy.special import logsumexp,expit,xlogy
from adversarial_errors.models import CSSCode
from adversarial_errors.algebra import gf2_rank
from run_controller_mechanisms import exact_fibers
from size_channel import get_code
from study_intervention_symmetry import make_code
from study_degeneracy_cutoff import key
from bp_registry.canonical.compiled import CompiledBinaryFlooding, _paper_binary_sweep_into, _candidate_matches

OUT=Path('results/phase-consistency/metrics')

def code_for(name):
    if name=='hgp3':return get_code(name)
    if name=='bb18':
        from adversarial_errors.codes import _bivariate_matrix
        a=_bivariate_matrix(3,3,(('1',0),('x',1),('y',1)))
        b=_bivariate_matrix(3,3,(('1',0),('x',2),('y',2)))
        return CSSCode('bb18-exploratory',np.hstack((a,b)),np.hstack((b.T,a.T)))
    return make_code(name)

def product_logmass(words,m):
    m=np.clip(m,0,1)
    logs=np.sum(xlogy(words,m)+xlogy(1-words,1-m),axis=1)
    return float(logsumexp(logs))

def entropy(p):
    return float(-np.sum(xlogy(p,p))/np.log(2))

def hbits(m):
    return float(-np.sum(xlogy(m,m)+xlogy(1-m,1-m))/np.log(2))

def diagnostic(words,m):
    logA=product_logmass(words,m)
    D=max(0.,-logA/np.log(2))
    return D,logA

def bounds_from_logs(H,s,log0,log1):
    """Independent parity acceptance in log space, retaining exact zero probabilities."""
    vals=[]
    for row,target in zip(H,s,strict=True):
        even,odd=0.,-np.inf
        for i in np.flatnonzero(row):
            even,odd=np.logaddexp(even+log0[i],odd+log1[i]),np.logaddexp(odd+log0[i],even+log1[i])
        vals.append(-float((even,odd)[target])/np.log(2))
    vals=np.asarray(vals)
    order=np.argsort(-vals,kind='stable');used=np.zeros(H.shape[1],bool);total=0.
    for i in order:
        supp=H[i].astype(bool)
        if not np.any(used&supp):
            total+=vals[i];used|=supp
    return float(vals.max(initial=0)),float(total)


def bounds(H,s,m):
    m=np.clip(np.asarray(m,float),0,1)
    a=(1+(1-2*s.astype(float))*np.prod(np.where(H,1-2*m,1.),axis=1))/2
    if np.any(a<1e-12):
        with np.errstate(divide='ignore'):
            return bounds_from_logs(H,s,np.log1p(-m),np.log(m))
    vals=-np.log2(a)
    order=np.argsort(-vals);used=np.zeros(len(m),bool);total=0.
    for i in order:
        supp=H[i].astype(bool)
        if not np.any(used&supp):
            total+=vals[i];used|=supp
    return float(vals.max(initial=0)),float(total)


def llr_logs(llr):
    llr=np.asarray(llr,float)
    return -np.logaddexp(0.,-llr),-np.logaddexp(0.,llr)


def diagnostic_llr(words,llr):
    log0,log1=llr_logs(llr)
    # np.where avoids 0 * -infinity for an exactly forced bit.
    logs=np.where(words,log1,log0).sum(axis=1)
    logA=float(logsumexp(logs))
    return max(0.,-logA/np.log(2)),logA


def fourier(H,s,m):
    # Independent row basis and syndrome correspondence via explicit row operations.
    aug=np.c_[H,s].copy();rank=0
    for j in range(H.shape[1]):
        rows=np.flatnonzero(aug[rank:,j])
        if not len(rows):continue
        z=rank+rows[0];aug[[rank,z]]=aug[[z,rank]]
        for i in range(len(aug)):
            if i!=rank and aug[i,j]:aug[i]^=aug[rank]
        rank+=1
    assert not np.any(aug[rank:,-1])
    assert rank<=15
    rows=aug[:rank,:-1];sy=aug[:rank,-1]
    vals=np.arange(1<<rank,dtype=np.uint32)
    bits=((vals[:,None]>>np.arange(rank,dtype=np.uint32))&1).astype(np.uint8)
    masks=(bits@rows)&1
    signs=1-2*((bits@sy)&1).astype(float)
    return float(np.dot(signs,np.prod(np.where(masks,1-2*m,1.),axis=1))/len(vals))

def bp_trace(H,s,p):
    g=CompiledBinaryFlooding.from_check_matrix(H)
    ptr=g.row_ptr;var=g.variables
    prior=np.full(H.shape[1],np.log((1-p)/p));old=prior[var].copy()
    c=np.empty(len(var));post=np.empty(len(prior));candidate=np.empty(len(prior),np.uint8);new=np.empty(len(var))
    trace=[]
    for t in range(50):
        _paper_binary_sweep_into(ptr,var,prior,old,s,c,post,candidate,new)
        old,new=new,old
        if t in (0,1,4,9,19,49):
            trace.append(dict(iteration=t+1,llr=post.tolist(),valid=bool(_candidate_matches(ptr,var,candidate,s))))
        if _candidate_matches(ptr,var,candidate,s):break
    return post.copy(),candidate.copy(),t+1,trace

def run(name):
    c=code_for(name);H=c.hx;G=c.hz
    assert c.n<=18 and np.all((H@G.T)%2==0)
    assert gf2_rank(np.vstack((H,c.logical_x)))==c.n-gf2_rank(G)
    # Existing alphabet enumerator groups by original two-sector syndrome. Phase syndrome is first HX block.
    fake=CSSCode('swapped',c.hz,c.hx)
    fibers=exact_fibers(fake)
    for p in (.02,.06,.10):
        for target,words in fibers:
            s=target[len(fake.hx):]
            # fake HZ=original HX
            labels=(words@c.logical_x.T)&1
            labels=np.array([key(x) for x in labels])
            unique,idx=np.unique(labels,return_inverse=True)
            w=words.sum(axis=1).astype(int);l=w*np.log(p)+(c.n-w)*np.log1p(-p)
            norm=logsumexp(l);q=np.exp(l-norm)
            masses=np.bincount(idx,weights=q,minlength=len(unique))
            # Integer numerators provide exact BSC class-MAP and tie decisions.
            pn=int(round(100*p));den=100
            integer_weights=[pn**j*(den-pn)**(c.n-j) for j in range(c.n+1)]
            exact_class=[sum(int(count)*integer_weights[j] for j,count in enumerate(
                np.bincount(w[idx==i],minlength=c.n+1))) for i in range(len(unique))]
            best=exact_class.index(max(exact_class))
            choose=idx==best;arr=words[choose];qc=q[choose]/masses[best]
            m=q@words;mc=qc@arr
            # Every class has exactly the stabilizer-span size, and labels define the affine coset.
            assert all(np.count_nonzero(idx==i)==2**gf2_rank(G) for i in range(len(unique)))
            Htot=entropy(q);HL=entropy(masses)
            HD=sum(float(masses[i])*entropy(q[idx==i]/masses[i]) for i in range(len(unique)))
            Hstar=entropy(qc)
            assert abs(Htot-HL-HD)<1e-9
            ds,la=diagnostic(words,m);dc,lc=diagnostic(arr,mc)
            # Check selection by observed syndrome for confidence gates and severity bins.
            for gate in (.9,.99):
                for lo,hi in ((0.,.5),(.5,1.),(1.,2.),(2.,4.),(4.,8.),(8.,float('inf'))):
                    selected=masses[best]>=gate and lo<=ds<hi
                    if selected:
                        selected_joint=np.exp(l-norm) * int(selected)
                        assert np.allclose(selected_joint/selected_joint.sum(),q,rtol=1e-13,atol=1e-15)
            tcs=hbits(m)-Htot;tcc=hbits(mc)-Hstar
            assert ds<=tcs+1e-8 and dc<=tcc+1e-8
            # Explicit KL using logs rather than the algebraic subtraction alone.
            for a,prob,mm,D,tc,logA in [(words,q,m,ds,tcs,la),(arr,qc,mc,dc,tcc,lc)]:
                logprod=np.sum(xlogy(a,mm)+xlogy(1-a,1-mm),axis=1)
                kl=float(np.sum(prob*(np.log(prob)-logprod+logA))/np.log(2))
                assert abs(kl-(tc-D))<1e-8
                mode=(mm>.5+1e-12).astype(np.uint8)
                if not np.any(np.all(a==mode,axis=1)):assert D>=1-1e-8
            low,dis=bounds(H,s,m);assert low<=ds+1e-8 and dis<=ds+1e-8
            augmented=np.vstack((H,c.logical_x))
            target_class=(augmented@arr[0])&1
            class_low,class_dis=bounds(augmented,target_class,mc)
            assert class_low<=dc+1e-8 and class_dis<=dc+1e-8
            if len(fibers)<300:
                ft=fourier(H,s,m)
                assert abs(ft-np.exp(la))<1e-9
            start=time.perf_counter_ns();post,cand,steps,trace=bp_trace(H,s,p);bp_ns=time.perf_counter_ns()-start
            mbp=expit(-post);start=time.perf_counter_ns()
            dbp,_=diagnostic_llr(words,post);diagnostic_ns=time.perf_counter_ns()-start
            start=time.perf_counter_ns();bl,bd=bounds(H,s,mbp) if np.all((mbp>0)&(mbp<1)) else bounds_from_logs(H,s,*llr_logs(post));bound_ns=time.perf_counter_ns()-start
            assert bl<=dbp+1e-8 and bd<=dbp+1e-8
            residual=int(np.count_nonzero(((H@cand)&1)^s))
            yield dict(code=name,n=c.n,k=c.k,p=p,s=key(s),weight=float(np.exp(norm)),pi=dict(zip(unique,masses)),
              c_star=str(unique[best]),tie_rule='lexicographically smallest packed logical-X label at exact rational BSC class-mass tie',
              pi_star=float(masses[best]),H_L=HL,H_D=HD,H_D_star=Hstar,H_E=Htot,
              D_ind_syndrome_exact=ds,D_ind_class_exact=dc,TC_syndrome=tcs,TC_class=tcc,
              syndrome_lower_exact=low,disjoint_lower_exact=dis,class_lower_exact=class_low,class_disjoint_lower_exact=class_dis,D_ind_syndrome_bp=dbp,
              syndrome_lower_bp=bl,disjoint_lower_bp=bd,bp_valid=bool(np.array_equal((H@cand)&1,s)),
              bp_label=key((c.logical_x@cand)&1),bp_steps=steps,bp_residual_check_weight=residual,bp_marginal_uncertainty=hbits(mbp),exact_marginal_uncertainty=hbits(m),bp_ns=bp_ns,diagnostic_ns=diagnostic_ns,bound_ns=bound_ns,
              trace=trace if int.from_bytes(bytes.fromhex(key(s)),'little')<2 else [])

if __name__=='__main__':
    import sys
    OUT.mkdir(parents=True,exist_ok=True)
    name=sys.argv[1];path=OUT/(name+'.jsonl.gz');tmp=path.with_suffix('.tmp')
    with gzip.open(tmp,'wt') as f:
        for r in run(name):f.write(json.dumps(r,separators=(',',':'),allow_nan=False)+'\n')
    tmp.replace(path)
