"""Check reconstruction, probabilities, held-out designs, certificates and raw denominators."""
from collections import Counter, defaultdict
import gzip
from itertools import combinations
import json

import numpy as np
import pandas as pd
from cutoff_surface import verify as check_packed
from adversarial_errors.codes import surface_code
from study_degeneracy_cutoff import OUT, SEED, Shell, affine_mass, fiber_features, key


def check_shell():
    rng=np.random.default_rng(SEED)
    c=surface_code(3)
    by=defaultdict(set)
    for w in range(5):
        for v in combinations(range(c.n),w):
            e=np.zeros(c.n,np.uint8);e[list(v)]=1
            by[key((c.hz@e)&1)].add(key(e))
    shell=Shell(c.hz)
    for label,expected in by.items():
        s=np.unpackbits(np.frombuffer(bytes.fromhex(label),np.uint8),bitorder='little')[:len(c.hz)]
        words=shell.words(s)
        assert len(expected)==len(words) and {key(e) for e in words}==expected
    for _ in range(16):
        n=7
        h=rng.integers(2,size=(3,n),dtype=np.uint8)
        m=rng.random(n);m[:2]=[0,1]
        anchor=rng.integers(2,size=n,dtype=np.uint8);anchor[:2]=[0,1]
        allwords=((np.arange(1<<n)[:,None]>>np.arange(n))&1).astype(np.uint8)
        keep=np.all((allwords@h.T)%2==(h@anchor)%2,axis=1)
        exact=np.where(allwords[keep],m,1-m).prod(axis=1).sum()
        assert abs(exact-affine_mass(m,anchor,h))<1e-11
    # Unequally weighted complements have consistent hard modes even as their score approaches a tie.
    h=np.array([[1,1,0],[0,1,1]],np.uint8);lz=np.empty((0,3),np.uint8)
    words=np.array([[1,0,0],[0,1,1]],np.uint8)
    f=fiber_features(words,lz,h,.49,True)
    assert f['bit_map_valid']==1 and abs(2**(-f['D'])-(.51**3+.49**3))<1e-12


def verify():
    check_shell();check_packed()
    eq=pd.read_csv(OUT/'equitable.csv',dtype={'s':str})
    assert not eq.duplicated(['code','reduced','s']).any() and len(eq)==8968
    assert eq.pins_exact.notna().all() and (eq.pins_exact==eq.pins_lower).all()
    lookup=eq.set_index(['code','reduced','s'])['first'].to_dict()
    weight=Counter();counts=Counter();observations=outcomes=0;escapes=[]
    for path in sorted(OUT.glob('*.jsonl.gz')):
        with gzip.open(path,'rt') as stream:
            for r in map(json.loads,stream):
                observations+=1;k=r['kind'],r['code'],r['p']
                weight[k]+=r['weight'];counts[k]+=1
                f=r['f'];outcomes+=sum(map(len,r['runs'].values()))
                if f:
                    assert abs(sum(f['pi'].values())-1)<1e-10 and f['D']>=0 and f['D0']>=0
                    for suf in ['map','tie','random']:
                        success=f['bit_'+suf+'_success'];valid=f['bit_'+suf+'_valid']
                        if success is not None:
                            assert -1e-10<=success<=valid+1e-10<=1+2e-10
                else:
                    assert k[0]=='bb-iid' and r['error_w']>4
                if k[0]=='exact-pauli':
                    continue
                dep=lookup[k[1],k[0]=='flagged',r['s']]
                if r['runs']['SPA'][0][0] is not None:
                    assert 0<=dep<=r['runs']['SPA'][0][2]
                if dep==-1:
                    assert r['runs']['MS10'][0][0] is None
                    if r['runs']['MS50'][0][0] is not None:
                        escapes.append((k,r['s']))
                if k[0]=='flagged':
                    m=r['m']
                    assert (dep==-1)==(m>0)
                    assert np.isclose(f['D0'],m*(r['w']-1))
                    assert r['runs']['Beam'][0][1]==min(m,5)
                if k[:2]==('bb-targeted','bb144'):
                    assert f['D0']==5 and abs(f['D']-5)<1e-10 and len(f['pi'])==1
    assert observations==14264 and outcomes==165392
    assert all(abs(w-1)<1e-10 for w in weight.values())
    assert escapes==[(('bb-iid','bb72',.06),'3000114502')]
    block=pd.read_csv(OUT/'component-certificates.csv')
    assert len(block)==330 and block.one_feasible.all() and (block.depth==-1).all()
    population=pd.read_csv(OUT/'populations.csv')
    bins=pd.read_csv(OUT/'bins.csv')
    keys=['population','code','p','method']
    mass=bins.groupby(keys).mass.sum()
    known=population.set_index(keys).score_known.reindex(mass.index)
    assert np.allclose(known,mass)
    print(f'{observations} observations, {outcomes} decoder outcomes, {len(weight)} normalized designs, '
          f'{len(eq)} graph/syndrome records, {len(block)} component placements. All checks passed.')


if __name__=='__main__':
    verify()
