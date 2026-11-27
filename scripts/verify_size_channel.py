"""Differential checks for the measurement kernels and for the released population tables."""
import argparse
import csv
import ctypes as ct
import gzip
import json
import math
from pathlib import Path
import numpy as np

from size_channel import I32, U8, check_matrix, get_code, leading, load_toric
from query_size_channel import query


def ids(errors, code):
    obs = (errors @ check_matrix(code).T) % 2
    return obs @ (1 << np.arange(obs.shape[1]))


def validate_kernel(out, toric, search, packed):
    raw = out/'raw'
    fn = load_toric(toric)
    lib = ct.CDLL(str(search.resolve()))
    bounded = lib.certify_packed if packed else lib.certify
    bounded.restype = None
    bounded.argtypes = [ct.c_int,ct.c_int,ct.c_int,ct.c_int,U8,U8,U8,ct.c_int,I32]
    rng = np.random.default_rng(48635)
    tested = dict(toric_transfer=0, hgp_partial_or_exact=0, archived_bb72=0,
                  directly_enumerated_errors=0)
    for name in ('toric2','toric3','toric4','hgp3'):
        code = get_code(name)
        h = np.ascontiguousarray(np.vstack([code.hz,code.logical_z]))
        counts = np.load(raw/f'{name}-spectra.npz')['counts']
        minimum, gap = leading(counts)
        if code.n <= 18:
            # Enumerate physical vectors independently of the quotient recursion.
            direct = np.zeros_like(counts)
            for start in range(0,1 << code.n,4096):
                end = min(start+4096,1 << code.n)
                errors = ((np.arange(start,end)[:,None] >> np.arange(code.n))&1).astype(np.uint8)
                np.add.at(direct,(ids(errors,code),errors.sum(1).astype(int)),1)
            np.testing.assert_array_equal(direct,counts)
            tested['directly_enumerated_errors'] += 1 << code.n
        for p in [.005,.06,.14]:
            w = np.arange(code.n+1)
            mass = counts @ (p**w * (1-p)**(code.n-w))
            errors = rng.integers(2,size=(80,code.n),dtype=np.uint8)
            for error, label in zip(errors, ids(errors,code), strict=True):
                if name.startswith('toric'):
                    info, sums = np.empty(2,np.int32),np.empty(4)
                    fn(int(name[5:]),error,p, info,sums)
                    np.testing.assert_array_equal(info,[minimum[label],gap[label]])
                    expected = mass.reshape(-1,4)[label//4]
                    np.testing.assert_allclose(sums[0]*(1-p)**code.n,mass[label],rtol=2e-12,atol=0)
                    np.testing.assert_allclose(np.sort(sums)*(1-p)**code.n,np.sort(expected),rtol=2e-12,atol=0)
                    tested['toric_transfer']+=1
                else:
                    for budget in [1,10,1000,100000]:
                        info = np.empty(4,np.int32)
                        bounded(code.n,len(code.hx),len(code.hz),code.k,code.hx,h,error,budget,info)
                        assert info[0]<=gap[label]<=info[1]
                        assert info[2]<0 or info[2]==minimum[label]
                        if budget==100000:
                            assert info[0]==info[1]
                        tested['hgp_partial_or_exact']+=1
    tested['large_surface_replays'] = 0
    for d in range(5,10):
        code=get_code(f'toric{d}')
        for p in [.02,.06,.09]:
            with np.load(raw/f'toric{d}-{p:.3f}.npz') as draws:
                for i in [0,3,19]:
                    error=np.unpackbits(draws['errors'][i])[:code.n]
                    for rep in [error,error ^ code.hx[i],error ^ code.logical_x[0]]:
                        info, masses=np.empty(2,np.int32),np.empty(4)
                        fn(d,rep,p,info,masses)
                        norm=masses/masses.sum()
                        if np.array_equal(rep,error ^ code.logical_x[0]):
                            np.testing.assert_allclose(np.sort(norm),np.sort(draws['class_given_syndrome'][i]),rtol=1e-11)
                        else:
                            np.testing.assert_allclose(norm,draws['class_given_syndrome'][i],rtol=1e-11)
                            assert info[0]==draws['work'][i,0] and info[1]==draws['gap_bounds'][i,0]
                        tested['large_surface_replays']+=1
    code = get_code('bb72')
    h = np.ascontiguousarray(np.vstack([code.hz,code.logical_z]))
    archive = Path('results/beam-continuation/degeneracy/bb72-exact.jsonl.gz')
    with gzip.open(archive,'rt') as records:
        for line in records:
            row=json.loads(line)
            for key in ['injected','first','selected']:
                rep=row[key]
                error=np.unpackbits(np.frombuffer(bytes.fromhex(rep['correction']),np.uint8),bitorder='little')
                truth=row['class_data'][rep['logical']]
                for budget in (50,24000):
                    info=np.empty(4,np.int32)
                    bounded(code.n,len(code.hx),len(code.hz),code.k,code.hx,h,error,budget,info)
                    assert info[0]<=truth['weight_gap']<=info[1]
                    assert info[2]<0 or info[2]==truth['minimum_weight']
                    tested['archived_bb72']+=1
    shells=json.loads((out/'shells.json').read_text())
    for code in shells.values():
        assert code['triples']==math.comb(code['n'],3)
    shell=shells['hgp3']
    hist=np.load(raw/'hgp3-spectra.npz')['counts']
    _,g=leading(hist)
    assert hist[g==0,3].sum()==shell['triples_gap_zero']
    assert hist[g==2,2].sum()==shell['pairs_gap_two']
    with (out/'coverage.csv').open() as stream:
        data=list(csv.DictReader(stream))
    for r in data:
        lo,hi,cl,ch=map(float,(r['mass_lower'],r['mass_upper'],r['confidence_lower'],r['confidence_upper']))
        assert 0<=cl<=lo+1e-14 and lo<=hi+1e-14 and hi<=ch+1e-14 and ch<=1
    assert float(query(out/'coverage.csv','toric7',.06,cutoff=.7)['mass_lower'])==425/768
    assert query(out/'coverage.csv','toric6',.06,coverage=.5)['confidence_upper']==1.
    mlist=[json.loads(path.read_text()) for path in raw.glob('*.json')]
    tested.update(code_instances=len(mlist),iid_draws=sum(m['shots']*len(m['rates']) for m in mlist if m['mode']!='exact'),
                  coverage_rows=len(data),exhaustive_codes=[m['code'] for m in mlist if m['mode']=='exact'])
    return tested


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=Path('results/degeneracy-size'))
    parser.add_argument('--toric-library',type=Path,required=True)
    parser.add_argument('--search-library',type=Path,required=True)
    args=parser.parse_args()
    base = validate_kernel(args.output,args.toric_library,args.search_library,False)
    packed = validate_kernel(args.output,args.toric_library,args.search_library,True)
    assert base==packed
    base['independent_search_modes_verified'] = ['violation count','fractional cover']
    (args.output/'verification.json').write_text(json.dumps(base,indent=2)+'\n')
