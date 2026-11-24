"""Validate and report one or more completed degeneracy-channel study shards."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
import gzip
import io
import json
import math
from os.path import relpath
from pathlib import Path
from statistics import mean, median
from urllib.parse import quote

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


METHODS = ("bp", "bp_tuned", "qbp", "qbp_tuned")
NAMES = dict(zip(METHODS, ("BP", "Tuned BP", "Q-BP", "Tuned Q-BP"), strict=True))
FAILURES = ("syndrome_failure", "logical_failure")
PAIRS = (("bp", "bp_tuned"), ("qbp", "qbp_tuned"), ("bp", "qbp"), ("bp_tuned", "qbp_tuned"))
COLORS = dict(zip(METHODS, ("#126e75", "#e18b24", "#3d54a8", "#b63e63"), strict=True))


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_csv(path):
    with gzip.open(path, "rt", encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def read_jsonl(path):
    with gzip.open(path, "rt", encoding="utf-8") as file:
        return [json.loads(line) for line in file if line.strip()]


def csv_table(path, records):
    if not records:
        return
    fields = list(dict.fromkeys(field for row in records for field in row))
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def event_csv(path, records):
    if not records:
        return
    with path.open("wb") as destination:
        with gzip.GzipFile(filename="", fileobj=destination, mode="wb", mtime=0) as archive:
            with io.TextIOWrapper(archive, encoding="utf-8", newline="") as file:
                writer = csv.DictWriter(file, fieldnames=list(records[0]), lineterminator="\n")
                writer.writeheader()
                writer.writerows(records)


def ratio(num, den):
    return num / den if den else None


def boolean(value):
    if value not in (True, False, "True", "False"):
        raise ValueError(f"invalid Boolean value {value!r}")
    return value in (True, "True")


def floating(value):
    return float(value) if value not in (None, "") else None


def percent(value, digits=1):
    return "—" if value is None else f"{value:.{digits}%}"


def number(value, digits=3):
    return "—" if value is None else f"{value:.{digits}g}"


def report_link(path, report_root):
    return quote(relpath(path, start=report_root), safe="/.")


def wilson(successes, trials):
    if not trials:
        return None, None
    z = 1.959963984540054
    fraction = successes / trials
    denominator = 1 + z * z / trials
    center = (fraction + z * z / (2 * trials)) / denominator
    half = z * math.sqrt((fraction * (1 - fraction) + z * z / (4 * trials)) / trials) / denominator
    return max(0.0, center - half), min(1.0, center + half)


def paired_p(rescues, regressions):
    discordant = rescues + regressions
    if not discordant:
        return 1.0
    # Rational division retains the exact numerator without a floating-point
    # 2**discordant intermediate that overflows on large cohorts.
    tail = sum(math.comb(discordant, k) for k in range(min(rescues, regressions) + 1))
    return min(1.0, (2 * tail) / (1 << discordant))


def population_cases(cases, population):
    if population == "iid":
        return [row for row in cases if row["cohort"] == "iid"]
    if population == "challenge":
        return [row for row in cases if row["cohort"] != "iid"]
    return [row for row in cases if row["cohort"] == population]


def cutoff_row(row, cases):
    method = row["method"]
    threshold = int(row["weight_gap_cutoff"])
    exact = row["score"] == "certified_only"
    seen = [r for r in cases if not exact or boolean(r["gap_exact"])]
    tp, fp, fn, tn = (int(row[col]) for col in ("tp", "fp", "fn", "tn"))
    counts = Counter((int(r["weight_gap"]) <= threshold, r[method] in FAILURES) for r in seen)
    expected = (counts[True, True], counts[True, False], counts[False, True], counts[False, False])
    if int(row["n"]) != len(seen) or expected != (tp, fp, fn, tn):
        raise ValueError(f"threshold confusion does not reconcile for {row}")
    reference = cases[0].get("reference_weight")
    reference = int(reference) if reference not in (None, "") else None
    reference_exact = boolean(cases[0]["reference_weight_exact"]) if cases[0].get("reference_weight_exact") else False
    intervals = Counter()
    for case in cases:
        gap = int(case["weight_gap"])
        certified = boolean(case["gap_exact"])
        lower = int(case.get("weight_gap_lower") or (gap if certified else 0))
        upper = int(case.get("weight_gap_upper") or (gap if certified else case["second_weight"]))
        if reference is not None:
            upper = min(upper, reference)
        if lower > upper:
            raise ValueError(f"gap lower bound exceeds upper bound for {case['syndrome']}")
        relation = "inside" if upper <= threshold else "outside" if lower > threshold else "unresolved"
        intervals[relation, case[method] in FAILURES] += 1
    known_fail = intervals["inside", True]
    known_success = intervals["inside", False]
    unknown_errors = intervals["unresolved", True]
    unknown_successes = intervals["unresolved", False]
    total_fail = known_fail + intervals["outside", True] + unknown_errors
    precision = ratio(tp, tp + fp)
    recall = ratio(tp, tp + fn)
    outside_risk = ratio(fn, fn + tn)
    failure_prevalence = ratio(tp + fn, len(seen))
    result = {
        **row,
        "weight_gap_cutoff": threshold,
        "log_odds_cutoff": floating(row["log_odds_cutoff"]),
        "reference_weight": reference,
        "reference_weight_exact": reference_exact,
        "normalized_cutoff": threshold / reference if threshold >= 0 and reference_exact and reference else None,
        "chosen_on_training": boolean(row["chosen_on_training"]),
        "n": len(seen), "total_n": len(cases),
        "tp": tp, "fp": fp, "fn": fn, "tn": tn,
        "precision": precision,
        "recall": recall,
        "outside_risk": outside_risk,
        "coverage": ratio(tp + fp, len(seen)),
        "jaccard": ratio(tp, tp + fp + fn),
        "failure_prevalence": failure_prevalence,
        "failure_lift": None if precision is None or not failure_prevalence else precision / failure_prevalence,
        "failure_unknown": unknown_errors,
        "success_unknown": unknown_successes,
        "gap_interval_certified_inside": known_fail + known_success,
        "gap_interval_certified_outside": intervals["outside", True] + intervals["outside", False],
        "gap_interval_unresolved": unknown_errors + unknown_successes,
        "coverage_all_lower": ratio(known_fail + known_success, len(cases)),
        "coverage_all_upper": ratio(known_fail + known_success + unknown_errors + unknown_successes, len(cases)),
        "recall_all_lower": ratio(known_fail, total_fail),
        "recall_all_upper": ratio(known_fail + unknown_errors, total_fail),
        "precision_all_lower": ratio(known_fail, known_fail + known_success + unknown_successes),
        "precision_all_upper": ratio(known_fail + unknown_errors, known_fail + known_success + unknown_errors),
    }
    for failure in FAILURES:
        n = sum(r[method] == failure for r in seen)
        within = sum(r[method] == failure and int(r["weight_gap"]) <= threshold for r in seen)
        result.update({failure + "_total": n, failure + "_within": within,
                       failure + "_capture": ratio(within, n)})
    return result


def average_precision(curve):
    previous_recall, area = 0.0, 0.0
    for row in sorted(curve, key=lambda r: r["weight_gap_cutoff"]):
        recall, precision = row["recall"], row["precision"]
        if recall is None:
            return None
        if precision is not None and recall > previous_recall:
            area += precision * (recall - previous_recall)
        previous_recall = recall
    return area


def resolve_strata(run_directories):
    strata = []
    snapshots = []
    seen = set()
    for root in run_directories:
        root = root.resolve()
        spec = read_json(root / "run.json")
        snapshots.append({"path": str(root), **spec})
        expected = {(code, channel, f"{level:.12g}")
                    for code in spec["codes"] for channel in spec["channels"] for level in spec["levels"]}
        paths = {p.parent.relative_to(root).parts: p for p in root.glob("*/*/*/manifest.json")}
        if missing := expected - paths.keys():
            raise ValueError(f"missing requested strata in {root}: {sorted(missing)}")
        if unexpected := paths.keys() - expected:
            raise ValueError(f"unexpected strata in {root}: {sorted(unexpected)}")
        for (code, channel, level), manifest_path in sorted(paths.items()):
            manifest = read_json(manifest_path)
            p = float(manifest["p"])
            expected_p = float(level)*(1 if channel == "x_bsc" else 1.5)
            key = code, channel, p
            if key in seen or manifest["channel"] != channel or not math.isclose(p, expected_p, rel_tol=1e-11):
                raise ValueError(f"duplicate or inconsistent code, channel and probability {key}")
            if len({manifest[f"{cohort}_seed_sha256"] for cohort in ("training", "evaluation", "challenge")}) != 3:
                raise ValueError(f"overlapping training, evaluation or challenge streams for {key}")
            seen.add(key)
            cases = read_csv(manifest_path.parent / "syndromes.csv.gz")
            thresholds = read_csv(manifest_path.parent / "thresholds.csv.gz")
            if any((r["code"], r["channel"], float(r["physical_p"])) != key for r in cases):
                raise ValueError(f"case identity disagrees with manifest for {key}")
            if len({r["sample"] for r in cases}) != len(cases):
                raise ValueError(f"duplicate sample IDs for {key}")
            iid = population_cases(cases, "iid")
            challenge = population_cases(cases, "challenge")
            if len(iid) != manifest["shots"] or len(challenge) != manifest["challenge_cases"]:
                raise ValueError(f"sample count does not match manifest for {key}")
            for subset, population in ((iid, "iid"), (challenge, "challenge")):
                if sum(boolean(r["gap_exact"]) for r in subset) != manifest[f"gap_certified_{population}"]:
                    raise ValueError(f"gap-certification count does not match manifest for {key}")
                for method in METHODS:
                    actual = Counter(r[method] for r in subset)
                    expected = Counter(manifest["summary"][method][population])
                    if actual != expected:
                        raise ValueError(f"outcome counts disagree for {key} {population} {method}")
            strata.append({
                "code": code, "channel": channel, "p": p, "path": manifest_path.parent,
                "manifest": manifest, "code_record": read_json(root / code / "code.json"),
                "cases": cases, "thresholds": thresholds,
            })
    if not strata:
        raise ValueError("no completed strata found")
    return sorted(strata, key=lambda r: (r["code"], r["channel"], r["p"])), snapshots


def decoder_records(stratum):
    base = {name: stratum[name] for name in ("code", "channel", "p")}
    cases = stratum["cases"]
    manifest = stratum["manifest"]
    decoders, pairs, weights = [], [], []
    cohorts = sorted({r["cohort"] for r in cases if r["cohort"] != "iid"})
    for population in ("iid", "challenge", *cohorts):
        subset = population_cases(cases, population)
        if not subset:
            continue
        common = {**base, "population": population, "n": len(subset)}
        counts = Counter(int(r["weight_gap"]) for r in subset if boolean(r["gap_exact"]))
        weights.extend({
            **common, "score": score, "weight_gap": gap, "count": count,
            "fraction_of_scored": count / sum(histogram.values()),
        } for score, histogram in (
            ("certified_only", counts),
            ("candidate_inclusive", Counter(int(r["weight_gap"]) for r in subset)),
        ) for gap, count in sorted(histogram.items()))
        for method in METHODS:
            outcome_counts = Counter(r[method] for r in subset)
            failure_count = sum(outcome_counts[k] for k in FAILURES)
            low, high = wilson(failure_count, len(subset)) if population == "iid" else (None, None)
            family = method.removesuffix("_tuned")
            decoders.append({
                **common, "method": method,
                "selected_policy": manifest["tuning"][family]["selected"] if method.endswith("_tuned") else "spa",
                "failures": failure_count, "failure_rate": failure_count / len(subset),
                "wilson95_low": low, "wilson95_high": high,
                **{outcome: outcome_counts[outcome] for outcome in (*FAILURES, "stabilizer_equivalent", "exact_representative")},
                "mean_sweeps": mean(int(r[method + "_sweeps"]) for r in subset),
                "certified_n": sum(boolean(r["gap_exact"]) for r in subset),
                "distinct_syndromes": len({r["syndrome"] for r in subset}),
                "distinct_classes": len({(r["syndrome"], r["logical_label"]) for r in subset}),
            })
        for baseline, contender in PAIRS:
            outcomes = Counter((r[baseline] in FAILURES, r[contender] in FAILURES) for r in subset)
            rescues, regressions = outcomes[True, False], outcomes[False, True]
            pairs.append({
                **common, "baseline": baseline, "contender": contender,
                "both_fail": outcomes[True, True], "both_succeed": outcomes[False, False],
                "rescues": rescues, "regressions": regressions, "net_rescues": rescues - regressions,
                "exact_p": paired_p(rescues, regressions) if population == "iid" else None,
            })
    return decoders, pairs, weights


def certainty_records(stratum):
    base = {name: stratum[name] for name in ("code", "channel", "p")}
    output = []
    for population in ("iid", "challenge"):
        subset = population_cases(stratum["cases"], population)
        subset = [(r, floating(r.get("top_class_mass")), floating(r.get("true_class_mass"))) for r in subset]
        complete = [(r, top, truth) for r, top, truth in subset if top is not None and truth is not None]
        bins = {}
        for r, top, truth in complete:
            gap_level = "gap_zero" if int(r["weight_gap"]) == 0 else "gap_positive"
            certainty = "top_mass_at_least_0.9" if top >= .9 else "top_mass_below_0.9"
            for label in ("all", gap_level, certainty, f"{gap_level}/{certainty}"):
                bins.setdefault(label, []).append((r, top, truth))
        for label, values in bins.items():
            for method in METHODS:
                total = len(values)
                faults = sum(r[method] in FAILURES for r, _, _ in values)
                leading_true = sum(math.isclose(top, truth, rel_tol=1e-10) for _, top, truth in values)
                output.append({
                    **base, "population": population, "subset": label, "method": method, "n": total,
                    "failures": faults, "failure_rate": faults / total,
                    "syndrome_failures": sum(r[method] == "syndrome_failure" for r, _, _ in values),
                    "mean_top_class_mass": mean(top for _, top, _ in values),
                    "mean_true_class_mass": mean(truth for _, _, truth in values),
                    "true_is_tied_or_unique_map": leading_true,
                    "failures_when_true_is_map": sum(r[method] in FAILURES and math.isclose(top, truth, rel_tol=1e-10)
                                                     for r, top, truth in values),
                    "mean_bayes_risk": mean(1 - top for _, top, _ in values)
                    if label == "all" and population == "iid" and total == len(subset) else None,
                })
    return output


def path_records(stratum):
    directory = stratum["path"]
    trials_file = directory / "path_trials.jsonl.gz"
    events_file = directory / "path_posteriors.jsonl.gz"
    if not trials_file.exists() and not events_file.exists():
        return [], [], []
    trials, events = read_jsonl(trials_file), read_jsonl(events_file)
    samples = {int(row["sample"]): row for row in stratum["cases"]}
    by_trial = {}
    base = {name: stratum[name] for name in ("code", "channel", "p")}
    for trial in trials:
        key = trial["sample"], trial["method"]
        if key in by_trial or key[0] not in samples:
            raise ValueError(f"missing or duplicate path trial {key} in {directory}")
        case = samples[key[0]]
        if trial["cohort"] != case["cohort"] or not math.isclose(trial["gap"], float(case["gap"]), abs_tol=1e-12):
            raise ValueError(f"path trial does not match original case {key} in {directory}")
        by_trial[key] = trial
    grouped = defaultdict(list)
    event_counts = Counter()
    event_rows = []
    event_fields = (
        "sample", "method", "cohort", "gap", "weight_gap", "gap_exact", "selection_stratum", "scope",
        "sector", "event_index", "retained_original_mass", "original_gap", "conditioned_gap",
        "original_top_probability", "conditioned_top_probability", "original_runner_up_probability",
        "conditioned_runner_up_probability", "original_leader", "conditioned_leader",
        "original_runner_up", "conditioned_runner_up", "original_true_class_mass", "conditioned_true_class_mass",
        "original_planted_gap", "conditioned_planted_gap", "leader_changed", "all_original_leaders_displaced",
        "proposal_probability",
    )
    for event in events:
        key = event["sample"], event["method"]
        if key not in by_trial:
            raise ValueError(f"event has no matching path trial {key} in {directory}")
        event_counts[key] += 1
        trial = by_trial[key]
        population = "iid_subset" if trial["cohort"] == "iid" else "challenge_subset"
        score = "certified" if trial["gap_exact"] else "candidate"
        gap = "zero_gap" if trial["weight_gap"] == 0 else "positive_gap"
        grouped[(key[1], population, score, gap, event["scope"])].append(event)
        control_event = event.get("controller_event", {})
        event_rows.append({
            **base, **{name: event.get(name) for name in event_fields},
            "terminal_outcome": trial["outcome"], "control_outcome": trial.get("control_outcome"),
            "event_status": control_event.get("status"),
            "event_original_valid": control_event.get("valid"),
            "event_extended_valid": control_event.get("extended_valid"),
        })
    for key, trial in by_trial.items():
        if event_counts[key] != trial["event_count"]:
            raise ValueError(f"event count does not match path trial {key} in {directory}")
    trial_groups = defaultdict(list)
    for trial in trials:
        population = "iid_subset" if trial["cohort"] == "iid" else "challenge_subset"
        score = "certified" if trial["gap_exact"] else "candidate"
        gap = "zero_gap" if trial["weight_gap"] == 0 else "positive_gap"
        trial_groups[(trial["method"], population, score, gap)].append(trial)
    trial_summary = []
    for (method, population, score, gap), subset in sorted(trial_groups.items()):
        failures = sum(trial["outcome"] in FAILURES for trial in subset)
        single_baseline = "qbp" if method == "asced" else "bp"
        rescues = 0
        regressions = 0
        for trial in subset:
            base_failed = samples[trial["sample"]][single_baseline] in FAILURES
            failed = trial["outcome"] in FAILURES
            rescues += base_failed and not failed
            regressions += failed and not base_failed
        matched = [trial for trial in subset if trial.get("control_outcome") is not None]
        controls = Counter((trial["control_outcome"] in FAILURES, trial["outcome"] in FAILURES) for trial in matched)
        sweep_counts, directed_counts = [], []
        for trial in subset:
            work = list(trial.get("controller_work", {}).values())
            if work and all(type(value) is int for value in work):
                sweep_counts.append(sum(work))
            if work and all(isinstance(value, dict) and "check_to_variable_updates" in value for value in work):
                directed_counts.append(sum(v["check_to_variable_updates"] + v["variable_to_check_updates"] for v in work))
        trial_summary.append({
            **base, "method": method, "population": population, "score": score, "gap": gap,
            "n": len(subset), "eventful_shots": sum(trial["event_count"] > 0 for trial in subset),
            "failure_count": failures, "failure_rate": failures / len(subset),
            "syndrome_failure": sum(trial["outcome"] == "syndrome_failure" for trial in subset),
            "logical_failure": sum(trial["outcome"] == "logical_failure" for trial in subset),
            "baseline": single_baseline, "rescues": rescues, "regressions": regressions,
            "control": " / ".join(sorted({trial["control"] for trial in matched})),
            "control_n": len(matched),
            "control_rescues": controls[True, False] if matched else None,
            "control_regressions": controls[False, True] if matched else None,
            "control_both_fail": controls[True, True] if matched else None,
            "control_both_succeed": controls[False, False] if matched else None,
            "mean_sector_sweeps": mean(sweep_counts) if sweep_counts else None,
            "mean_directed_edge_updates": mean(directed_counts) if directed_counts else None,
        })
    posterior_summary = []
    for (method, population, score, gap, scope), subset in sorted(grouped.items()):
        masses = [r["retained_original_mass"] for r in subset if r["retained_original_mass"] is not None]
        both_gaps = [(r["original_gap"], r["conditioned_gap"]) for r in subset
                     if r["original_gap"] is not None and r["conditioned_gap"] is not None]
        deltas = [new - old for old, new in both_gaps]
        probabilities = [(r["original_top_probability"], r["conditioned_top_probability"]) for r in subset
                         if r.get("original_top_probability") is not None and r.get("conditioned_top_probability") is not None]
        class_mass = [(r["original_true_class_mass"], r["conditioned_true_class_mass"]) for r in subset
                      if r.get("original_true_class_mass") is not None and r.get("conditioned_true_class_mass") is not None]
        proposals = [r["proposal_probability"] for r in subset if r.get("proposal_probability") is not None]
        planted_gaps = [(r["original_planted_gap"], r["conditioned_planted_gap"]) for r in subset
                        if r.get("original_planted_gap") is not None and r.get("conditioned_planted_gap") is not None]
        changes = sum(r["leader_changed"] is True for r in subset)
        comparable_leaders = sum(r["original_leader"] is not None and r["conditioned_leader"] is not None
                                 for r in subset)
        posterior_summary.append({
            **base, "method": method, "population": population, "score": score, "gap": gap, "scope": scope,
            "path_events": len(subset), "distinct_shots": len({r["sample"] for r in subset}),
            "events_with_original_mass": len(masses), "mean_original_mass": mean(masses) if masses else None,
            "median_original_mass": median(masses) if masses else None,
            "comparable_gaps": len(deltas), "median_conditioned_minus_original_gap": median(deltas) if deltas else None,
            "gap_widened": sum(delta > 1e-10 for delta in deltas),
            "gap_narrowed": sum(delta < -1e-10 for delta in deltas),
            "ties_split": sum(abs(old) <= 1e-10 < new for old, new in both_gaps),
            "comparable_planted_gaps": len(planted_gaps),
            "planted_ties_split": sum(abs(old) <= 1e-10 < new for old, new in planted_gaps),
            "comparable_top_probabilities": len(probabilities),
            "mean_original_leading_probability": mean(old for old, _ in probabilities) if probabilities else None,
            "mean_conditioned_leading_probability": mean(new for _, new in probabilities) if probabilities else None,
            "mean_true_class_probability_change": mean(new - old for old, new in class_mass) if class_mass else None,
            "events_with_proposal_probability": len(proposals),
            "mean_proposal_probability": mean(proposals) if proposals else None,
            "median_proposal_probability": median(proposals) if proposals else None,
            "events_with_zero_proposal_probability": sum(p == 0 for p in proposals),
            "singleton_support_events": sum(r["conditioned_gap"] is None and r["conditioned_leader"] is not None
                                            for r in subset),
            "empty_support_events": sum(r["conditioned_leader"] is None for r in subset),
            "leader_reordering_count": changes,
            "all_original_leaders_displaced": sum(r.get("all_original_leaders_displaced") is True for r in subset),
            "comparable_leaders": comparable_leaders,
            "leader_reordering_rate": ratio(changes, comparable_leaders),
        })
    return trial_summary, posterior_summary, event_rows


def overview_figure(cutoffs, output):
    fig, axes = plt.subplots(2, 2, figsize=(9, 7), sharex=True, sharey=True, layout="constrained")
    for i, population in enumerate(("iid", "challenge")):
        for j, score in enumerate(("certified_only", "candidate_inclusive")):
            ax = axes[i, j]
            for method in METHODS:
                rows = [r for r in cutoffs if r["population"] == population and r["score"] == score
                        and r["method"] == method and r["weight_gap_cutoff"] == 0
                        and r["precision"] is not None and r["recall"] is not None]
                ax.scatter([r["recall"] for r in rows], [r["precision"] for r in rows],
                           color=COLORS[method], alpha=.6, s=28, label=NAMES[method])
            label = "IID" if population == "iid" else "Structured challenges"
            score_label = "certified gaps" if score == "certified_only" else "candidate-inclusive"
            ax.set_title(f"{label}, {score_label}")
            ax.grid(alpha=.22)
            ax.set_xlim(-.05, 1.05)
            ax.set_ylim(-.05, 1.05)
            if i == 1:
                ax.set_xlabel("Fraction of failures captured")
            if j == 0:
                ax.set_ylabel("Failure probability inside channel")
    axes[0, 0].legend(frameon=False, fontsize=8)
    fig.suptitle("Failure overlap at the equal-posterior cutoff")
    fig.savefig(output / "gap-zero-overlap.png", dpi=180)
    plt.close(fig)


def curve_figure(curves, output):
    desired = ("color", "surface", "bb72", "gross")
    keys = sorted({(r["code"], r["channel"], float(r["p"])) for r in curves if r["population"] == "iid"})
    chosen = []
    for name in (*desired, *(key[0] for key in keys)):
        if len(chosen) == 4:
            break
        if name in {key[0] for key in chosen}:
            continue
        available = [key for key in keys if key[0] == name]
        if available:
            chosen.append(min(available, key=lambda key: (key[1] != "depolarizing", abs(key[2] - .09))))
    fig, axes = plt.subplots(1, len(chosen), figsize=(3.2 * len(chosen), 3.5), squeeze=False,
                             sharey=True, layout="constrained")
    for ax, (name, channel, p) in zip(axes[0], chosen, strict=True):
        current = [r for r in curves if (r["code"], r["channel"], float(r["p"])) == (name, channel, p)
                   and r["population"] == "iid"]
        certified = [r for r in current if r["score"] == "certified_only" and r["n"] == r["total_n"]]
        score = "certified_only" if certified else "candidate_inclusive"
        for method in METHODS:
            points = [r for r in current if r["score"] == score and r["method"] == method
                      and r["weight_gap_cutoff"] >= 0 and r["recall"] is not None]
            if points:
                ax.step([r["weight_gap_cutoff"] for r in points], [r["recall"] for r in points],
                        where="post", color=COLORS[method], label=NAMES[method], alpha=.85)
                frozen = next((r for r in points if r["chosen_on_training"]), None)
                if frozen:
                    ax.scatter(frozen["weight_gap_cutoff"], frozen["recall"], color=COLORS[method], s=27, zorder=4)
        caption = "Certified" if certified else "Candidate-inclusive"
        ax.set_title(f"{name} · {channel} · {p:.1%}\n{caption}", fontsize=10)
        ax.set_xlabel("Weight gap cutoff")
        ax.set_ylim(-.05, 1.05)
        ax.grid(alpha=.22)
    axes[0, 0].set_ylabel("Fraction of failures captured")
    handles, labels = next((ax.get_legend_handles_labels() for ax in axes[0] if ax.lines), ([], []))
    if handles:
        fig.legend(handles, labels, loc="outside lower center", ncol=4, frameon=False, fontsize=8)
    fig.savefig(output / "selected-cutoff-curves.png", dpi=180)
    plt.close(fig)


def stratum_table(rows, selected, cutoffs):
    lines = [
        "| Code | Channel | Physical p | Decoder | Policy | Shots | Syndrome fail | Logical fail | All fail (95% CI) | Mean sweeps | Certified | Equal-gap precision / recall | Frozen cutoff and precision / recall |",
        "| --- | --- | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |",
    ]
    lookup = {(r["code"], r["channel"], float(r["p"]), r["method"], r["score"], r["population"],
               r["weight_gap_cutoff"]): r for r in cutoffs}
    frozen = {(r["code"], r["channel"], float(r["p"]), r["method"], r["score"], r["population"]): r
              for r in cutoffs if r["chosen_on_training"]}
    for row in rows:
        if row["population"] != selected:
            continue
        score = "certified_only" if row["certified_n"] == row["n"] else "candidate_inclusive"
        key = (row["code"], row["channel"], row["p"], row["method"], score, selected)
        tie = lookup.get((*key, 0), {})
        threshold = frozen.get(key, {})
        cut = threshold.get("weight_gap_cutoff")
        frozen_display = "—" if cut is None else f"{'empty set' if cut < 0 else cut}, {percent(threshold['precision'])} / {percent(threshold['recall'])}"
        rate = percent(row["failure_rate"])
        if row["wilson95_low"] is not None:
            rate += f" [{percent(row['wilson95_low'])}, {percent(row['wilson95_high'])}]"
        lines.append(
            f"| {row['code']} | {row['channel']} | {percent(row['p'])} | {NAMES[row['method']]} | {row['selected_policy']} "
            f"| {row['n']:,} | {row['syndrome_failure']:,} | {row['logical_failure']:,} | {rate} "
            f"| {row['mean_sweeps']:.2f} | {row['certified_n']:,} "
            f"| {percent(tie.get('precision'))} / {percent(tie.get('recall'))} | {frozen_display} |"
        )
    return lines


def write_markdown(output, strata, decoders, paired, curves, certainty, path_trials, paths):
    iid = [r for r in decoders if r["population"] == "iid"]
    certified = [r for r in iid if r["method"] == "bp"]
    n_cases = sum(r["n"] for r in certified)
    n_certified = sum(r["certified_n"] for r in certified)
    challenge = [r for r in decoders if r["population"] == "challenge" and r["method"] == "bp"]
    complete_equal = [r for r in curves if r["population"] == "iid" and r["score"] == "certified_only"
                      and r["n"] == r["total_n"] and r["weight_gap_cutoff"] == 0
                      and r["precision"] is not None and r["recall"] is not None]
    frozen_exact = [r for r in curves if r["population"] == "iid" and r["score"] == "certified_only"
                    and r["n"] == r["total_n"] and r["chosen_on_training"]
                    and 0 < r["tp"] + r["fn"] < r["n"]]
    lines = [
        "# Code-capacity degeneracy channel", "",
        f"The catalogue contains **{n_cases:,} IID shots** and **{sum(r['n'] for r in challenge):,} structured challenges** "
        f"across **{len(strata)} complete strata** on **{len({s['code'] for s in strata})} codes**. "
        f"Top-two representative gaps are certified for **{n_certified:,} IID shots ({percent(n_certified / n_cases)})**.", "",
        "A channel cutoff includes an error when the two leading distinct representatives of its injected logical class "
        "differ by at most the specified log posterior odds. The catalogue preserves the syndrome, logical label and "
        "error coordinates so repeated observations can be joined without merging logically inequivalent errors. "
        "A score from a restricted search is a candidate gap and can differ in either direction from the global gap. "
        "The injected error supplies a class witness to the evaluator. A decoder receives only its observations "
        "and configured prior. For the X-only binary and uniform depolarizing models, respectively, physical "
        "log odds are the weight gap multiplied by $\\log((1-p)/p)$ or $\\log(3(1-p)/p)$. "
        "The cutoff table records both scales. Identity and the lightest nonidentity stabilizer set the "
        "zero-syndrome endpoint within the trivial class. The table divides by that weight for a normalized "
        "cutoff wherever the endpoint is exact. A known stabilizer witness provides a valid upper bound even "
        "where the minimum stabilizer weight remains unresolved.", "",
        "## How closely failures match the channel", "",
    ]
    if complete_equal:
        missed = sum(r["fn"] > 0 for r in complete_equal)
        included = sum(r["fp"] > 0 for r in complete_equal)
        lines += [
            f"Among the **{len(complete_equal)}** fully certified IID decoder strata with defined precision and recall, "
            f"the equal-posterior cutoff missed failures in **{missed}** and included successful shots in **{included}**.",
            "",
        ]
    if frozen_exact:
        count = sum(r["fp"] == 0 and r["fn"] == 0 for r in frozen_exact)
        lines += [f"Among **{len(frozen_exact)}** fully certified IID decoder strata with training-selected cutoffs, "
                  f"**{count}** had zero false positives and zero false negatives on this finite evaluation sample.", ""]
    if complete_equal:
        lines += [
            "| Decoder | Fully certified strata with defined overlap | Median equal-gap precision | Median equal-gap recall |",
            "| --- | ---: | ---: | ---: |",
        ]
        for method in METHODS:
            observations = [r for r in complete_equal if r["method"] == method]
            if observations:
                lines.append(f"| {NAMES[method]} | {len(observations)} "
                             f"| {percent(median(r['precision'] for r in observations))} "
                             f"| {percent(median(r['recall'] for r in observations))} |")
        lines.append("")
    lines += [
        "Precision is the failure fraction inside the channel. Recall is the fraction of failures captured. "
        "The cutoff sweeps include every realized weight gap and an empty-set endpoint. The channel is constant "
        "between adjacent realized gaps. The highlighted operating points maximize Youden's J on training, "
        "with ties resolved toward the smaller cutoff. The report evaluates those frozen cutoffs on new IID draws. "
        "An undefined metric has a zero denominator.", "",
        "Partially certified samples have two analyses. The certified slice describes only that subset, and "
        "the candidate-inclusive analysis describes the search score. The cutoff CSV also gives worst-case "
        "all-shot overlap bounds by assigning every known gap interval wholly inside or outside the cutoff, "
        "then allowing the remaining unresolved statuses to vary. "
        "Compare precision to failure prevalence in the same sample. The certified-only and candidate-inclusive "
        "samples can have different failure prevalence.", "",
        "![Gap-zero overlap plots](gap-zero-overlap.png)", "",
        "![Selected cutoff curves](selected-cutoff-curves.png)", "",
        "## IID decoder and cutoff results", "",
        "Each decoder uses the same physical shots within a stratum. Under depolarizing noise the binary "
        "decoder runs independent CSS sectors with component rate $2p/3$. BP4 uses a joint Pauli prior. "
        "On X-only data its canonical prior uses a $10^{-12}$ floor on Z and Y. Its physical gap is still evaluated "
        "under the X-only channel. Binary work on depolarizing shots sums both sectors, so the sweep column "
        "uses architecture-specific units. The tuned policies minimize failure count on the declared training grid, "
        "then use training sweeps and stable policy label to break ties. Showcased cutoffs use candidate-inclusive "
        "scores where coverage is partial.", "",
        *stratum_table(decoders, "iid", curves), "",
        "## Paired rescues and regressions", "",
        "A rescue changes a failure to success on the same shot. A regression changes a success to failure. "
        "The two-sided exact paired test uses discordant IID outcomes. The table shows exploratory pointwise "
        "p-values across comparisons. It is descriptive across the whole family of comparisons.", "",
        "| Code | Channel | Physical p | Baseline | Contender | Shots | Rescues | Regressions | Net | Exact paired p |",
        "| --- | --- | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    lines.extend(
        f"| {r['code']} | {r['channel']} | {percent(r['p'])} | {NAMES[r['baseline']]} | {NAMES[r['contender']]} "
        f"| {r['n']:,} | {r['rescues']} | {r['regressions']} | {r['net_rescues']:+} | {number(r['exact_p'])} |"
        for r in paired if r["population"] == "iid"
    )
    lines += [
        "", "## Logical class certainty", "",
        "The top-class posterior sums physical representatives over each logical class. A small gap between "
        "representatives can coexist with high total mass on one logical class. The Bayes-risk column averages "
        "$1-\\max_C P(C\\mid s)$ only over complete IID cohorts with exact class masses. For the gap-conditioned "
        "rows the true-class MAP count includes ties and is a separate empirical diagnostic. Syndromes and classes "
        "with a missing exact mass are unavailable for this calculation.", "",
    ]
    if certainty:
        lines += [
            "| Code | Channel | Physical p | Subset | Decoder | Shots | Failures | Syndrome failures | Mean top-class mass | Ground truth in MAP set | Failures when truth in MAP set | Expected Bayes risk |",
            "| --- | --- | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
        lines.extend(
            f"| {r['code']} | {r['channel']} | {percent(r['p'])} | {r['subset']} | {NAMES[r['method']]} "
            f"| {r['n']:,} | {r['failures']} | {r['syndrome_failures']} | {percent(r['mean_top_class_mass'])} "
            f"| {r['true_is_tied_or_unique_map']} | {r['failures_when_true_is_map']} | {percent(r['mean_bayes_risk'])} |"
            for r in certainty if r["population"] == "iid" and r["subset"] in ("all", "gap_zero/top_mass_at_least_0.9")
        )
    else:
        lines.append("These shards contain no complete logical-class posterior masses.")
    lines += [
        "", "## Structured challenges", "",
        "Identity, half-stabilizer, near-half and background-perturbed errors probe the mechanism by construction. "
        "For an odd-weight generator a floor-half split need not have an equal-weight complement. "
        "Their failure fractions describe the selected challenge sets. The underlying population in the IID section "
        "comes from the declared noise channel. Use the CSV to inspect each challenge construction separately.", "",
        *stratum_table(decoders, "challenge", curves), "",
        "## Decoder path posteriors", "",
        "Beam assignments and virtual aSCED parities condition the physical posterior on a *hypothetical* path. "
        "The decoder computes these hypotheses from the observed syndrome. Their selected path is therefore distinct "
        "from a new observation about the injected error. PriorTilt uses transient effective log odds to reweight "
        "the physical posterior into the decoder's tilted model. Comparisons respect the evidence scope recorded "
        "for each path and the underlying support used for normalization. On depolarizing data a CSS-sector tilt "
        "reweights the joint physical distribution using the indicated sector alone. This evaluates an explicit "
        "tilted distribution on the joint support, alongside the sector decoder's own marginal computation. "
        "The aSCED event conditions on the proposed virtual checks even if that path returns a candidate valid "
        "only for the original checks.", "",
    ]
    if path_trials:
        lines += [
            f"The path study covers **{sum(r['n'] for r in path_trials):,} decoder-trials** across the supplied shards. "
            "The trials were sampled by gap and decoder outcome. Rates in the path table apply to that subset. "
            "Events within a traversal are dependent, and the path posterior table describes their observed changes. "
            "Exact-syndrome, exact-planted-class and candidate-list posterior normalizations have different supports.", "",
            "Beam uses the same 10-sweep min-sum root as its unbranched control, then adds at most eight "
            "five-sweep branch units per sector at width two. aSCED compares unsplit BP4 with the same per-path "
            "profile and 20-sweep cap. Its four virtual paths consume extra aggregate work. PriorTilt compares "
            "a 30-sweep per-sector budget with and without prior offsets, using a 10-sweep root and up to four "
            "five-sweep rounds for the tilt. Actual effort can differ due to stopping. These controls test the "
            "interventions at the stated caps. The main BP/Q-BP table uses different kernels or work limits "
            "where the specifications differ.", "",
            "| Code | Channel | p | Method | Subset | Gap and score | Trials | Eventful trials | Syndrome failures | Logical failures | Rescues / regressions vs plain method | Matched control | Matched trials | Rescues / regressions vs matched control |",
            "| --- | --- | ---: | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: |",
        ]
        lines.extend(
            f"| {r['code']} | {r['channel']} | {percent(r['p'])} | {r['method']} | {r['population']} "
            f"| {r['gap']} ({r['score']}) | {r['n']} | {r['eventful_shots']} | {r['syndrome_failure']} "
            f"| {r['logical_failure']} | {r['rescues']} / {r['regressions']} | {r['control'] or '—'} "
            f"| {r['control_n']} | {number(r['control_rescues'])} / {number(r['control_regressions'])} |"
            for r in path_trials
        )
        lines += [
            "", "| Method | Posterior scope | Events | Mean leading probability before → after | Gap increased / decreased | Ties split | New singleton / empty support | Leaders changed / comparable |",
            "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
        groups = defaultdict(Counter)
        for row in paths:
            keys = ("path_events", "gap_widened", "gap_narrowed", "ties_split", "singleton_support_events",
                    "empty_support_events", "leader_reordering_count", "comparable_leaders",
                    "comparable_top_probabilities")
            groups[(row["method"], row["scope"])].update({key: row[key] for key in keys})
            for when in ("original", "conditioned"):
                value = row[f"mean_{when}_leading_probability"]
                if value is not None:
                    groups[(row["method"], row["scope"])][when] += value * row["comparable_top_probabilities"]
        for (method, scope), counts in sorted(groups.items()):
            pre, post = (percent(ratio(counts[s], counts["comparable_top_probabilities"])) for s in ("original", "conditioned"))
            lines.append(
                f"| {method} | {scope} | {counts['path_events']:,} | {pre} → {post} "
                f"| {counts['gap_widened']:,} / {counts['gap_narrowed']:,} | {counts['ties_split']:,} "
                f"| {counts['singleton_support_events']:,} / {counts['empty_support_events']:,} "
                f"| {counts['leader_reordering_count']:,} / {counts['comparable_leaders']:,} |"
            )
        lines += ["", "The [path posterior table](path-summary.csv) retains the breakdown by code, channel, "
                  "rate, method, cohort and posterior scope, including the retained original mass. "
                  "Proposal probability measures the full candidate for aSCED and the proposed binary sector "
                  "projection for beam or PriorTilt. A proposal outside the support has probability zero under "
                  "that path model. "
                  "The full-syndrome, planted-class and list supports correspond respectively to conditioning "
                  "on the syndrome alone, on syndrome and true class, and on membership in the retained list. "
                  "Individual traversals and posterior snapshots remain in their corresponding run strata.", ""]
    else:
        lines += ["No path evidence was present in the supplied shards.", ""]
    lines += [
        "## Syndrome catalogues", "",
        "Each catalogue starts with the smallest reported gaps. Filter on the certified bounds for "
        "an arbitrary cutoff. The logical label disambiguates classes that share a syndrome, and the "
        "physical error, leading representatives and corrections use the local I/X/Z/Y integer labels.", "",
        "| Code | Channel | Physical p | Catalogue | Cutoff evidence | Manifest | Path evidence |",
        "| --- | --- | ---: | --- | --- | --- | --- |",
    ]
    for item in strata:
        root = item["path"]
        catalogue = report_link(root / "syndromes.csv.gz", output)
        cutoffs = report_link(root / "thresholds.csv.gz", output)
        manifest = report_link(root / "manifest.json", output)
        paths_file = root / "path_posteriors.jsonl.gz"
        path_evidence = f"[Events]({report_link(paths_file, output)})" if paths_file.exists() else "—"
        lines.append(f"| {item['code']} | {item['channel']} | {percent(item['p'])} "
                     f"| [Cases]({catalogue}) | [Curve]({cutoffs}) | [Settings]({manifest}) | {path_evidence} |")
    lines.append("")
    lines += ["## Analysis files", "",
              "- [Decoder rates, uncertainty and tuning choices](decoder-summary.csv)",
              "- [Paired outcome comparisons](paired-summary.csv)",
              "- [All realized cutoffs and confusion counts](cutoff-summary.csv)",
              "- [Average precision and certification coverage](ranking-summary.csv)",
              "- [Gap distributions](gap-distribution.csv)",
              "- [Source and run identities](summary.json)"]
    if certainty:
        lines.append("- [Exact logical posterior summaries](posterior-certainty.csv)")
    if path_trials:
        lines.append("- [Paired outcome and path activation summaries](path-trial-summary.csv)")
    if paths:
        lines.extend(["- [Decoder path posterior summaries](path-summary.csv)",
                      "- [Individual path-event probabilities](path-event-probabilities.csv.gz)"])
    lines += [
        "", "## Algorithm references", "",
        "- Split beliefs and logical-class decoding. [Poulin and Chung](https://arxiv.org/abs/0801.1241)",
        "- Symmetric stabilizer trapping sets. [Raveendran and Vasić](https://arxiv.org/abs/2012.15297)",
        "- Beam-decoder architecture. [Ye et al.](https://arxiv.org/abs/2512.07057)",
        "- Augmented check construction and virtual syndrome paths. [Wursthorn et al.](https://arxiv.org/abs/2605.06547)",
        "- Transient prior perturbations. [PriorTilt](https://arxiv.org/abs/2611.13373)",
    ]
    (output / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs", type=Path, nargs="+", help="Campaign roots containing run.json")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--path-run", action="append", type=Path, default=[],
                        help="Additional campaign root to analyze only for selected decoder paths")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    strata, run_records = resolve_strata(args.runs)
    path_strata, path_run_records = resolve_strata(args.path_run) if args.path_run else ([], [])
    decoders, paired, curves, distributions, certainty, path_trials, paths = [], [], [], [], [], [], []
    events = []
    for stratum in strata:
        rate_rows, paired_rows, weight_rows = decoder_records(stratum)
        decoders.extend(rate_rows)
        paired.extend(paired_rows)
        distributions.extend(weight_rows)
        certainty.extend(certainty_records(stratum))
        cases = {name: population_cases(stratum["cases"], name) for name in ("iid", "challenge")}
        curves.extend(cutoff_row(row, cases[row["population"]]) for row in stratum["thresholds"])
    seen_path_keys = set()
    for stratum in [*strata, *path_strata]:
        path_trial_rows, path_summary_rows, path_event_rows = path_records(stratum)
        if path_trial_rows:
            key = stratum["code"], stratum["channel"], stratum["p"]
            if key in seen_path_keys:
                raise ValueError(f"duplicate path cohort {key}")
            seen_path_keys.add(key)
            path_trials.extend(path_trial_rows)
            paths.extend(path_summary_rows)
            events.extend(path_event_rows)
    by_method = defaultdict(list)
    for row in curves:
        by_method[tuple(row[key] for key in ("code", "channel", "p", "population", "method", "score"))].append(row)
    rankings = []
    for identity, curve in by_method.items():
        keys = ("code", "channel", "p", "population", "method", "score")
        first = curve[0]
        rankings.append({
            **dict(zip(keys, identity, strict=True)),
            "scored_n": first["n"], "total_n": first["total_n"],
            "failure_prevalence": first["failure_prevalence"],
            "average_precision": average_precision(curve),
        })
    for filename, rows in (
        ("decoder-summary.csv", decoders), ("paired-summary.csv", paired),
        ("cutoff-summary.csv", curves), ("ranking-summary.csv", rankings),
        ("gap-distribution.csv", distributions), ("posterior-certainty.csv", certainty),
        ("path-trial-summary.csv", path_trials), ("path-summary.csv", paths),
    ):
        csv_table(args.output / filename, rows)
    event_csv(args.output / "path-event-probabilities.csv.gz", events)
    report_snapshot = {
        "runs": run_records, "path_source_runs": path_run_records, "strata": [
            {"path": str(item["path"]), "code": item["code"], "channel": item["channel"], "p": item["p"],
             "code_record": item["code_record"], "manifest": item["manifest"]} for item in strata
        ], "decoder_rows": len(decoders), "cutoff_rows": len(curves), "path_groups": len(paths),
    }
    (args.output / "summary.json").write_text(json.dumps(report_snapshot, indent=2, allow_nan=False) + "\n",
                                              encoding="utf-8")
    overview_figure(curves, args.output)
    curve_figure(curves, args.output)
    write_markdown(args.output, strata, decoders, paired, curves, certainty, path_trials, paths)
    print(args.output / "REPORT.md")


if __name__ == "__main__":
    main()
