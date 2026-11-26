"""Summarize paired Beam outcomes and normalize selected exact branch posteriors."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import replace
import csv
from fractions import Fraction
import gzip
import json
from pathlib import Path

import numpy as np
from scipy.stats import binomtest

from adversarial_errors.affine_posterior import HistogramKernel, exact_counts, iid_mass
from study_beam_convergence import (
    BUDGETS, POLICIES, RecordedBeam, Search, compact_trace, config_for, continuation_at,
    label, load_study_code, measure, resume_middle_split,
)
from run_degeneracy_channel import ROOT, key_from_bits, load_code


def read_rows(path):
    with gzip.open(path, "rt") as stream:
        yield from map(json.loads, stream)


DEPTH_GATED = ("root-8-deep", "root-16-deep", "frontier-8-deep", "frontier-16-deep", "second_frontier-deep")


def chosen(mode, row):
    if mode.endswith("-deep"):
        if row["depth"] not in (2, 3):
            return (0, None)
        mode = mode.removesuffix("-deep")
    if mode.startswith("middle-") and row["depth"] == 2:
        mode = "sibling-" + mode.removeprefix("middle-")
    return row["policies"].get(mode, (0, None))


def aggregate(rows, mode):
    n = len(rows)
    count = Counter()
    cost = []
    for row in rows:
        extra, alternate = chosen(mode, row)
        cost.append(extra / row["edge_count"])
        count["prefix_updates"] += row["prefix"]
        count["extra_updates"] += extra
        count["baseline_correct"] += int(row["correct"])
        count["active"] += int(extra > 0)
        if alternate is None:
            continue
        weight, same, correct, _ = alternate
        delta = row["weight"] - weight
        count["distinct"] += 1
        count["cross_class"] += int(not same)
        count["same_weight"] += int(delta == 0)
        count["same_weight_cross_class"] += int(delta == 0 and not same)
        count["heavier"] += int(delta < 0)
        if delta > 0:
            count["lighter"] += 1
            count["lighter_cross_class"] += int(not same)
            count["rescues"] += int(not row["correct"] and correct)
            count["regressions"] += int(row["correct"] and not correct)
    wins, losses = count["rescues"], count["regressions"]
    net = wins - losses
    active_cost = [x for x in cost if x]
    return dict(shots=n, first_valid=sum(r["depth"] is not None for r in rows),
                split_hits=sum(bool(r["depth"]) for r in rows), active=count["active"],
                first_logical_error_pct=100 * (1 - count["baseline_correct"] / n),
                new_logical_error_pct=100 * (1 - (count["baseline_correct"] + net) / n),
                gain_pp=100 * net / n, distinct=count["distinct"], cross_class=count["cross_class"],
                lighter=count["lighter"], lighter_cross_class=count["lighter_cross_class"],
                same_weight=count["same_weight"], same_weight_cross_class=count["same_weight_cross_class"],
                heavier=count["heavier"], rescues=wins, regressions=losses, net=net,
                discordance_p=binomtest(wins, wins + losses).pvalue if wins + losses else 1.0,
                mean_extra_sweeps=float(np.mean(cost)),
                p95_extra_sweeps=float(np.quantile(cost, .95)),
                p99_extra_sweeps=float(np.quantile(cost, .99)),
                mean_active_extra_sweeps=float(np.mean(active_cost)) if active_cost else 0.0,
                p95_active_extra_sweeps=float(np.quantile(active_cost, .95)) if active_cost else 0.0,
                extra_update_pct=100 * count["extra_updates"] / count["prefix_updates"])


def write_csv(path, rows):
    if rows:
        with path.open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)


def group_keys(meta, row):
    cohort, code, p = meta["cohort"], meta["code"], meta["p"]
    yield (cohort, code, p, "all", "all")
    yield (cohort, code, "all", "all", "all")
    yield (cohort, "all", p, "all", "all")
    yield (cohort, "all", "all", "all", "all")
    depth = str(row["depth"]) if row["depth"] is not None else "no_match"
    if depth in ("1", "2", "3"):
        yield (cohort, "all", "all", depth, "all")
        yield (cohort, code, "all", depth, "all")
    if row["gap"] != "unmeasured":
        yield (cohort, "all", "all", "all", row["gap"])
        yield (cohort, code, "all", "all", row["gap"])
        if depth in ("1", "2", "3"):
            yield (cohort, "all", "all", depth, row["gap"])
        if row["gap"] in ("exact_positive", "exact_tie"):
            yield (cohort, "all", p, "all", f'exact-weight-gap-{row["gap_lower"]}')


def pin_summary(directory, metadata):
    counts = defaultdict(Counter)
    odds = defaultdict(list)
    for meta, path in metadata:
        if meta["cohort"] not in {"tie", "archive"}:
            continue
        traces = directory / f"{path.stem}.traces.jsonl.gz"
        for t in read_rows(traces):
            if t["witness_kind"] != "archive":
                continue
            stages = [("initial", t["initial"])]
            first = next((b for b in t["branches"] if b["id"] == t["baseline_stage"]), None)
            if first is not None:
                stages.append(("first", first))
                stages.extend(t["continuations"].items())
            for name, s in stages:
                for code in ("all", meta["code"]):
                    key = (meta["cohort"], code, t["gap"], name, len(s["pins"]))
                    counts[key][sum(s["admits"])] += 1
                    counts[key]["stages"] += 1
                    counts[key]["converged"] += int(s["converged"])
                    val = s["factorized_llr_log_odds_first_over_second"]
                    if val is not None:
                        odds[key].append(abs(val))
    output = []
    for key, c in sorted(counts.items()):
        cohort, code, gap, stage, depth = key
        output.append(dict(cohort=cohort, code=code, gap=gap, stage=stage, depth=depth,
                           count=c["stages"], none=c[0], one=c[1], both=c[2], converged=c["converged"],
                           median_abs_factorized_log_odds=float(np.median(odds[key])) if odds[key] else ""))
    return output


def unpack(key, length):
    return np.unpackbits(np.frombuffer(bytes.fromhex(key), dtype=np.uint8), bitorder="little")[:length]


def exact_paths(kernel, code, error, p, segments):
    """Exact rational physical and class posteriors for selected fixed paths."""
    h = code.hz
    s = (h @ error) & 1
    full = np.vstack((h, code.logical_z))
    all_candidates = {key_from_bits(x.candidate): x.candidate for x in segments if x.converged}

    def synd_mass(pins):
        bins, fact = exact_counts(kernel, h, s, pins=pins)
        return iid_mass(bins, p), fact

    base_mass, geometry = synd_mass(())
    visited = sorted({segment.fixed for segment in segments} | {()})
    mass = {pins: synd_mass(pins)[0] if pins else base_mass for pins in visited}
    grouped = {}
    for seq, candidate in all_candidates.items():
        weight = int(candidate.sum())
        target = np.r_[s, (code.logical_z @ candidate) & 1]
        unconditional = p**weight * (1 - p)**(code.n - weight)
        logical = key_from_bits(target[len(s):])
        all_paths = []
        for pins in visited:
            if not mass[pins]:
                continue
            admits = all(candidate[q] == bit for q, bit in pins)
            hist = exact_counts(kernel, full, target, pins=pins)[0]
            all_paths.append(dict(pins=pins, retained_mass=float(mass[pins] / base_mass),
                                  representative=float(unconditional / mass[pins]) if admits else 0.0,
                                  logical_class=float(iid_mass(hist, p) / mass[pins])))
        grouped[seq] = dict(weight=weight, logical_label=logical, coordinates=np.flatnonzero(candidate).tolist(),
                            path_probabilities=all_paths)
    return {"syndrome_geometry": geometry, "corrections": grouped}


def selected_examples(directory, args):
    for code_id in ("color", "surface", "bb72"):
        code, _ = load_code(code_id, args.survey)
        for rate in (.06, .09):
            progress = {}
            pattern = f"{code_id}-{rate:.2f}-iid.rows.jsonl.gz"
            for path in sorted(directory.glob(pattern)):
                for row in read_rows(path):
                    for mode in ("root-8", "root-16", "sibling-8", "second_frontier"):
                        _, alternative = chosen(mode, row)
                        if alternative is None:
                            continue
                        weight, same_class, correct, _ = alternative
                        if weight < row["weight"] and not same_class:
                            kind = ("rescue" if correct else "regression" if row["correct"] else "other_class")
                        elif weight == row["weight"] and not same_class:
                            kind = "equal_weight_cross_class"
                        elif weight < row["weight"]:
                            kind = "lighter_same_class"
                        else:
                            continue
                        if kind not in progress:
                            progress[kind] = (row, mode)
            for kind, (row, mode) in progress.items():
                yield code_id, code, rate, kind, row, mode


def postroot_search(controller, initial):
    """Seed an extra split after successful unmasked BP for the exact small-code study."""
    q = initial.next_variable
    fixed = ((q, 1 - int(initial.candidate[q])),)
    edges = len(controller.columns)
    alternate = controller.continuation((None, fixed), initial, BUDGETS[-1] * edges)
    return {f"postroot-{cap}": continuation_at(alternate, edges, cap) for cap in BUDGETS}


def exact_small_population(args):
    """Integrate all injected X errors on the two small code instances."""
    summaries, changes = [], []
    for code_id in ("color", "surface"):
        code, _ = load_study_code(code_id, args.survey)
        h, logicals = code.hz, code.logical_z
        positions = np.arange(code.n, dtype=np.uint32)
        errors = ((np.arange(1 << code.n, dtype=np.uint32)[:, None] >> positions) & 1).astype(np.uint8)
        s_powers = 1 << np.arange(len(h), dtype=np.uint32)
        c_powers = 1 << np.arange(code.k, dtype=np.uint32)
        syndrome_ids = ((errors @ h.T) & 1) @ s_powers
        class_ids = ((errors @ logicals.T) & 1) @ c_powers
        weights = errors.sum(axis=1).astype(np.int64)
        n_classes = 1 << code.k
        stride = code.n + 1
        packed = (syndrome_ids * n_classes + class_ids) * stride + weights
        bins = np.bincount(packed, minlength=(1 << len(h)) * n_classes * stride).reshape(-1, n_classes, stride)
        support = np.flatnonzero(bins.any(axis=(1, 2)))
        for rate in (.04, .06, .09):
            a, b = Fraction(str(rate)).as_integer_ratio()
            likelihood = np.array([a**w * (b - a)**(code.n - w) for w in range(stride)], dtype=object)
            class_mass = bins @ likelihood
            full_mass = b**code.n
            if sum(class_mass.flat) != full_mass:
                raise AssertionError("exact population mass is not normalized")
            controller = RecordedBeam(h, rate, config_for(h))
            baseline_mass, baseline_work = 0, 0
            postroot_modes = tuple(f"postroot-{cap}" for cap in BUDGETS)
            stats = {m: Counter() for m in (*POLICIES, *DEPTH_GATED, *postroot_modes)}
            for sid in support:
                target = ((sid & s_powers) != 0).astype(np.uint8)
                controller.reset(target)
                first, prefix, results, tape, _ = measure(controller)
                if first is tape.initial:
                    results.update(postroot_search(controller, first))
                mass = sum(class_mass[sid])
                baseline_work += mass * prefix
                if first is None:
                    continue
                first_weight = int(first.candidate.sum())
                first_class = int(((logicals @ first.candidate) & 1) @ c_powers)
                before = class_mass[sid, first_class]
                baseline_mass += before
                for mode, stat in stats.items():
                    if mode.endswith("-deep") and len(first.fixed) < 2:
                        continue
                    search = results.get(mode.removesuffix("-deep"), Search())
                    stat["extra_work"] += mass * search.extra
                    if search.proposal is None:
                        continue
                    stat["distinct"] += 1
                    other = search.proposal
                    other_weight = int(other.candidate.sum())
                    if first_weight <= other_weight:
                        continue
                    other_class = int(((logicals @ other.candidate) & 1) @ c_powers)
                    after = class_mass[sid, other_class]
                    delta = after - before
                    stat["net"] += delta
                    stat["lighter"] += 1
                    stat["beneficial"] += int(delta > 0)
                    stat["harmful"] += int(delta < 0)
                    if other_class != first_class:
                        changes.append(dict(code=code_id, p=rate, policy=mode, syndrome=key_from_bits(target),
                                            depth=len(first.fixed), first_weight=first_weight, other_weight=other_weight,
                                            first_class_before=before/mass, other_class_before=after/mass,
                                            syndrome_probability=mass/full_mass))
            for mode, stat in stats.items():
                summaries.append(dict(code=code_id, p=rate, policy=mode, possible_syndromes=len(support),
                                      baseline_ler_pct=100*(1-baseline_mass/full_mass),
                                      policy_ler_pct=100*(1-(baseline_mass+stat["net"])/full_mass),
                                      gain_pp=100*stat["net"]/full_mass,
                                      extra_update_pct=100*stat["extra_work"]/baseline_work,
                                      second_correction_syndromes=stat["distinct"],
                                      lighter_syndromes=stat["lighter"],
                                      improved_class_mass_syndromes=stat["beneficial"],
                                      decreased_class_mass_syndromes=stat["harmful"]))
    write_csv(args.out / "exact-small-population.csv", summaries)
    write_csv(args.out / "exact-small-transitions.csv", changes)


def middle_replay(directory, args):
    """Measure the prior depth-two split on shots whose first solution is deeper."""
    path = args.out / "middle.jsonl.gz"
    with gzip.open(path, "wt") as stream:
        for m in sorted(directory.glob("*.json")):
            meta = json.loads(m.read_text())
            matches = [r for r in read_rows(directory / f"{m.stem}.rows.jsonl.gz") if r["depth"] == 3]
            if not matches:
                continue
            code, _ = load_study_code(meta["code"], args.survey)
            controller = RecordedBeam(code.hz, meta["p"], replace(config_for(code.hz), solution_limit=1))
            for row in matches:
                error = unpack(row["error"], code.n)
                controller.reset((code.hz @ error) & 1, record=True)
                tape = controller.run_beam(controller.initial_bp())
                first = next((u.segment for u in tape.units if u.unit_id == tape.selected_stage_id), None)
                if first is None or first.stage_id != row["first_id"] or first.candidate.sum() != row["weight"]:
                    raise AssertionError("the final-leaf replay changed the first result")
                other = resume_middle_split(controller, tape, first)
                base_edges = row["edge_count"]
                if other is None:
                    continue
                pol = {}
                for cap in BUDGETS:
                    replay = continuation_at(other, base_edges, cap)
                    alt = None
                    if replay.proposal is not None:
                        c = label(code.logical_z, other.candidate)
                        alt = [int(other.candidate.sum()), c == label(code.logical_z, first.candidate),
                               c == label(code.logical_z, error), other.stage_id]
                    pol[f"middle-{cap}"] = [replay.extra, alt]
                pair = (first.candidate, other.candidate) if other.converged else None
                entry = dict(shard=m.stem, case=row["case"], policies=pol,
                             first=compact_trace(first, pair),
                             middle=compact_trace(other, pair, full=True))
                print(json.dumps(entry), file=stream)


def normalize_examples(directory, args):
    kernel = HistogramKernel(args.library.resolve(), args.threads)
    path = args.out / "exact-examples.jsonl"
    with path.open("w") as stream:
        for code_id, code, rate, kind, row, policy in selected_examples(directory, args):
            error = unpack(row["error"], code.n)
            controller = RecordedBeam(code.hz, rate, config_for(code.hz))
            controller.reset((code.hz @ error) & 1, record=True)
            first, _, result, tape, modified = measure(controller)
            other = result[policy].proposal
            if first.stage_id != row["first_id"] or other.stage_id != row["policies"][policy][1][3]:
                raise AssertionError("selected replay diverged")
            # Include the roots when available. Conditioning normalization is
            # reusable for every candidate in each listed branch.
            segments = [tape.initial, first, other]
            stages = {u.segment.fixed: u.segment for u in tape.units if u.segment is not None}
            for candidate in (first, other):
                for fixed, stage in stages.items():
                    if len(fixed) == 1 and set(fixed).issubset(candidate.fixed) and stage is not candidate:
                        segments.append(stage)
            exact = exact_paths(kernel, code, error, Fraction(str(rate)), segments)
            payload = dict(code=code_id, p=rate, kind=kind, policy=policy, case=row["case"],
                           syndrome=row["syndrome"], injected=key_from_bits(error),
                           first=key_from_bits(first.candidate), other=key_from_bits(other.candidate),
                           first_pins=first.fixed, other_pins=other.fixed, **exact)
            print(json.dumps(payload), file=stream, flush=True)
            print(f"{code_id} {rate} {kind} {row['case']}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--library", type=Path)
    parser.add_argument("--replay-middle", action="store_true")
    parser.add_argument("--middle", type=Path)
    parser.add_argument("--exact-small", action="store_true")
    parser.add_argument("--threads", type=int, default=1)
    parser.add_argument("--survey", type=Path, default=ROOT / ".git/degeneracy-runtime/survey")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    if args.exact_small:
        exact_small_population(args)
        return
    if args.replay_middle:
        middle_replay(args.directory, args)
        return
    if args.library:
        normalize_examples(args.directory, args)
        return
    metadata = [(json.loads(p.read_text()), p) for p in sorted(args.directory.glob("*.json"))]
    extra_pairs = {(r["shard"], r["case"]): r["policies"] for r in read_rows(args.middle)} if args.middle else {}
    groups = defaultdict(list)
    for meta, path in metadata:
        count = 0
        path = args.directory / f"{path.stem}.rows.jsonl.gz"
        for shot in read_rows(path):
            count += 1
            shot["policies"].update(extra_pairs.get((path.name.removesuffix(".rows.jsonl.gz"), shot["case"]), {}))
            for group in group_keys(meta, shot):
                groups[group].append(shot)
        if count != meta["shots"]:
            raise ValueError(f"{path} has an incomplete shot denominator")
    output = []
    modes = (*POLICIES, *DEPTH_GATED)
    if args.middle:
        modes += tuple(f"middle-{cap}" for cap in BUDGETS)
    for group, rows in sorted(groups.items(), key=lambda item: tuple(map(str, item[0]))):
        cohort, code, rate, depth, gap = group
        for m in modes:
            output.append(dict(cohort=cohort, code=code, p=rate, depth=depth, gap=gap, policy=m, **aggregate(rows, m)))
    write_csv(args.out / "comparisons.csv", output)
    write_csv(args.out / "witness-paths.csv", pin_summary(args.directory, metadata))
    print(f"{len(metadata)} strata, {len(output)} comparisons", flush=True)


if __name__ == "__main__":
    main()
