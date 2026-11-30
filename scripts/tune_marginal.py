"""Threshold and tie-order controls on exact syndrome-only site marginals."""
from collections import defaultdict
import gzip
import json
import sys
from pathlib import Path
import numpy as np
from cutoff_surface import PackedFiber, BITS, POPCOUNT
from run_controller_mechanisms import exact_fibers
from run_degeneracy_channel import logical_labels, syndromes
from study_degeneracy_cutoff import Shell, num
from tune_cutoff import OUT, geometry, key, observations, unpack


def run(rows):
    r=rows[0];c,h,lz=geometry(r);kind=r['kind'];n=h.shape[1]
    dep=kind=='exact-pauli'
    if kind=='surface-iid':
        space=PackedFiber(c)
    elif kind=='exact':
        fibers={key(s[len(c.hx):]):words for s,words in exact_fibers(c)}
    elif kind.startswith('bb-'):
        shell=Shell(h)
    elif dep:
        words=((np.arange(4**n)[:,None]>>(2*np.arange(n)))&3).astype(np.uint8)
        uniq,ix=np.unique(syndromes(c,words),axis=0,return_inverse=True)
        fibers={key(s):words[ix.ravel()==i] for i,s in enumerate(uniq)}
    cache={}
    for r in rows:
        if kind=='bb-iid' and r['error_w']>4:continue
        p=r['p'];k=p,r['s'];s=observations(r,c,h)
        if k not in cache:
            if kind=='flagged':
                w=r['w'];q=(p/(1-p))**w
                m=np.repeat([.5 if np.any(s[h[:,i:i+w].any(axis=1)]) else q/(1+q) for i in range(0,n,w)],w)
            elif kind=='surface-iid':
                b=(space.base^num(unpack(r['error'],n))).astype('<u4').ravel().view('u1').reshape(-1,4)
                weight=POPCOUNT[b].sum(axis=1);pr=(p/(1-p))**(weight-weight.min())
                pr/=pr.sum()
                m=np.concatenate([np.bincount(col,weights=pr,minlength=256)@BITS for col in b.T])
            else:
                b=shell.words(s) if kind.startswith('bb-') else fibers[r['s']]
                w=np.count_nonzero(b,axis=1);pr=(p/((3 if dep else 1)*(1-p)))**(w-w.min())
                pr/=pr.sum()
                m=pr@b if not dep else np.einsum('r,rva->va',pr,np.eye(4)[b])
            if not dep:m=np.column_stack((1-m,m))
            opts={}
            for name,scale,alternate in [('default',1.,False),('less-active',1.5,False),('more-active',.67,False),
                                         ('alternating-tie',1.,True),('more-active-alt',.67,True)]:
                v=m.copy();v[:,0]*=scale
                mask=np.isclose(v,v.max(axis=1)[:,None],atol=1e-12 if dep else 2e-12,rtol=0)
                x=mask.argmax(axis=1).astype(np.uint8)
                if alternate:
                    for i in np.flatnonzero(mask.sum(axis=1)>1):
                        tied=np.flatnonzero(mask[i]);x[i]=tied[i%len(tied)]
                good=np.array_equal(s,syndromes(c,x[None,:])[0] if dep else (h@x)&1)
                label=logical_labels(c,x[None,:])[0] if dep else (lz@x)&1
                opts[name]=[[key(label) if good else None,0]]
            z=opts['default'][0][0]
            assert (z is not None)==bool(r['f']['bit_map_valid'])
            assert abs(r['f']['pi'].get(z,0.)-r['f']['bit_map_success'])<1e-8
            cache[k]=opts
        yield [r['code'],p,r['id'],{'marginal':cache[k]}]

if __name__=='__main__':
    for file in map(Path,sys.argv[1:]):
        groups=defaultdict(list)
        with gzip.open(file,'rt') as src:
            for r in map(json.loads,src):groups[r['code']].append(r)
        dest=OUT/('marginal-'+file.name);tmp=dest.with_suffix('.tmp')
        with gzip.open(tmp,'wt') as out:
            for rows in groups.values():
                for row in run(rows):out.write(json.dumps(row,separators=(',',':'))+'\n')
        tmp.replace(dest)
