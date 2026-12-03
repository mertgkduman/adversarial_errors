"""Enumerate all weight-at-most-three competitors for BB elementary (3,3) sets."""

from collections import defaultdict
import json
from itertools import product
from pathlib import Path

import numpy as np

from adversarial_errors.codes import named_code
from adversarial_errors.graph import prepare_binary_graph

ROOT = Path("results/tanner-sets")


def mask(bits):
    return int.from_bytes(np.packbits(bits, bitorder="little").tobytes(), "little")


def translations(checks, ell, m):
    """Construct simultaneous permutations on rows and both variable blocks."""
    grid = np.arange(ell * m).reshape(ell, m)
    for offset in product(range(ell), range(m)):
        rows = np.roll(grid, shift=offset, axis=(0, 1)).ravel()
        columns = np.r_[rows, rows + ell * m]
        assert np.array_equal(checks[np.ix_(rows, columns)], checks)
        yield offset, rows, columns


def audit_sector(checks, logical_checks, catalogue, ell, m):
    graph = prepare_binary_graph(checks)
    if graph.graph_hash != catalogue["graph_hash"]:
        raise ValueError("ordered sector graph identity changed")
    motifs = {
        tuple(row["support"]) for row in catalogue["absorbing_supports"]
        if row["elementary"] and len(row["support"]) == len(row["odd_checks"]) == 3
    }

    # With column weight three and no shared pair of checks, a triangle of
    # variables sharing three distinct checks is exactly an elementary (3,3).
    overlap = (checks.T @ checks).astype(int)
    assert np.all(overlap.diagonal() == 3)
    np.fill_diagonal(overlap, 0)
    assert overlap.max() <= 1
    triangles = int(np.trace(overlap @ overlap @ overlap)) // 6
    same_check = sum(int(n) * (int(n) - 1) * (int(n) - 2) // 6 for n in checks.sum(axis=1))
    assert len(motifs) == triangles - same_check

    syndromes = [mask(col) for col in checks.T]
    logical = [mask(col) for col in logical_checks.T]
    target_words = defaultdict(list)
    for a, b, c in sorted(motifs):
        target_words[syndromes[a] ^ syndromes[b] ^ syndromes[c]].append((a, b, c))
    candidates = {syndrome: [] for syndrome in target_words}
    candidates[0] = []
    vertices = range(graph.variable_count)
    for a in vertices:
        if syndromes[a] in candidates:
            candidates[syndromes[a]].append(((a,), logical[a]))
        for b in range(a + 1, graph.variable_count):
            partial_syndrome = syndromes[a] ^ syndromes[b]
            partial_logical = logical[a] ^ logical[b]
            if partial_syndrome in candidates:
                candidates[partial_syndrome].append(((a, b), partial_logical))
            for c in range(b + 1, graph.variable_count):
                target = partial_syndrome ^ syndromes[c]
                if target in candidates:
                    candidates[target].append(((a, b, c), partial_logical ^ logical[c]))
    assert not candidates[0]
    shifts = list(translations(checks, ell, m))
    rows = []
    for syndrome, inputs in sorted(target_words.items()):
        found = candidates[syndrome]
        assert all(error in {candidate for candidate, _ in found} for error in inputs)
        odd_checks = [i for i in range(graph.check_count) if (syndrome >> i) & 1]
        fixed = [(offset, columns) for offset, checks_perm, columns in shifts
                 if sorted(checks_perm[odd_checks].tolist()) == odd_checks]
        orbit = {tuple(sorted(columns[list(inputs[0])].tolist())) for _, columns in fixed}
        rows.append({
            "odd_checks": odd_checks,
            "absorbing_inputs": inputs,
            "competitors": [
                {"support": word, "logical_label": hex(label)} for word, label in found
            ],
            "distinct_logical_classes": len({label for _, label in found}),
            "syndrome_fixing_translations": [offset for offset, _ in fixed],
            "motif_orbit_size": len(orbit),
        })
    return {"graph_hash": graph.graph_hash, "motifs": len(motifs), "nonzero_short_kernel_words": 0,
            "syndromes": rows}


def main():
    result = {}
    for name in ("bb72", "bb144"):
        code = named_code(name)
        record = json.loads((ROOT / f"{name}.json").read_text())
        if record["code"]["matrix_hash"] != code.matrix_hash:
            raise ValueError("ordered code identity changed")
        result[name] = {
            "matrix_hash": code.matrix_hash,
            **{
                sector: audit_sector(checks, logical, record["sectors"][sector]["catalogue"],
                                     code.metadata["ell"], code.metadata["m"])
                for sector, checks, logical in (
                    ("x", code.hz, code.logical_z), ("z", code.hx, code.logical_x)
                )
            },
        }
    (ROOT / "three-three.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
