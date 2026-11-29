"""Certify binary flooding obstructions by equitable Tanner colors and GF(2) feasibility."""
import gzip
import json
from itertools import combinations

import numpy as np
from size_channel import get_code
from study_degeneracy_cutoff import OUT, make_code, num, packing


def neighbors(matrix):
    size=int(matrix.sum(axis=1).max());out=np.full((len(matrix),size),-1,dtype=int)
    for j,row in enumerate(matrix):
        indices=np.flatnonzero(row)
        out[j,:len(indices)]=indices
    return out


def refine(old,other,indices):
    colors=np.r_[other,-1][indices]
    sig=np.column_stack((old,np.sort(colors,axis=1)))
    return np.unique(sig,axis=0,return_inverse=True)[1].ravel()


def feasible(cols,syndrome):
    pivots={}
    for x in cols:
        while x and x.bit_length() in pivots:
            x^=pivots[x.bit_length()]
        if x:
            pivots[x.bit_length()]=x
    while syndrome:
        j=syndrome.bit_length()
        if j not in pivots:
            return False
        syndrome^=pivots[j]
    return True


class Equitable:
    def __init__(self,h):
        self.columns=[num(c) for c in h.T]
        self.left=neighbors(h);self.right=neighbors(h.T)
        self.n=h.shape[1]

    def first_feasible(self,s,pin=None):
        # Give the individualized bit its own color. Allow either value in the quotient.
        syndrome=num(s);lc=s.copy();vc=np.zeros(self.n,dtype=int)
        if pin is not None:
            for j,i in enumerate(np.atleast_1d(pin)):
                vc[i]=j+1
        for depth in range(self.n+len(s)+1):
            cols=[0]*(int(vc.max())+1)
            for i,col in zip(vc,self.columns):
                cols[i]^=col
            if feasible(cols,syndrome):
                return depth
            new_l=refine(lc,vc,self.left)
            new_v=refine(vc,new_l,self.right)
            if len(np.unique(vc))==len(np.unique(new_v)) and len(np.unique(lc))==len(np.unique(new_l)):
                return -1
            lc,vc=new_l,new_v
        raise ArithmeticError('refinement never stabilized')


def graph(name,kind):
    if name=='cube-redundant':
        c=make_code('cube')
        return np.vstack((c.hz,c.hz[0]))
    c=get_code(name) if name.startswith(('toric4','toric5','toric7','bb','hgp')) else make_code(name)
    if kind!='flagged':
        return c.hz
    active=np.concatenate([np.flatnonzero(c.hx[j]) for j in packing(c)])
    h=c.hz[:,active]
    return h[h.any(axis=1)]


def main():
    cache={};engines={};entries=[]
    for file in sorted(OUT.glob('*.jsonl.gz')):
        with gzip.open(file,'rt') as stream:
            for row in map(json.loads,stream):
                name=row['code'];kind=row['kind']
                if kind=='exact-pauli':
                    continue
                reduced=kind=='flagged'
                k=(name,reduced)
                if k not in engines:
                    engines[k]=Equitable(graph(name,kind))
                label=row['s']
                if (k,label) in cache:
                    continue
                engine=engines[k]
                size=len(engine.left)
                raw=np.unpackbits(np.frombuffer(bytes.fromhex(label),np.uint8),bitorder='little')
                s=np.r_[raw[:size-1],raw[0]] if name=='cube-redundant' else raw[:size]
                depth=engine.first_feasible(s)
                minimum=0 if depth>=0 else None
                lower=0 if depth>=0 else 1
                if depth==-1 and name=='bell':
                    minimum=lower=int(s.sum())
                elif depth==-1 and reduced:
                    # Every allowed half syndrome on every block is verified in cutoff_diagnostics.
                    minimum=lower=row['m']
                elif depth==-1 and not reduced:
                    # Exhaust singles. On small original graphs also exhaust pairs if needed.
                    if any(engine.first_feasible(s,i)>=0 for i in range(engine.n)):
                        minimum=1
                    else:
                        lower=2
                        if engine.n<=32:
                            if any(engine.first_feasible(s,ij)>=0 for ij in combinations(range(engine.n),2)):
                                minimum=2
                            else:
                                lower=3
                cache[k,label]=depth
                entries.append(dict(code=name,reduced=reduced,s=label,first=depth,pins_lower=lower,pins_exact=minimum))
    path=OUT/'equitable.csv'
    import pandas as pd
    pd.DataFrame(entries).to_csv(path,index=False)


if __name__=='__main__':
    main()
