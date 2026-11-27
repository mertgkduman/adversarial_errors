"""Finite algebra and half-pattern checks for the infinite-family theory note."""
import itertools
import json
import math
from collections import Counter
from fractions import Fraction
from pathlib import Path

import numpy as np

from adversarial_errors.algebra import gf2_nullspace, gf2_rref
from adversarial_errors.models import CSSCode
from size_channel_shells import enumerate_shell


def product_code(length):
    eye = np.eye(length, dtype=np.uint8)
    seed = eye ^ np.roll(eye, 1, axis=1) ^ np.roll(eye, 2, axis=1)
    hx = np.hstack([np.kron(seed, eye), np.kron(eye, seed.T)])
    hz = np.hstack([np.kron(eye, seed), np.kron(seed.T, eye)])
    return seed, CSSCode(f"cyclic-three-{length}", hx, hz)


def product_checks(length, census=False):
    seed, code = product_code(length)
    basis = gf2_nullspace(seed)
    assert basis.shape[0] == 2
    distances = [int(np.count_nonzero(v)) for v in (basis[0], basis[1], basis[0]^basis[1])]
    assert distances == [2*length//3]*3
    assert code.k == 8
    n = code.n
    assert n == 2*length**2
    xrows = [tuple(np.flatnonzero(row)) for row in code.hx]
    zrows = [tuple(np.flatnonzero(row)) for row in code.hz]
    assert max(len(set(a)&set(b)) for a,b in itertools.combinations(xrows+zrows,2)) <= 2
    ar = [len({subset for row in xrows for subset in itertools.combinations(row, r)})
          for r in (1, 2, 3)]
    assert ar == [n,13*n//2,10*n]
    marks = Counter()
    for row,is_x in [(a,True) for a in xrows]+[(a,False) for a in zrows]:
        # On the right block the phase gate sends X to Y. Relative odds of
        # left (X,Y,Z) are (2,1,1) and right (X,Y,Z) are (3,1,2).
        left, right = (2, 1) if is_x else (1, 2)
        values = [left if i < n//2 else right for i in row]
        available = set(range(6))
        for triple in itertools.combinations(range(6),3):
            first = int(np.prod([values[i] for i in triple]))
            other = int(np.prod([values[i] for i in available.difference(triple)]))
            marks[Fraction(min(first,other),max(first,other))] += first
    assert marks == {Fraction(1,2):54*n,Fraction(1,8):9*n}
    result = dict(L=length,n=n,k=code.k,seed_nonzero_weights=distances,
                  distinct_X_subsets=ar,marked_weights_per_qubit={str(k):v//n for k,v in marks.items()})
    if census:
        # Existing collector packs indices in nine bits.
        assert n <= 512
        full = enumerate_shell(code)
        assert full["weight_six_stabilizers"] == n//2 and full["triples_gap_zero"] == 10*n
        result["exhaustive_sector_census"] = full
    return result


def eleven_qubits():
    # Shorten the graph-state stabilizer of C12(1,3,6) at vertex 11.
    # The retained X masks have bit 11 zero and even parity on its neighbors.
    def neighbors(i):
        return {(i+offset)%12 for offset in (1,-1,3,-3,6)}
    generators=[]
    for i in range(1,11):
        sites={i,0} if i in neighbors(11) else {i}
        x=sum(1<<j for j in sites)
        z=0
        for j in sites:
            z ^= sum(1<<k for k in neighbors(j))
        assert not (x|z)&(1<<11)
        generators.append(x|(z<<11))
    def weight(v):
        return ((v | (v >> 11)) & 2047).bit_count()
    def letter(v,i):
        return ((v >> i)&1) + 2*((v >> (11+i))&1)
    def span(generators):
        out=[0]
        for g in generators:
            out += [v ^ g for v in out]
        return set(out)
    group=span(generators)
    syndrome=np.array([[(g >> ((i+11)%22)) & 1 for i in range(22)]
                       for g in generators],dtype=np.uint8)
    normal=span([sum(int(x)<<i for i,x in enumerate(row)) for row in gf2_nullspace(syndrome)])
    weights=Counter(map(weight,group))
    assert weights == {0: 1, 6: 198, 8: 495, 10: 330}
    assert len(group)==1024 and len(normal)==4096 and group<=normal
    assert min(weights.keys()-{0})==6 and min(map(weight,normal-group))==5

    # Partition all 4455 typed triples by full inner stabilizer coset.
    # Canonicalization by minimum packed integer treats duplicated halves once.
    orbits={}
    for sites in itertools.combinations(range(11),3):
        for letters in itertools.product((1,2,3),repeat=3):
            v=sum(((a&1)<<i) | ((a>>1)<<(11+i)) for i,a in zip(sites,letters))
            key=min(v^g for g in group)
            orbits.setdefault(key,[]).append(v)
    multiple=[vs for vs in orbits.values() if len(vs)>1]
    census=Counter(map(len,multiple))
    tied=sum(map(len,multiple))
    assert census == {2: 1224, 3: 252} and len(orbits) - len(multiple) == 1251
    assert sum(len(vs)*(len(vs)-1) for vs in multiple)==20*weights[6]
    # Relative odds cycle by physical site. Entries are X,Y,Z.
    rates=[(2,1,1),(1,2,1),(1,1,3),(2,1,2),(1,1,1)]
    rates=[rates[i%5] for i in range(11)]
    lookup=[{0:1,1:x,3:y,2:z} for x,y,z in rates]
    marked=Counter()
    for vs in multiple:
        local=sorted(math.prod(lookup[i][letter(v,i)] for i in range(11)) for v in vs)
        marked[Fraction(local[-2],local[-1])]+=sum(local)
    cutoffs={str(tau):str(Fraction(sum(count for mark,count in marked.items() if mark>=tau),11))
             for tau in (Fraction(1),Fraction(1,2),Fraction(1,4))}
    # Enumerate all inner syndrome/logical cosets exactly to find a local
    # syndrome forcing a tie in all four classes under each tested prior.
    matrix=np.array([[(g>>i)&1 for i in range(22)] for g in generators],np.uint8)
    free=set(range(22))-set(gf2_rref(matrix)[1])
    reps=sorted(span([1<<i for i in free]))
    gs=np.array(sorted(group),np.int32)
    wt=np.array([i.bit_count() for i in range(2048)])
    syndromes={}
    independent_marks = Counter()
    for rep in reps:
        orbit=gs^rep
        w=wt[(orbit|(orbit>>11))&2047]
        leaders=orbit[w==w.min()]
        amp=np.ones(len(leaders),np.int64)
        for i,table in enumerate(lookup):
            labels=((leaders>>i)&1)+2*((leaders>>(11+i))&1)
            amp*=np.take([table[j] for j in range(4)],labels)
        if w.min() == 3 and len(leaders) > 1:
            order = sorted(int(value) for value in amp)
            independent_marks[Fraction(order[-2], order[-1])] += sum(order)
        key = 0
        for i, g in enumerate(generators):
            anticommuting = ((rep & 2047) & (g >> 11)) ^ ((rep >> 11) & (g & 2047))
            key |= (anticommuting.bit_count() % 2) << i
        tilt=1+((((leaders&1)+2*((leaders>>11)&1))==1).astype(int))
        syndromes.setdefault(key,[]).append((int(w.min()),len(leaders),int((amp==amp.max()).sum()),
                                             int((tilt==tilt.max()).sum())))
    assert len(syndromes)==1024 and all(len(classes)==4 for classes in syndromes.values())
    assert marked == independent_marks
    forcing={}
    for i,channel in [(1,'depolarizing'),(2,'heterogeneous_small_t'),(3,'single_site_X_tilt')]:
        allowed=sorted(key for key,classes in syndromes.items() if all(row[i]>=2 for row in classes))
        forcing[channel]=dict(syndrome_count=len(allowed),
                              example=allowed[0] if allowed else None,
                              example_classes=syndromes[allowed[0]] if allowed else [])
    assert forcing["depolarizing"]["syndrome_count"] == 108
    assert forcing["single_site_X_tilt"]["syndrome_count"] == 30
    assert cutoffs == {"1": "1231/11", "1/2": "5295/11", "1/4": "7264/11"}
    return dict(all_class_forcing=forcing,stabilizer_weight_histogram=dict(sorted(weights.items())),normalizer=len(normal),
                logical_distance=5,orbit_size_histogram=dict(sorted(census.items())),typed_triples=tied,
                depolarizing_coefficient=str(Fraction(tied,11*27)),odds_XYZ=rates,
                mass_by_ratio_per_qubit={str(ratio):str(Fraction(total,11))
                                         for ratio,total in sorted(marked.items(),reverse=True)},
                nonuniform_intensity_per_qubit=cutoffs)


if __name__=="__main__":
    result=dict(cyclic_hgp=[product_checks(15,True),product_checks(18)],
                intrinsic_non_css_inner=eleven_qubits())
    Path("results/degeneracy-size/infinite-pauli-checks.json").write_text(json.dumps(result,indent=2)+"\n")
