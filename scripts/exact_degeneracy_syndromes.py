"""Compute observable syndrome scores from complete small-code distributions."""

from __future__ import annotations

import argparse
from collections import defaultdict
import csv
import gzip
import json
import math
from pathlib import Path

import numpy as np

from run_degeneracy_channel import (
    GRID, ROOT, confusion, evaluate, is_failure, key_from_bits, load_code,
    logical_labels, predictions, prepared_decoder, syndromes,
)


def complete_alphabet(code, channel, max_states):
    alphabet = 2 if channel == "x_bsc" else 4
    size = alphabet**code.n
    if size > max_states:
        return None
    numbers = np.arange(size, dtype=np.uint64)
    bits = int(math.log2(alphabet))
    return np.asarray((numbers[:, None] >> (np.arange(code.n, dtype=np.uint64)*bits)) & (alphabet-1), dtype=np.uint8)


def syndrome_spectra(code, errors):
    by_syndrome = defaultdict(lambda: defaultdict(list))
    for error, syndrome, label in zip(errors, syndromes(code, errors), logical_labels(code, errors), strict=True):
        by_syndrome[key_from_bits(syndrome)][key_from_bits(label)].append(int(np.count_nonzero(error)))
    return by_syndrome


def channel_table(spectra, p, channel):
    step = math.log((1-p)/(p if channel == "x_bsc" else p/3))
    for syndrome, classes in sorted(spectra.items()):
        facts = []
        for label, weights in classes.items():
            weights.sort()
            facts.append((label, weights[1]-weights[0], math.fsum(math.exp(-step*w) for w in weights)))
        total = math.fsum(m for _, _, m in facts)
        for threshold in sorted({-1, *(gap for _, gap, _ in facts)}):
            yield dict(syndrome=syndrome, weight_gap_cutoff=threshold,
                       log_odds_cutoff=step*threshold if threshold >= 0 else None,
                       posterior_degeneracy_mass=math.fsum(m for _, g, m in facts if g <= threshold)/total,
                       top_class_mass=max(m for _, _, m in facts)/total,
                       logical_classes=len(classes), representatives=sum(map(len, classes.values())))


def write_csv(path, rows):
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def exact_decoder_overlap(code, channel, p, errors, spectra, manifest):
    observed = syndromes(code, errors)
    keys = [key_from_bits(row) for row in observed]
    labels = [key_from_bits(row) for row in logical_labels(code, errors)]
    gaps_by_class = {(s, label): sorted(weights)[1]-min(weights)
                     for s, classes in spectra.items() for label, weights in classes.items()}
    gaps = np.array([gaps_by_class[key] for key in zip(keys, labels, strict=True)])
    weights = np.count_nonzero(errors, axis=1)
    physical = (1-p)**(code.n-weights) * (p if channel == "x_bsc" else p/3)**weights
    if not math.isclose(float(physical.sum()), 1., abs_tol=1e-12):
        raise ValueError("complete error alphabet does not normalize")
    grid = {policy.label: policy for policy in GRID}
    for decoder in ("bp", "bp_tuned", "qbp", "qbp_tuned"):
        pauli = decoder.startswith("qbp")
        family = "qbp" if pauli else "bp"
        profile = manifest["tuning"][family]["selected"] if decoder.endswith("_tuned") else GRID[0].label
        graph = prepared_decoder(code, channel, p, grid[profile], pauli)
        candidate, work = predictions(graph, code, channel, p, observed,
                                      manifest["iterations_per_sector"], 1, pauli)
        outcome, _ = evaluate(code, errors, observed, candidate, work)
        failures = is_failure(outcome)
        total_fail = float(physical[failures].sum())
        for cutoff in sorted({-1, *np.unique(gaps).tolist()}):
            in_channel = gaps <= cutoff
            covered = float(physical[in_channel].sum())
            overlap = float(physical[in_channel & failures].sum())
            fpr = (covered-overlap)/(1-total_fail) if total_fail < 1 else None
            recall = overlap/total_fail if total_fail else None
            yield dict(channel=channel, p=p, decoder=decoder, policy=profile, weight_gap_cutoff=cutoff,
                       total_error_patterns=len(errors), channel_mass=covered, failure_probability=total_fail,
                       syndrome_failure_probability=float(physical[outcome == "syndrome_failure"].sum()),
                       logical_failure_probability=float(physical[outcome == "logical_failure"].sum()),
                       overlap_probability=overlap, recall=recall,
                       precision=overlap/covered if covered else None, false_positive_rate=fpr,
                       youden_j=recall-fpr if recall is not None and fpr is not None else None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs", nargs="+", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--max-states", type=int, default=300_000)
    parser.add_argument("--survey", type=Path, default=ROOT.parent / "survey_bp")
    args = parser.parse_args()
    table, overlap, exact = [], [], []
    for run in args.runs:
        for code_dir in sorted(run.iterdir()):
            if not (code_dir / "code.json").exists():
                continue
            code, _ = load_code(code_dir.name, args.survey)
            for channel in ("x_bsc", "depolarizing"):
                if not (code_dir / channel).is_dir():
                    continue
                errors = complete_alphabet(code, channel, args.max_states)
                if errors is None:
                    continue
                spectra = syndrome_spectra(code, errors)
                for stratum in sorted((code_dir/channel).glob("*/syndromes.csv.gz")):
                    with gzip.open(stratum, "rt", newline="") as handle:
                        cases = [row for row in csv.DictReader(handle) if row["cohort"] == "iid"]
                    p = float(cases[0]["physical_p"])
                    manifest = json.loads((stratum.parent/"manifest.json").read_text())
                    exact.extend(dict(code=code_dir.name, **row)
                                 for row in exact_decoder_overlap(code, channel, p, errors, spectra, manifest))
                    rows = list(channel_table(spectra, p, channel))
                    table.extend(dict(code=code_dir.name, channel=channel, p=p, **row) for row in rows)
                    realized = sorted({0, *(row["weight_gap_cutoff"] for row in rows)} - {-1})
                    per_syndrome = defaultdict(dict)
                    for row in rows:
                        per_syndrome[row["syndrome"]][row["weight_gap_cutoff"]] = row["posterior_degeneracy_mass"]
                    for threshold in realized:
                        probabilities = np.array([
                            per_syndrome[row["syndrome"]][max(t for t in per_syndrome[row["syndrome"]] if t <= threshold)]
                            for row in cases
                        ])
                        # These thresholds are an exploratory evaluation of a
                        # syndrome-only score, not training-selected operating points.
                        for alpha in (1e-12, .25, .5, .75, 1-1e-12):
                            for decoder in ("bp", "bp_tuned", "qbp", "qbp_tuned"):
                                failures = is_failure([row[decoder] for row in cases])
                                overlap.append(dict(code=code_dir.name, channel=channel, p=p, decoder=decoder,
                                                    weight_gap_cutoff=threshold, syndrome_mass_threshold=alpha,
                                                    n=len(cases), **confusion(probabilities >= alpha, failures)))
    if not table or not overlap:
        parser.error("no complete alphabet met the configured state cap")
    args.output.mkdir(parents=True, exist_ok=True)
    write_csv(args.output / "exact-syndrome-degeneracy-mass.csv", table)
    write_csv(args.output / "exact-syndrome-observable-overlap.csv", overlap)
    write_csv(args.output / "exact-decoder-overlap.csv", exact)


if __name__ == "__main__":
    main()
