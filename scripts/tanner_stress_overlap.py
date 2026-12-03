"""Replay depolarizing stress draws and count bounded sector structures.

Run from the project root with ``PYTHONPATH=src python scripts/tanner_stress_overlap.py``.
The input archives contain outcomes from a separately configured BP portfolio.
"""

from __future__ import annotations

from collections import Counter
from functools import lru_cache
from itertools import chain, combinations
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np

from adversarial_errors.algebra import pauli_syndrome
from adversarial_errors.codes import bb_code, color_code, surface_code
from adversarial_errors.tanner_sets import TannerSector
from depol_stress import CONFIG, OUT, decode_indices, digest_s, draw, stream_hash, syndromes


DESTINATION = Path("results/tanner-sets")
FEATURES = ("whole_positive_absorbing", "whole_zero_absorbing",
            "component_positive_absorbing", "component_zero_absorbing",
            "whole_generator_half", "component_generator_half",
            "contained_positive_absorbing", "contained_zero_absorbing",
            "contained_generator_half")
POLICIES = ("bp4-spa", "sector-spa")


def construct(name):
    if name == "toric":
        return surface_code(3)
    if name == "color":
        return color_code(3)
    return bb_code(int(name[2:]))


def generator_halves(generators):
    halves = set()
    for row in generators:
        support = tuple(int(v) for v in np.flatnonzero(row))
        if support and len(support) % 2 == 0:
            halves.update(combinations(support, len(support) // 2))
    return halves


def anchored_masks(supports):
    """Index each nonempty support by its lowest-numbered variable."""
    index = {}
    for support in supports:
        mask = sum(1 << int(v) for v in support)
        index.setdefault(support[0], []).append(mask)
    return index


def contains_indexed(support, index):
    mask = sum(1 << variable for variable in support)
    return any(candidate & mask == candidate
               for variable in support for candidate in index.get(variable, ()))


class Structure:
    def __init__(self, code):
        self.sectors = (TannerSector(code.hz), TannerSector(code.hx))
        self.halves = (generator_halves(code.hx), generator_halves(code.hz))
        self.contained = []
        for graph, halves in zip(self.sectors, self.halves, strict=True):
            positive, zero = [], []
            for support in graph.connected_supports(4):
                profile = graph.profile(support)
                if profile.absorbing:
                    (positive if profile.odd_checks else zero).append(support)
            self.contained.append((anchored_masks(positive), anchored_masks(zero), anchored_masks(halves)))

    @lru_cache(maxsize=100000)
    def sector_features(self, sector, support):
        if not support:
            return (False,) * len(FEATURES)
        graph = self.sectors[sector]
        components = graph.components(support)
        whole = graph.profile(support) if len(support) <= 4 and len(components) == 1 else None
        profiles = [graph.profile(part) for part in components if len(part) <= 4]
        result = (
            bool(whole and whole.absorbing and whole.odd_checks),
            bool(whole and whole.absorbing and not whole.odd_checks),
            any(profile.absorbing and profile.odd_checks for profile in profiles),
            any(profile.absorbing and not profile.odd_checks for profile in profiles),
            support in self.halves[sector],
            any(part in self.halves[sector] for part in components),
            *(contains_indexed(support, index) for index in self.contained[sector]),
        )
        assert not result[2] or result[6]
        assert not result[3] or result[7]
        assert not result[5] or result[8]
        return result

    def features(self, error):
        # Each sector projects Y into both component errors.
        projections = [tuple(int(v) for v in np.flatnonzero(error & bit)) for bit in (1, 2)]
        parts = [self.sector_features(sector, support) for sector, support in enumerate(projections)]
        return {feature: any(flags[i] for flags in parts) for i, feature in enumerate(FEATURES)}


def read_archive(name, percent, stream):
    stem = f"{name}-p{percent:02d}"
    if stream == "fresh":
        base = OUT / "expanded" / stem
        metadata = json.loads(base.with_suffix(".json").read_text())
        row_path, index_path = base.with_suffix(".jsonl.gz"), base.with_suffix(".idx")
        count = metadata["count"]
        index_digest = metadata["sha256_catalog"]
    else:
        stem += f"-{stream}"
        metadata = json.loads((OUT / "metadata" / f"{stem}.json").read_text())
        row_path, index_path = OUT / "rows" / f"{stem}.jsonl.gz", OUT / "catalog" / f"{stem}.idx"
        count = metadata["draws"]
        index_digest = metadata["hash_catalog"]
    blob = index_path.read_bytes()
    if hashlib.sha256(blob).hexdigest() != index_digest:
        raise ValueError(f"catalogue digest mismatch for {stem}")
    indices = set(decode_indices(blob))
    with gzip.open(row_path, "rt") as source:
        rows = {row["i"]: row for row in map(json.loads, source)}
    if stream == "fresh":
        assert set(rows) == indices and len(indices) == metadata["hard"]
    else:
        assert set(rows) == set(range(count))
        assert {i for i, row in rows.items() if row["hard"]} == indices
        assert len(indices) == metadata["accepted"]
    return metadata, rows, indices, count


def run_cell(name, percent, stream, code, structure):
    metadata, rows, hard_indices, count = read_archive(name, percent, stream)
    if metadata["matrix"] != code.matrix_hash:
        raise ValueError(f"ordered matrix hash mismatch for {name}")
    if metadata["seed"] != CONFIG["seed"]:
        raise ValueError("archive seed differs from draw generator")
    digest = hashlib.sha256()
    total = Counter()
    strata = {}
    seen_syndromes = {}
    for index in range(count):
        error = draw(code, percent, stream, index)
        observed = syndromes(code, error[None, :])[0]
        stream_hash(digest, index, error, observed)
        row = rows.get(index)
        hard = index in hard_indices
        if row is not None:
            if digest_s(observed) != row["sid"]:
                raise ValueError(f"syndrome digest mismatch for {name}, {percent}, {stream}, {index}")
            if not np.array_equal(pauli_syndrome(code.pauli_checks, error), observed):
                raise ValueError("syndrome conventions disagree")
            if stream != "fresh":
                assert tuple(row["bp"]) == tuple(metadata["symmetric_settings"])
                assert all(len(value) == 2 and value[0] in (0, 1, 2) and value[1] >= 0
                           for value in row["bp"].values())
                assert hard == all(value[0] == 0 for value in row["bp"].values())
                facts = tuple((key, value[0] != 0, value[1]) for key, value in row["bp"].items())
                old = seen_syndromes.setdefault(row["sid"], facts)
                assert old == facts
                if "rescue" in row:
                    assert row["rescue"]["SPA"][0] == row["bp"]["paper-sector-spa"]
                    assert row["rescue"]["MS50"][0] == row["bp"]["paper-sector-ms"]
        flags = structure.features(error)
        weight = int(np.count_nonzero(error))
        syndrome_weight = int(observed.sum())
        key = f"w{weight}-s{syndrome_weight}"
        stratum = strata.setdefault(key, Counter())
        for target in (total, stratum):
            target["draws"] += 1
            target["hard"] += hard
            for feature, present in flags.items():
                target[feature] += present
                target[f"{feature}_hard"] += present and hard
            if stream != "fresh":
                for policy in POLICIES:
                    outcome = row["bp"][policy][0]
                    target[f"{policy}_outcome_{outcome}"] += 1
                    for feature, present in flags.items():
                        target[f"{feature}_{policy}_outcome_{outcome}"] += present
    if digest.hexdigest() != metadata["hash_draw_stream"]:
        raise ValueError(f"physical draw stream digest mismatch for {name}, {percent}, {stream}")
    if stream != "fresh":
        assert len(seen_syndromes) == metadata["unique_syndromes"]
    assert sum(row["draws"] for row in strata.values()) == count
    assert sum(row["hard"] for row in strata.values()) == len(hard_indices)
    return {
        "code": name, "p_percent": percent, "stream": stream,
        "matrix_hash": code.matrix_hash, "draws": count, "hard": len(hard_indices),
        "hash_draw_stream": digest.hexdigest(),
        "hash_catalog": hashlib.sha256((OUT / ("expanded" if stream == "fresh" else "catalog") /
            (f"{name}-p{percent:02d}" + ("" if stream == "fresh" else f"-{stream}") + ".idx")).read_bytes()).hexdigest(),
        "archive_rows_verified": len(rows), "counts": dict(total),
        "by_physical_weight_and_syndrome_weight": {key: dict(value) for key, value in sorted(strata.items())},
    }


def main():
    DESTINATION.mkdir(parents=True, exist_ok=True)
    cells = []
    for name in ("toric", "color", "bb72", "bb144"):
        code = construct(name)
        structure = Structure(code)
        settings = chain(((p, "test") for p in (2, 6, 10)), [(6, "plant")],
                         ((p, "fresh") for p in (6, 10)) if name.startswith("bb") else ())
        for percent, stream in settings:
            cell = run_cell(name, percent, stream, code, structure)
            cells.append(cell)
            print(name, percent, stream, "draws", cell["draws"], "hard", cell["hard"], flush=True)
    report = {
        "version": "tanner-stress-overlap-v1",
        "interpretation": "Each feature is the union across X and Z error projections; Y contributes to both.",
        "component_definition": "Connected components of the entire sector error support in the variable-overlap graph; only components of size 1 through 4 are tested for absorbing properties.",
        "whole_definition": "The entire nonempty sector support, requiring connectedness and size at most four for absorbing properties. Half matches allow any support size.",
        "contained_definition": "A connected absorbing support of one to four variables or any balanced generator half lies wholly inside the sector projection. Extra errors may connect or surround the contained support. An occurrence is a structural overlap, with no attribution of decoder failure.",
        "hard_definition": "Every archived baseline failed to output a syndrome-valid candidate. This is distinct from logical error.",
        "outcome_codes": {"0": "syndrome invalid", "1": "syndrome valid, wrong logical", "2": "syndrome valid, correct logical"},
        "verification": "Every physical stream digest and hard-index digest is checked. Every archived row is matched to its syndrome digest, hard label and policy consistency. Fresh archive rows include hard draws only.",
        "cells": cells,
    }
    path = DESTINATION / "stress-overlap.json"
    path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
