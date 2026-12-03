"""Feasibility probe for exact small Tanner sets and traced syndrome failures."""

from collections import Counter
from itertools import combinations
from pathlib import Path

import numpy as np

from adversarial_errors.bp import BinaryBPConfig, run_binary_bp
from adversarial_errors.bp4 import BP4Config, run_bp4
from adversarial_errors.codes import standard_suite


def connected_layers(checks, limit):
    overlap = np.flatnonzero
    neighbors = [set(overlap(row)) - {i} for i, row in enumerate(checks.T @ checks)]
    layer = {(i,) for i in range(checks.shape[1])}
    for size in range(1, limit + 1):
        yield layer
        if size == limit:
            break
        layer = {tuple(sorted((*support, v))) for support in layer
                 for v in set.union(*(neighbors[u] for u in support)) - set(support)}


def profile(checks, support):
    incidence = checks[:, support]
    degrees = incidence.sum(axis=1).astype(int)
    odd = degrees % 2 == 1
    return int(odd.sum()), bool(np.all(incidence.sum(axis=0) > 2 * incidence[odd].sum(axis=0)))


def main():
    archive = Path('results/depol-stress/rows')
    assert (archive / 'bb72-p06-test.jsonl.gz').is_file()
    for code in standard_suite():
        checks = code.hz
        layers = list(connected_layers(checks, 4))
        if code.n < 20:
            def connected(support):
                pending = set(support[1:])
                found = {support[0]}
                while pending:
                    reached = {v for v in pending if np.any(checks[:, v] & checks[:, sorted(found)].any(axis=1))}
                    if not reached:
                        return False
                    found |= reached
                    pending -= reached
                return True
            for size, layer in enumerate(layers, 1):
                assert layer == {s for s in combinations(range(code.n), size) if connected(s)}
        profiles = [Counter(profile(checks, s) for s in layer) for layer in layers]
        halves = set()
        for row in code.hx:
            support = tuple(int(v) for v in np.flatnonzero(row))
            if not support or len(support) % 2:
                continue
            for half in combinations(support, len(support)//2):
                rest = tuple(v for v in support if v not in half)
                assert np.array_equal(checks[:, half].sum(axis=1) % 2, checks[:, rest].sum(axis=1) % 2)
                halves.add(half)
        positive = sorted(s for layer in layers for s in layer if profile(checks, s)[1] and profile(checks, s)[0])
        candidates = [sorted(halves)[0], *positive[:2]]
        traces = []
        for support in candidates:
            error = np.zeros(code.n, dtype=np.uint8)
            error[list(support)] = 1
            sx = (checks @ error) & 1
            s4 = np.r_[np.zeros(len(code.hx), dtype=np.uint8), sx]
            assert profile(checks, support)[0] == sx.sum()
            binary = run_binary_bp(checks, sx, error_rate=.04, config=BinaryBPConfig(iterations=8))
            pauli = run_bp4(code.pauli_checks, s4, error_rate=.06, config=BP4Config(iterations=8))
            traces.append((support, profile(checks, support), binary.final_snapshot.syndrome_match,
                           pauli.final_snapshot.syndrome_match))
        print(code.name, 'layers', [len(l) for l in layers], 'absorbing',
              [{b: n for (b, a), n in sorted(p.items()) if a} for p in profiles],
              'halves', len(halves), 'pilot', traces)


if __name__ == '__main__':
    main()
