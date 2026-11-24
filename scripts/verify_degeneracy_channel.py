"""Independently reconcile syndrome, coset, gap and path evidence on disk."""

from __future__ import annotations

import argparse
import csv
import gzip
from hashlib import sha256
import json
import math
from pathlib import Path
import subprocess

import numpy as np

from run_degeneracy_channel import ROOT, load_code, survey_identity


METHODS = ("bp", "bp_tuned", "qbp", "qbp_tuned")


def read_gzip(path, csv_format):
    with gzip.open(path, "rt", newline="") as handle:
        return list(csv.DictReader(handle)) if csv_format else [json.loads(line) for line in handle]


def paulis(rows, field):
    raw = np.frombuffer("".join(row[field] for row in rows).encode("ascii"), dtype=np.uint8)
    return (raw-ord("0")).reshape(len(rows), -1)


def parities(pauli, x_checks, z_checks):
    return np.concatenate(((pauli >> 1) @ x_checks.T, (pauli & 1) @ z_checks.T), axis=1) & 1


def assert_same(left, right, label):
    if not np.array_equal(left, right):
        raise ValueError(f"{label} does not reconcile")


def audit_cases(code, rows, manifest):
    original = paulis(rows, "error")
    active = 1 if manifest["channel"] == "x_bsc" else 3
    assert_same(np.all(original <= active, axis=1), np.ones(len(rows), dtype=bool), "physical alphabet")
    s = parities(original, code.hx, code.hz)
    labels = parities(original, code.logical_x, code.logical_z)
    packed = np.packbits(s, axis=1, bitorder="little")
    assert_same([row.tobytes().hex() for row in packed], [row["syndrome"] for row in rows], "syndrome")
    packed_labels = np.packbits(labels, axis=1, bitorder="little")
    assert_same([row.tobytes().hex() for row in packed_labels], [row["logical_label"] for row in rows], "logical label")
    best, second = (paulis(rows, field) for field in ("best_error", "second_error"))
    for label, candidates in (("best", best), ("second", second)):
        assert_same(parities(candidates, code.hx, code.hz), s, f"{label} syndrome")
        assert_same(parities(candidates, code.logical_x, code.logical_z), labels, f"{label} logical label")
        assert_same(np.count_nonzero(candidates, axis=1), [int(r[f"{label}_weight"]) for r in rows], f"{label} weight")
        if np.any(candidates > active):
            raise ValueError("posterior witness lies outside the physical alphabet")
    if np.any(np.all(best == second, axis=1)):
        raise ValueError("runner-up repeats best representative")
    p = manifest["p"]
    step = math.log((1-p)/(p if active == 1 else p/3))
    for row in rows:
        gap = int(row["second_weight"])-int(row["best_weight"])
        if gap < 0 or not math.isclose(gap*step, float(row["gap"]), abs_tol=1e-12):
            raise ValueError("representative odds do not reconcile")
        if row["gap_exact"] == "True" and not int(row["weight_gap_lower"]) == int(row["weight_gap_upper"]) == gap:
            raise ValueError("certified gap disagrees with its interval")
    for method in METHODS:
        candidate = paulis(rows, f"{method}_correction")
        valid = np.all(parities(candidate, code.hx, code.hz) == s, axis=1)
        certain = np.all(parities(candidate, code.logical_x, code.logical_z) == labels, axis=1)
        exact = np.all(candidate == original, axis=1)
        expected = np.select((~valid, ~certain, exact),
                             ("syndrome_failure", "logical_failure", "exact_representative"),
                             default="stabilizer_equivalent")
        assert_same(expected, [row[method] for row in rows], f"{method} classification")
    return sum(row["cohort"] == "iid" for row in rows)


def audit_paths(events):
    groups = {}
    for event in events:
        mass = event["retained_original_mass"]
        if not math.isfinite(mass) or not -1e-12 <= mass <= 1 + 1e-12:
            raise ValueError("invalid retained mass")
        if event["method"] == "priortilt" and not math.isclose(mass, 1., abs_tol=1e-12):
            raise ValueError("tilted model did not retain the original support")
        for prefix in ("original", "conditioned", "original_planted", "conditioned_planted"):
            probability = event[f"{prefix}_top_probability"]
            second = event[f"{prefix}_runner_up_probability"]
            gap = event[f"{prefix}_gap"]
            if probability is not None and not 0 <= probability <= 1 + 1e-12:
                raise ValueError("invalid path probability")
            if gap is not None and second > 0 and probability > 0 and not math.isclose(
                math.log(probability)-math.log(second), gap, abs_tol=1e-9
            ):
                raise ValueError("path ratio does not agree with the supplied probabilities")
        key = (event["sample"], event["method"], event["sector"])
        groups.setdefault(key, []).append(event)
    beam_pairs = asced_partitions = 0
    for (_, method, _), group in groups.items():
        if method == "asced" and len(group) == 4:
            if not math.isclose(sum(event["retained_original_mass"] for event in group), 1., abs_tol=1e-12):
                raise ValueError("aSCED virtual paths do not partition the support")
            asced_partitions += 1
        elif method == "beam":
            masses = {event["controller_event"]["path_id"]: event["retained_original_mass"] for event in group}
            masses["initial-bp"] = 1.
            by_parent = {}
            for event in group:
                e = event["controller_event"]
                by_parent.setdefault(e["parent_id"], []).append(event)
            for parent, children in by_parent.items():
                if parent not in masses or len(children) != 2:
                    continue
                a, b = (dict(child["controller_event"]["fixed"]) for child in children)
                if a.keys() != b.keys() or sum(a[i] != b[i] for i in a) != 1:
                    continue
                if not math.isclose(sum(child["retained_original_mass"] for child in children),
                                    masses[parent], abs_tol=1e-12):
                    raise ValueError("beam children do not partition their parent's support")
                beam_pairs += 1
    return beam_pairs, asced_partitions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs", nargs="+", type=Path)
    parser.add_argument("--survey", type=Path, default=ROOT.parent/"survey_bp")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--study-revision", help="Verify archived producer source at a specific local git revision")
    args = parser.parse_args()
    current_survey = survey_identity(args.survey)
    counts = dict(strata=0, iid=0, challenge=0, path_events=0, beam_partitions=0, asced_partitions=0)
    seeds, outputs, identities = set(), {}, set()
    for run in args.runs:
        configuration = json.loads((run/"run.json").read_text())
        identities.add(configuration["survey_source_revision"])
        for key in current_survey.keys() & configuration.keys():
            if current_survey[key] != configuration[key]:
                raise ValueError(f"verification used a different kernel identity for {key}")
        for relative, digest in configuration["study_source_sha256"].items():
            content = (ROOT/relative).read_bytes() if args.study_revision is None else subprocess.check_output(
                ["git", "-C", ROOT, "show", f"{args.study_revision}:{relative}"])
            if sha256(content).hexdigest() != digest:
                raise ValueError(f"recorded source changed for {relative}")
        for name in configuration["codes"]:
            code, _ = load_code(name, args.survey)
            for channel in configuration["channels"]:
                for level in configuration["levels"]:
                    stratum = run/name/channel/f"{level:.12g}"
                    manifest = json.loads((stratum/"manifest.json").read_text())
                    for key in ("training_seed_sha256", "evaluation_seed_sha256", "challenge_seed_sha256"):
                        seed = manifest[key]
                        if seed in seeds:
                            raise ValueError("cohort seed was reused")
                        seeds.add(seed)
                    rows = read_gzip(stratum/"syndromes.csv.gz", True)
                    n = audit_cases(code, rows, manifest)
                    counts["strata"] += 1
                    counts["iid"] += n
                    counts["challenge"] += len(rows)-n
                    if configuration["paths"]:
                        events = read_gzip(stratum/"path_posteriors.jsonl.gz", False)
                        beam, asced = audit_paths(events)
                        counts["path_events"] += len(events)
                        counts["beam_partitions"] += beam
                        counts["asced_partitions"] += asced
                    for path in sorted(stratum.iterdir()):
                        outputs[str(path.relative_to(args.output.parent))] = sha256(path.read_bytes()).hexdigest()
    if len(identities) != 1:
        raise ValueError("campaign used multiple kernel revisions")
    args.output.write_text(json.dumps({**counts, "independent_cohort_seeds": len(seeds),
                                      "survey_revision": next(iter(identities)),
                                      "verified_study_source_revision": args.study_revision,
                                      "verified_survey_package_source_sha256": current_survey["survey_package_source_sha256"],
                                      "sha256": outputs},
                                     indent=2) + "\n")
    print(counts)


if __name__ == "__main__":
    main()
