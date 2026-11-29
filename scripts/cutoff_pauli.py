"""Small exhaustive four-state extension using the canonical BP4 and sector kernels."""
import gzip
import json
import numpy as np
from adversarial_errors.models import CSSCode
from run_degeneracy_channel import GRID, logical_labels, predictions, prepared_decoder, syndromes
from study_degeneracy_cutoff import OUT, RATES, key, make_code, neglog


def features(code,arr,p):
    labels=logical_labels(code,arr)
    label,ix=np.unique(labels,axis=0,return_inverse=True)
    ix=ix.ravel()
    w=np.count_nonzero(arr,axis=1)
    odds=p/(3*(1-p))
    raw=odds**(w-w.min());prior=raw/raw.sum()
    eye=np.eye(4); sites=np.arange(code.n)
    def marg(words,pr):
        return np.einsum('r,rva->va',pr,eye[words])
    def prod(m,words):
        return m[sites,words].prod(axis=1).sum()
    m=marg(arr,prior)
    tie=np.isclose(m,m.max(axis=1)[:,None],rtol=0,atol=1e-12)
    hard=tie.argmax(axis=1).astype(np.uint8)
    tie=tie/tie.sum(axis=1)[:,None]
    s=syndromes(code,arr[:1])[0]
    good=int(np.array_equal(s,syndromes(code,hard[None,:])[0]))
    total=lim=H=logM=R=rand=tied=rand_log=tied_log=0.;pi={}
    for i,z in enumerate(label):
        words=arr[ix==i];probs=prior[ix==i];ws=w[ix==i]
        mass=probs.sum();pi[key(z)]=mass;probs=probs/mass
        total+=mass*prod(marg(words,probs),words)
        leaders=words[ws==ws.min()]
        if ws.min()==w.min():
            lim+=len(leaders)*prod(marg(leaders,np.full(len(leaders),1/len(leaders))),words)
        logM+=mass*np.log2(len(leaders))
        H-=mass*(probs@np.log2(probs))
        a,b=np.partition(ws,1)[:2];R+=mass*odds**int(b-a)
        q=prod(m,words);t=prod(tie,words)
        rand+=q;tied+=t;rand_log+=mass*q;tied_log+=mass*t
    return dict(D=neglog(total),D0=neglog(lim/(w==w.min()).sum()),sw=int(s.sum()),min_weight=int(w.min()),
                H=H,logM=logM,R=R,pi=pi,bit_map_valid=good,
                bit_map_success=good*pi.get(key(logical_labels(code,hard[None,:])[0]),0.),
                bit_random_valid=rand,bit_random_success=rand_log,bit_tie_valid=tied,bit_tie_success=tied_log)


def run(code,name):
    index=np.arange(4**code.n)[:,None]
    alphabet=((index >> (2*np.arange(code.n)))&3).astype(np.uint8)
    obs,ix=np.unique(syndromes(code,alphabet),axis=0,return_inverse=True)
    dest=OUT/f'pauli-{name}.jsonl.gz';tmp=dest.with_suffix('.tmp')
    with gzip.open(tmp,'wt') as stream:
        for p in RATES:
            methods={}
            for family,quaternary in [('sector',False),('BP4',True)]:
                for policy in (GRID[0],GRID[2]):
                    graph=prepared_decoder(code,'depolarizing',p,policy,quaternary)
                    pred,steps=predictions(graph,code,'depolarizing',p,obs,50,1,quaternary)
                    valid=np.all(syndromes(code,pred)==obs,axis=1)
                    label=logical_labels(code,pred)
                    methods[family+'-'+policy.label]=[[key(z) if ok else None,None,int(t)]
                                                     for z,ok,t in zip(label,valid,steps,strict=True)]
            for i,s in enumerate(obs):
                arr=alphabet[ix.ravel()==i]
                w=np.count_nonzero(arr,axis=1)
                f=features(code,arr,p)
                row=dict(code=name,kind='exact-pauli',p=p,id=i,s=key(s),weight=float(np.sum((p/3)**w*(1-p)**(code.n-w))),
                         f=f,runs={k:[v[i]] for k,v in methods.items()})
                stream.write(json.dumps(row,separators=(',',':'),allow_nan=False)+'\n')
    tmp.replace(dest)


if __name__=='__main__':
    h=np.repeat(np.eye(3,dtype=np.uint8),2,axis=1)
    run(CSSCode('bell3',h,h),'bell3')
    run(make_code('color'),'color')
