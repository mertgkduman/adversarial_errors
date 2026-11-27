"""Enumerate all tied weight-three inputs and all minimum stabilizers of weight six."""
import argparse
import itertools
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

from size_channel import check_matrix, get_code, verify_six


def enumerate_shell(code):
    verify_six(code)
    labels = [int.from_bytes(np.packbits(col).tobytes(), 'little') for col in check_matrix(code).T]
    # The 64-bit projection is linear. Compare full keys in every colliding group.
    rng = np.random.default_rng(261127)
    random_bits = rng.bit_generator.random_raw(max(key.bit_length() for key in labels))
    hashes = np.array([np.bitwise_xor.reduce([random_bits[i] for i in range(key.bit_length())
                                             if (key >> i) & 1], initial=np.uint64(0))
                       for key in labels], dtype=np.uint64)
    n = code.n
    count = math.comb(n, 3)
    signatures = np.empty(count, np.uint64)
    ids = np.empty(count, np.uint32)
    i1, i2 = np.triu_indices(n, 1)
    for a in range(n-2):
        start = count - math.comb(n-a, 3)
        right = count - math.comb(n-a-1, 3)
        base = len(i1) - math.comb(n-a-1, 2)
        b, c = i1[base:], i2[base:]
        signatures[start:right] = hashes[a] ^ hashes[b] ^ hashes[c]
        ids[start:right] = (a << 18) | (b << 9) | c
    order = np.argsort(signatures)
    sorted_hash = signatures[order]
    matching = np.flatnonzero(sorted_hash[1:] == sorted_hash[:-1])
    locations = np.unique(np.r_[matching, matching+1])
    groups = defaultdict(list)
    for index in order[locations]:
        packed = int(ids[index])
        triple = (packed >> 18, (packed >> 9) & 511, packed & 511)
        a,b,c = triple
        groups[labels[a] ^ labels[b] ^ labels[c]].append(triple)
    supports = set()
    tied = 0
    for triples in groups.values():
        if len(triples)<2:
            continue
        tied += len(triples)
        for u,v in itertools.combinations(triples, 2):
            support = tuple(sorted(u+v))
            assert len(set(support)) == 6
            supports.add(support)
    pairs = {pair for support in supports for pair in itertools.combinations(support, 2)}
    assert all(tuple(np.flatnonzero(row)) in supports for row in code.hx)
    return dict(n=n, k=code.k, minimum_x_stabilizer_weight=6, weight_six_stabilizers=len(supports),
                all_pairs=math.comb(n,2), pairs_gap_two=len(pairs), triples=count,
                triples_gap_zero=tied, triple_tie_fraction=tied/count,
                number_incident_triple_pairs=10*len(supports), canonical_hash=code.canonical_hash)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('codes', nargs='+')
    parser.add_argument('--output', type=Path, default=Path('results/degeneracy-size/shells.json'))
    args = parser.parse_args()
    results = {name:enumerate_shell(get_code(name)) for name in args.codes}
    args.output.write_text(json.dumps(results, indent=2)+'\n')
