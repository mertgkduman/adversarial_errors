"""Audit the geometric certificate, the restricted component depths and numerical symmetry."""
import gzip
from itertools import combinations
import json

import numpy as np
import pandas as pd
from analyze_degeneracy_cutoff import KEYS, observations, summarize
from cutoff_equitable import Equitable, graph, refine
from study_degeneracy_cutoff import OUT, Runs, bb_code


def block_check():
    result=[]
    for name in ('bell','toric5','toric7','bb72','bb144'):
        with gzip.open(OUT/f'flagged-{name}.jsonl.gz','rt') as stream:
            row=json.loads(next(stream))
        h=graph(name,'flagged');w=row['w']
        for j in range(len(row['rows'])):
            block=h[:,j*w:(j+1)*w];block=block[block.any(axis=1)]
            engine=Equitable(block)
            for half in combinations(range(w),w//2):
                e=np.zeros(w,np.uint8);e[list(half)]=1
                s=(block@e)&1
                depth=engine.first_feasible(s)
                one=any(engine.first_feasible(s,i)>=0 for i in range(w))
                result.append(dict(code=name,block=j,half=' '.join(map(str,half)),depth=depth,one_feasible=one))
    pd.DataFrame(result).to_csv(OUT/'component-certificates.csv',index=False)


def numerical_witness():
    code=bb_code(72);label='3000114502'
    s=np.unpackbits(np.frombuffer(bytes.fromhex(label),np.uint8),bitorder='little')[:len(code.hz)]
    eq=Equitable(code.hz);assert eq.first_feasible(s)==-1
    c=s.copy();v=np.zeros(code.n,dtype=int)
    for i in range(code.n):
        a=refine(c,v,eq.left);b=refine(v,a,eq.right)
        if np.unique(c).size==np.unique(a).size and np.unique(v).size==np.unique(b).size:
            break
        c,v=a,b
    engine=Runs(code.hz,code.logical_z,.06).beam;engine.reset(s,record=True)
    segment=engine._bp_segment(fixed=(),iterations=50,stage_id='witness')
    assert segment.converged and segment.iterations==19
    history=segment.history
    examples=[]
    for i in np.unique(v):
        coords=np.flatnonzero(v==i);llr=history[-1,coords]
        if np.any(llr<0) and np.any(llr>=0):
            examples.append(dict(bits=coords.tolist(),llrs=llr.tolist()))
    assert examples
    (OUT/'floating-point-witness.json').write_text(json.dumps(dict(code='bb72',s=label,p=.06,
        sweep=19,hard_rule='LLR < 0',split_cells=examples),indent=2)+'\n')


def table():
    eq=pd.read_csv(OUT/'equitable.csv',dtype={'s':str})
    df=pd.DataFrame(observations());df=df[df.population!='exact-pauli'].copy()
    df['reduced']=df.population=='flagged'
    df=df.merge(eq,on=['code','reduced','s'],validate='many_to_one',how='left')
    assert df['first'].notna().all()
    rows=[]
    for keys,g in df.groupby(KEYS):
        total=g.weight.sum()
        for j,b in g.groupby('first'):
            rows.append(dict(zip(KEYS,keys),first=j,**summarize(b,total)))
    pd.DataFrame(rows).to_csv(OUT/'geometry.csv',index=False,float_format='%.12g')
    # At common mass in each cell, compare the certified and open parts of the proposed channel.
    out=[]
    for keys,g in df.groupby(KEYS):
        score='D0' if keys[0]=='bb-iid' else 'D'
        for status,sub in g.groupby(g['first']==-1):
            for j,b in sub[sub[score].notna()].groupby(lambda ix: int(np.searchsorted([.5,1,2,4,8,16],sub.at[ix,score],side='right'))):
                out.append(dict(zip(KEYS,keys),obstructed=status,bin_index=j,**summarize(b,g.weight.sum())))
    pd.DataFrame(out).to_csv(OUT/'joint-channel.csv',index=False,float_format='%.12g')


if __name__=='__main__':
    block_check();numerical_witness();table()
