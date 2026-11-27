"""Measure whether a leading same-class posterior gap predicts Beam continuation gains."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from math import isclose
import gzip
from pathlib import Path

import numpy as np

from compare_native_beam import Adapter, NATIVE
from run_bb72_continuation_posteriors import COLLECTION, leading_gap
from run_degeneracy_channel import ROOT, key_from_bits
from study_beam_convergence import RecordedBeam, config_for, load_study_code, measure
from summarize_beam_convergence import chosen, read_rows, write_csv

NATIVE_MODES = {"native_2": 0, "native_2_after_split": 1, "native_2_depth2_cap16": 2}
CANONICAL_MODES = {
    "canonical_frontier": ("second_frontier", 1),
    "canonical_depth2_frontier": ("frontier-16-deep", 2),
    "canonical_opposite_root": ("root-16-deep", 2),
    "canonical_sibling": ("sibling-4", 1),
}
METRICS = ("second", "lighter", "lift", "rescue_given_failure", "regression_given_success")
DEPTH_NONE = -1


def endpoints(row, canon, mode):
    if mode in NATIVE_MODES:
        first, other = row["native_1"], row[mode]
        depth = first["first_depth"]
        eligible = first["valid"] and not first["zero_shortcut"] and depth >= NATIVE_MODES[mode]
        second = other["unique"] >= 2
        lighter = other["valid"] and other["weight"] < first["weight"]
    else:
        first, other = row["canonical_1"], row[mode]
        depth = canon["depth"] if canon["depth"] is not None else DEPTH_NONE
        old_name, trigger = CANONICAL_MODES[mode]
        eligible = depth >= trigger
        _, proposal = chosen(old_name, canon)
        second = proposal is not None
        lighter = second and proposal[0] < canon["weight"]
    extra = other["updates"] - first["updates"]
    lift = int(other["correct"]) - int(first["correct"])
    if extra < 0 or (not eligible and extra == 0 and lift != 0):
        raise AssertionError("paired policy accounting changed")
    return dict(depth=depth, eligible=bool(eligible), second=int(second and eligible),
                lighter=int(lighter and eligible), lift=lift if eligible else 0,
                baseline_error=int(not first["correct"]), updates=first["updates"],
                extra=extra if eligible else 0)


def iter_join(collection, cohort):
    native = collection / "native-quota"
    canonical = collection / "convergence/shards"
    for a in sorted(native.glob(f"shards-*-{cohort}.jsonl.gz")):
        suffix = a.name.removeprefix("shards-").removesuffix(".jsonl.gz")
        code, p, _ = suffix.rsplit("-", 2)
        b = canonical / f"{suffix}.rows.jsonl.gz"
        for left, right in zip(read_rows(a), read_rows(b), strict=True):
            fields = ("case", "syndrome", "error", "gap", "gap_lower", "gap_upper")
            if any(left[f] != right[f] for f in fields):
                raise AssertionError(f"unaligned replay evidence {a.name} {left['case']}")
            yield code, float(p), left, right


def add(acc, v, label):
    acc.update(n=1, second=v["second"], lighter=v["lighter"], lift=v["lift"],
               rescue=int(v["lift"] == 1), regress=int(v["lift"] == -1),
               baseline_errors=v["baseline_error"], extra=v["extra"], updates=v["updates"])
    acc.update({f"{label}_n": 1})


def weight_interval(row):
    lo, hi = (row[name] for name in ("gap_lower", "gap_upper"))
    return int(lo or 0), None if hi in (None, "") else int(hi)


def contrast(cells, metric, draws, rng):
    obs = 0.
    weight = 0.
    null = np.zeros(draws)
    tie_count = certified = overlap = 0
    for by_gap in cells.values():
        ties, positive = by_gap["tie"], by_gap["positive"]
        nt, np_ = sum(ties.values()), sum(positive.values())
        if not nt or not np_:
            continue
        hist = np.array([ties[j]+positive[j] for j in (-1, 0, 1)], dtype=np.int64)
        total = nt + np_
        counts = rng.multivariate_hypergeometric(hist, nt, size=draws) if np.count_nonzero(hist) > 1 else None
        mu = nt * (hist[2] - hist[0]) / total
        if counts is not None:
            null += counts[:, 2] - counts[:, 0] - mu
        obs += ties[1] - ties[-1] - mu
        weight += nt * np_ / total
        tie_count += nt
        certified += np_
        overlap += 1
    return dict(endpoint=metric, common_strata=overlap, tie_shots=tie_count, certified_positive_shots=certified,
                tie_minus_positive_pp=100*obs/weight if weight else "",
                stratified_p=(1+np.count_nonzero(np.abs(null) >= abs(obs)-1e-12))/(draws+1) if weight else "")


def ler_bounds(certain_count, certain_errors, optional_count, optional_errors):
    """Worst and best admissible error fractions for a nonempty membership set."""
    if not certain_count and not optional_count:
        return "", ""
    lower_denom = certain_count + optional_count - optional_errors
    upper_denom = certain_count + optional_errors
    return (certain_errors/lower_denom if lower_denom else 1.,
            (certain_errors+optional_errors)/upper_denom if upper_denom else 0.)


def analyze_archive(collection, output):
    breakdown = defaultdict(Counter)
    bins = defaultdict(Counter)
    exact = defaultdict(lambda: defaultdict(lambda: defaultdict(Counter)))
    threshold_groups = defaultdict(list)
    observed = Counter()
    for cohort in ("archive", "tie"):
        for code, p, row, canon in iter_join(collection, cohort):
            observed[cohort] += 1
            category = row["gap"]
            lo, hi = weight_interval(row)
            if hi is not None and not 0 <= lo <= hi:
                raise AssertionError("inverted posterior bounds")
            for mode in (*NATIVE_MODES, *CANONICAL_MODES):
                v = endpoints(row, canon, mode)
                if not v["eligible"]:
                    continue
                d = v["depth"]
                scopes = ("all",) if code in {"color", "surface"} else ("all", "larger")
                populations = [(code, str(p)), *((label, "all") for label in scopes)]
                for label, rate in populations:
                    add(breakdown[cohort, mode, label, rate, d, category], v, category)
                    add(breakdown[cohort, mode, label, rate, "all", category], v, category)
                if cohort == "archive":
                    add(bins[mode, code, p, d, lo, hi], v, category)
                    threshold_groups[mode, code, p].append((lo, hi, v))
                    gap = "tie" if hi == 0 else "positive" if lo > 0 else None
                    if gap:
                        values = {name: v[name] for name in ("second", "lighter", "lift")}
                        if v["baseline_error"]:
                            values["rescue_given_failure"] = int(v["lift"] == 1)
                        else:
                            values["regression_given_success"] = int(v["lift"] == -1)
                        for scope in scopes:
                            for metric, value in values.items():
                                exact[scope, mode, metric][code, p, d][gap][value] += 1
    if observed != {"archive": 10752, "tie": 293}:
        raise AssertionError(f"unexpected annotated-cohort counts {observed}")

    fields = ("n", "second", "lighter", "rescue", "regress", "lift", "baseline_errors", "extra", "updates")
    write_csv(output/"archived-gap-outcomes.csv", [
        dict(cohort=cohort, policy=mode, code=code, p=p, depth=depth, gap=group,
             **{k: v[k] for k in fields})
        for (cohort, mode, code, p, depth, group), v in sorted(breakdown.items(), key=lambda t: str(t[0]))
    ])
    write_csv(output/"archived-weight-gap-bins.csv", [
        dict(policy=mode, code=code, p=p, depth=depth, gap_lower=lo, gap_upper=hi,
             **{k: v[k] for k in fields})
        for (mode, code, p, depth, lo, hi), v in sorted(bins.items(), key=lambda t: str(t[0]))
    ])
    rng = np.random.default_rng(261127)
    write_csv(output/"stratified-tie-contrast.csv", [
        dict(scope=scope, policy=mode, **contrast(exact[scope,mode,metric], metric, 20000, rng))
        for scope in ("all", "larger") for mode in (*NATIVE_MODES, *CANONICAL_MODES) for metric in METRICS
    ])
    threshold_rows = []
    for (mode, code, p), entries in sorted(threshold_groups.items()):
        # A similarity cut includes all classes whose integer gap is at most k.
        last = max(hi if hi is not None else lo for lo, hi, _ in entries)
        q = p/(1-p)
        for k in range(last+1):
            certain = [v for lo, hi, v in entries if hi is not None and hi <= k]
            ambiguous = [v for lo, hi, v in entries if lo <= k and (hi is None or k < hi)]
            y = sum(v["baseline_error"] for v in certain)
            y_possible = sum(v["baseline_error"] for v in ambiguous)
            net = sum(v["lift"] for v in certain)
            ambiguous_rescues = sum(v["lift"] == 1 for v in ambiguous)
            ambiguous_regressions = sum(v["lift"] == -1 for v in ambiguous)
            before = ler_bounds(len(certain), y, len(ambiguous), y_possible)
            after = ler_bounds(len(certain), y-net, len(ambiguous),
                               y_possible-ambiguous_rescues+ambiguous_regressions)
            threshold_rows.append(dict(policy=mode, code=code, p=p, maximum_weight_gap=k,
                                       minimum_similarity=q**k, eligible=len(entries),
                                       definite_members=len(certain), ambiguous_members=len(ambiguous),
                                       definite_baseline_errors=y, definite_rescues=sum(v["lift"] == 1 for v in certain),
                                       definite_regressions=sum(v["lift"] == -1 for v in certain),
                                       ambiguous_rescues=ambiguous_rescues, ambiguous_regressions=ambiguous_regressions,
                                       baseline_ler_lower=before[0], baseline_ler_upper=before[1],
                                       policy_ler_lower=after[0], policy_ler_upper=after[1],
                                       net_rescues_lower=net-ambiguous_regressions,
                                       net_rescues_upper=net+ambiguous_rescues))
    write_csv(output/"archived-similarity-thresholds.csv", threshold_rows)


def spectra(code):
    """Count all X errors by exact syndrome, logical class, and physical weight."""
    positions = np.arange(code.n, dtype=np.uint32)
    errors = ((np.arange(1 << code.n, dtype=np.uint32)[:, None] >> positions) & 1).astype(np.uint8)
    s_powers = 1 << np.arange(len(code.hz), dtype=np.uint32)
    c_powers = 1 << np.arange(code.k, dtype=np.uint32)
    syndrome = ((errors @ code.hz.T) & 1) @ s_powers
    logical = ((errors @ code.logical_z.T) & 1) @ c_powers
    classes, stride = 1 << code.k, code.n+1
    key = (syndrome*classes+logical)*stride + errors.sum(axis=1).astype(np.int64)
    bins = np.bincount(key, minlength=(1 << len(code.hz))*classes*stride).reshape(-1, classes, stride)
    return bins, s_powers, c_powers


def exact_small(collection, output, survey, libraries):
    modes = ("native_2", "native_2_after_split", "canonical_frontier", "canonical_depth2_frontier")
    reference = {}
    files = {"canonical":collection/"convergence/exact-small-population.csv",
             "native":collection/"native-quota/exact-small.csv"}
    for kind, file in files.items():
        with file.open() as f:
            for row in csv.DictReader(f):
                mode = row["policy"]
                if kind == "canonical":
                    mode = {"frontier-16-deep":"canonical_depth2_frontier",
                            "second_frontier":"canonical_frontier"}.get(mode, mode)
                reference[row["code"],float(row["p"]),mode] = float(
                    row["ler_pct"] if kind == "native" else row["policy_ler_pct"])
    family_results, split_table, all_aggregates = [], [], []
    for code_id in ("color", "surface"):
        code, _ = load_study_code(code_id, survey)
        bins, s_powers, c_powers = spectra(code)
        support = np.flatnonzero(bins.any(axis=(1, 2)))
        gaps = {j: [leading_gap(hist)["weight_gap"] for hist in bins[j]] for j in support}
        for p in (.04, .06, .09):
            a, b = Fraction(str(p)).as_integer_ratio()
            full_mass = b**code.n
            weights = np.array([a**w*(b-a)**(code.n-w) for w in range(code.n+1)], dtype=object)
            mass = bins @ weights
            if sum(mass.flat) != full_mass:
                raise AssertionError("small-code exactly integrated channel did not normalize")
            aggregates = defaultdict(Counter)
            controls = {m: Counter() for m in modes}
            canonical = RecordedBeam(code.hz, p, config_for(code.hz))
            with Adapter(libraries/"observed.so",code.hz,p) as native:
                for j in support:
                    s = ((j & s_powers) != 0).astype(np.uint8)
                    total = sum(mass[j])
                    canonical.reset(s)
                    first, base_work, searches, _, _ = measure(canonical)
                    nbase, nmeta, _ = native.decode(s, NATIVE["native_1"])
                    base_order = sorted(mass[j], reverse=True)
                    for mode in modes:
                        if mode.startswith("native"):
                            c0, d, w0 = nbase, nmeta["first_depth"], nmeta["updates"]
                            e, facts, _ = native.decode(s, NATIVE[mode])
                            w1 = facts["updates"]
                        else:
                            c0 = None if first is None else first.candidate
                            d, w0 = (DEPTH_NONE if first is None else len(first.fixed)), base_work
                            name, trigger = CANONICAL_MODES[mode]
                            search = searches[name.removesuffix("-deep")] if d >= trigger else None
                            selected = (search is not None and search.proposal is not None
                                        and search.proposal.candidate.sum() < c0.sum())
                            e = search.proposal.candidate if selected else c0
                            w1 = w0 + (search.extra if search else 0)

                        def logical(candidate):
                            if candidate is not None and np.array_equal((code.hz@candidate)&1,s):
                                return int(((code.logical_z@candidate)&1) @ c_powers)
                            return None

                        base_id, new_id = logical(c0), logical(e)
                        before = mass[j,base_id] if base_id is not None else 0
                        after = mass[j,new_id] if new_id is not None else 0
                        delta = after-before
                        work = (w1-w0)*total
                        incumbent_gap = gaps[j][base_id] if base_id is not None else None
                        updated = dict(syndromes=1, mass=total, base_correct=before, correct=after, net=delta,
                                       extra_work=work, base_work=w0*total,
                                       better=int(delta>0), worse=int(delta<0), changed=int(base_id!=new_id))
                        controls[mode].update(updated)
                        groups = [("all", "all"), (d, "all"), (d, incumbent_gap), ("all", incumbent_gap)]
                        for depth, gap in groups:
                            aggregates[mode,depth,gap].update(updated)
                        if incumbent_gap is not None:
                            family_results.append(dict(code=code_id,p=p,policy=mode,syndrome=key_from_bits(s),
                                depth=d,incumbent_class=base_id,alternate_class=new_id,
                                incumbent_gap=incumbent_gap,syndrome_probability=total/full_mass,
                                injected_tie_probability=sum(weight for k, weight in enumerate(mass[j])
                                                             if gaps[j][k]==0)/total,
                                incumbent_mass=before/total,returned_mass=after/total,
                                map_class_gap=(base_order[0]-base_order[1])/total,
                                extra_updates=w1-w0, delta_correct_probability=delta/total))
            for mode, acc in controls.items():
                ler = 100*(full_mass-acc["correct"])/full_mass
                if not isclose(ler, reference[code_id,p,mode], abs_tol=1e-10):
                    raise AssertionError(f"{code_id} {p} {mode} diverged from exhaustive reference")
                all_aggregates.append(dict(code=code_id,p=p,policy=mode,syndromes=acc["syndromes"],
                                           gain_pp=100*acc["net"]/full_mass,
                                           extra_pct=100*acc["extra_work"]/acc["base_work"], ler_pct=ler))
            for (mode, d, gap), acc in sorted(aggregates.items(), key=lambda t: str(t[0])):
                split_table.append(dict(code=code_id,p=p,policy=mode,depth=d,incumbent_gap=gap,
                     syndromes=acc["syndromes"],syndrome_mass=acc["mass"]/full_mass,
                     logical_changes=acc["changed"],better_class_mass=acc["better"],worse_class_mass=acc["worse"],
                     gain_pp=100*acc["net"]/full_mass,extra_pct=100*acc["extra_work"]/controls[mode]["base_work"]))
    write_csv(output/"exact-small-syndromes.csv", family_results)
    write_csv(output/"exact-small-incumbent-gaps.csv", split_table)
    write_csv(output/"exact-small-baseline-check.csv", all_aggregates)


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--collection", type=Path, default=COLLECTION)
    args.add_argument("--survey", type=Path, default=ROOT/".git/degeneracy-runtime/survey")
    args.add_argument("--output", type=Path, default=COLLECTION/"degeneracy")
    args.add_argument("--libraries", type=Path, required=True)
    cli = args.parse_args()
    cli.output.mkdir(parents=True, exist_ok=True)
    analyze_archive(cli.collection,cli.output)
    exact_small(cli.collection,cli.output,cli.survey,cli.libraries)


if __name__ == "__main__":
    main()
