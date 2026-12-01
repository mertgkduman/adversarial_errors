"""Enumerate all Pauli representatives of weight <=3 for study draw syndromes.

These are bounded, physical-weight leaders, not a full posterior calculation.
For a depolarizing channel their channel probabilities are exact, but their
sum is unnormalized syndrome mass. Multiplication by a native generator swaps
I and that generator's Pauli on each support site; the other two nonidentity
symbols are exchanged and remain nonidentity. It preserves weight only when
the I-to-generator and generator-to-I changes balance.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
import gzip
import hashlib
import platform
from itertools import combinations, product
import json
from pathlib import Path

import numpy as np
from depol_stress import OUT, draw, get_code, paths, digest_s
from run_degeneracy_channel import logical_labels, syndromes


def bits(vector):
    return int.from_bytes(np.packbits(vector, bitorder='little').tobytes(), 'little')


def word(n, entries):
    result = np.zeros(n, np.uint8)
    for index in entries:
        site, state = divmod(index, 3)
        result[site] = state + 1
    return result


class LeaderIndex:
    """Pair lookup plus one-symbol query; each weight-three word occurs once."""
    def __init__(self, code):
        self.code = code
        self.single = [word(code.n, (i,)) for i in range(3 * code.n)]
        self.synd = [bits(syndromes(code, e[None])[0]) for e in self.single]
        self.labels = [bits(logical_labels(code, e[None])[0]) for e in self.single]
        self.pairs = defaultdict(list)
        for i in range(3 * code.n):
            for j in range(i + 1, 3 * code.n):
                if i // 3 != j // 3:
                    self.pairs[self.synd[i] ^ self.synd[j]].append((i, j))
        self.generators = []
        for state, checks in ((1, code.hx), (2, code.hz)):
            for row in checks:
                self.generators.append(bytes(np.asarray(row * state, np.uint8)))
        self.generators = set(self.generators)
        self.cache = {}

    def exists_weight_four(self, syndrome):
        target = bits(syndrome)
        for key, pairs in self.pairs.items():
            for i, j in pairs:
                for k, l in self.pairs.get(target ^ key, ()):
                    if i // 3 < k // 3 and len({i // 3, j // 3, k // 3, l // 3}) == 4:
                        return True
        return False

    def query(self, syndrome):
        target = bits(syndrome)
        if target in self.cache:
            return self.cache[target]
        entries = []
        if target == 0:
            entries.append(())
        entries.extend((i,) for i, value in enumerate(self.synd) if value == target)
        entries.extend(self.pairs.get(target, ()))
        for i, value in enumerate(self.synd):
            # The single has the lowest indexed site, eliminating permutations.
            for j, k in self.pairs.get(target ^ value, ()):
                if i // 3 < j // 3:
                    entries.append((i, j, k))
        classes = defaultdict(list)
        for entry in entries:
            label = 0
            for i in entry:
                label ^= self.labels[i]
            classes[label].append(entry)
        minima = {}
        for label, items in classes.items():
            w = min(map(len, items))
            leaders = [x for x in items if len(x) == w]
            encoded = {bytes(word(self.code.n, x)) for x in leaders}
            linked = set()
            edges = set()
            for v in encoded:
                for g in self.generators:
                    other = bytes(a ^ b for a, b in zip(v, g))
                    if other in encoded and other != v:
                        linked.add(v)
                        edges.add(tuple(sorted((v, other))))
            minima[label] = (w, len(leaders), len(linked), len(edges))
        self.cache[target] = (entries, minima)
        return self.cache[target]


def exhaustive_check(index):
    """Check every syndrome and every bounded word for the small color code."""
    n = index.code.n
    if n > 9:
        raise ValueError('exhaustive check restricted to n <= 9')
    expected = defaultdict(set)
    for weight in range(4):
        for sites in combinations(range(n), weight):
            for states in product((1, 2, 3), repeat=weight):
                e = np.zeros(n, np.uint8)
                e[list(sites)] = states
                expected[bits(syndromes(index.code, e[None])[0])].add(bytes(e))
    for target, expected_words in expected.items():
        m = len(index.code.hx) + len(index.code.hz)
        s = np.array([(target >> i) & 1 for i in range(m)], np.uint8)
        actual, _ = index.query(s)
        assert {bytes(word(n, e)) for e in actual} == expected_words
    return len(expected)


def exact_screen(code, name, percent, destination):
    """Enumerate the full depolarizing distribution and screen each syndrome."""
    if code.n > 9:
        raise ValueError('exact screen restricted to n <= 9')
    from depol_stress_bp import Baselines
    size = 4 ** code.n
    values = np.arange(size, dtype=np.uint64)[:, None]
    errors = ((values >> (2 * np.arange(code.n, dtype=np.uint64))) & 3).astype(np.uint8)
    synd = syndromes(code, errors)
    unique, inverse = np.unique(synd, axis=0, return_inverse=True)
    p = percent / 100
    weights = np.count_nonzero(errors, axis=1)
    probability = (p / 3) ** weights * (1-p) ** (code.n-weights)
    masses = np.bincount(inverse, weights=probability, minlength=len(unique))
    assert np.isclose(masses.sum(), 1., rtol=0, atol=1e-12)
    baseline = Baselines(code, p, 50)
    flags = [all(value[0] is None for value in baseline.run(s).values()) for s in unique]
    rows = [dict(code=name, percent=percent, syndromes=len(unique),
                 stress_syndromes=sum(flags), exact_stress_mass=float(masses[flags].sum()),
                 total_mass=float(masses.sum()), baseline_count=len(baseline.names),
                 baseline_version='depol-stress-bp-v1')]
    with (destination / f'{name}-p{percent:02d}-exact-screen.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    print('exact screen', rows[0], flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('code')
    ap.add_argument('percent', type=int)
    ap.add_argument('--streams', nargs='+', default=['test', 'plant'])
    ap.add_argument('--verify-exhaustive', action='store_true')
    ap.add_argument('--expanded', action='store_true', help='analyze fresh accepted expanded cohort')
    ap.add_argument('--exact-screen', action='store_true', help='enumerate all errors for n <= 9')
    args = ap.parse_args()
    code = get_code(args.code)
    index = LeaderIndex(code)
    if args.verify_exhaustive:
        print('exhaustive syndromes checked:', exhaustive_check(index), flush=True)
    destination = OUT / 'leaders'
    destination.mkdir(exist_ok=True)
    if args.exact_screen:
        exact_screen(code, args.code, args.percent, destination)
    rows = []
    summary = defaultdict(lambda: defaultdict(int))
    for stream in (['fresh'] if args.expanded else args.streams):
        path = OUT / 'expanded' / f'{args.code}-p{args.percent:02d}.jsonl.gz' if args.expanded else paths(args.code, args.percent, stream)[0]
        if not path.exists():
            print('missing:', path, flush=True)
            continue
        with gzip.open(path, 'rt') as f:
            for record in map(json.loads, f):
                e = draw(code, args.percent, stream, record['i'])
                s = syndromes(code, e[None])[0]
                if digest_s(s) != record['sid']:
                    raise ValueError('draw syndrome does not match recorded identity')
                label = bits(logical_labels(code, e[None])[0])
                entries, classes = index.query(s)
                minimum = min((len(x) for x in entries), default=None)
                w, ties, linked, edges = classes.get(label, (None, 0, 0, 0))
                certified_four = bool(args.expanded and minimum is None and index.exists_weight_four(s))
                global_minima = [value for value in classes.values() if value[0] == minimum] if minimum is not None else []
                global_count = sum(value[1] for value in global_minima)
                global_linked = any(value[2] > 0 for value in global_minima)
                global_category = ('minimum_above_cap' if minimum is None else
                                   'unique_physical' if global_count == 1 else
                                   'same_class_pair' if any(value[1] > 1 for value in global_minima) else
                                   'distinct_classes')
                global_class_ties = ties if w == minimum and minimum is not None else 0
                category = ('uncertified' if minimum is None else
                            'cross-only' if global_class_ties == 0 else
                            'unique' if global_class_ties == 1 else 'tie')
                p = args.percent / 100
                mass = sum((p / 3)**len(x) * (1-p)**(code.n-len(x)) for x in entries)
                global_count = sum(len(x) == minimum for x in entries) if minimum is not None else 0
                global_mass = global_count * (p / 3)**minimum * (1-p)**(code.n-minimum) if minimum is not None else 0.0
                same_mass = global_class_ties * (p / 3)**minimum * (1-p)**(code.n-minimum) if global_class_ties else 0.0
                rows.append(dict(code=args.code, percent=args.percent, stream=stream, i=record['i'], sid=record['sid'],
                                 hard=record.get('hard', True), global_min=minimum, leader_classes=sum(v[0] == minimum for v in classes.values()),
                                 class_min=w, class_ties=ties, global_class_ties=global_class_ties, category=category,
                                 global_category=global_category, global_leaders=global_count, certified_minimum_four=certified_four,
                                 global_generator_linked=global_linked, global_multiple_classes=len(global_minima) > 1,
                                 class_linked=linked, class_generator_edges=edges,
                                 enumerated_words=len(entries), enumerated_syndrome_mass=mass,
                                 global_mass_fraction_within_bound=global_mass/mass if mass else None,
                                 same_class_global_mass_fraction_within_bound=same_mass/mass if mass else None))
                counts = summary[stream]
                counts['draws'] += 1
                counts[category] += 1
                counts['global_' + global_category] += 1
                counts['global_generator_linked'] += global_linked
                counts['global_multiple_classes'] += len(global_minima) > 1
                counts['certified_minimum_four'] += certified_four
                counts['global_found'] += minimum is not None
                counts['class_found'] += w is not None
                counts['class_tied'] += ties > 1
                counts['class_generator_linked'] += linked > 0
    fields = ['code','percent','stream','i','sid','hard','global_min','leader_classes','class_min','class_ties',
              'global_class_ties','category','global_category','global_leaders','global_generator_linked',
              'global_multiple_classes','certified_minimum_four','class_linked','class_generator_edges','enumerated_words','enumerated_syndrome_mass',
              'global_mass_fraction_within_bound','same_class_global_mass_fraction_within_bound']
    with (destination / f"{args.code}-p{args.percent:02d}-{'expanded-' if args.expanded else ''}draws.csv").open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields); writer.writeheader(); writer.writerows(rows)
    with (destination / f"{args.code}-p{args.percent:02d}-{'expanded-' if args.expanded else ''}summary.csv").open('w', newline='') as f:
        fields = ['stream','draws','global_found','class_found','class_tied','class_generator_linked','unique','cross-only','tie','uncertified','global_minimum_above_cap','global_unique_physical',
                  'global_same_class_pair','global_distinct_classes','global_generator_linked','global_multiple_classes','certified_minimum_four']
        writer = csv.DictWriter(f, fieldnames=fields); writer.writeheader()
        for stream, vals in summary.items(): writer.writerow({'stream': stream, **{key: vals[key] for key in fields if key != 'stream'}})
    print('analyzed', len(rows), 'draws', flush=True)


if __name__ == '__main__':
    main()
