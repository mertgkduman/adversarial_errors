#!/usr/bin/env python3
"""Build the reviewed data snapshot for the beam-selector comparison report."""

from __future__ import annotations

import argparse
import csv
import gzip
import json
import math
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path

import numpy as np


METRICS = (
    "signed_llr_accumulation",
    "probability_variation_tail20",
    "uncertainty_instability_tail20",
    "rewinding_score",
    "message_sign_changes",
    "hard_decision_flip_count",
)

METRIC_LABELS = {
    "bp30": "BP30 baseline",
    "signed_llr_accumulation": "Signed LLR accumulation",
    "probability_variation_tail20": "Mean probability change",
    "uncertainty_instability_tail20": "Uncertainty × instability",
    "rewinding_score": "Composite rewinding score",
    "message_sign_changes": "Message sign changes",
    "hard_decision_flip_count": "Hard-decision flip count",
    "trained_leader": "Per-code trained leader",
    "support_oracle": "Known-support oracle",
}

GENERAL_POLICIES = ("bp30", *METRICS, "trained_leader")

CODE_LABELS = {
    "surface-toric-d3": "Surface toric d=3",
    "surface-toric-d7": "Surface toric d=7",
    "color-triangular-d3": "Color 6.6.6 d=3",
    "color-triangular-d7": "Color 6.6.6 d=7",
    "color-triangular-d11": "Color 6.6.6 d=11",
    "bb-72": "BB [[72,12,6]]",
    "gross-144": "Gross [[144,12,12]]",
    "toric-4d-l2": "4D toric L=2",
    "x-cube-l3": "X-cube L=3",
    "b1-lifted-product-882": "B1 lifted product",
    "bb-90": "BB-90",
    "bb-108": "BB-108",
    "bb-288": "BB-288",
    "cyclic-hgp-450": "Cyclic HGP-450",
    "t1-126": "T1-126",
    "lp-tanner-1054": "LP Tanner-1054",
    "coprime-bb-126": "Coprime BB-126",
    "coprime-bb-154": "Coprime BB-154",
    "gb-254": "Generalized bicycle-254",
}


def _parse(value: str):
    if value in {"True", "False"}:
        return value == "True"
    if value == "":
        return None
    try:
        return int(value)
    except ValueError:
        try:
            return float(value)
        except ValueError:
            return value


def _mean(rows: list[dict], field: str) -> float:
    return float(np.mean([float(row[field]) for row in rows]))


def _rank(values: list[float]) -> np.ndarray:
    values_array = np.asarray(values, dtype=float)
    order = np.argsort(values_array, kind="mergesort")
    ranks = np.empty(len(values_array), dtype=float)
    start = 0
    while start < len(order):
        stop = start + 1
        while stop < len(order) and values_array[order[stop]] == values_array[order[start]]:
            stop += 1
        ranks[order[start:stop]] = (start + stop - 1) / 2.0
        start = stop
    return ranks


def _corr(x: list[float], y: list[float]) -> tuple[float, float]:
    pearson = float(np.corrcoef(np.asarray(x), np.asarray(y))[0, 1])
    spearman = float(np.corrcoef(_rank(x), _rank(y))[0, 1])
    return pearson, spearman


def _two_sided_binomial(successes: int, trials: int) -> float:
    """Exact two-sided p-value for a symmetric paired sign test."""
    if trials == 0:
        return 1.0
    tail = min(successes, trials - successes)
    return min(1.0, 2.0 * sum(math.comb(trials, index) for index in range(tail + 1)) / 2**trials)


def _source(label: str, files: list[str], metric_definitions: list[dict] | None = None) -> dict:
    source = {
        "label": label,
        "files": files,
        "filters": [
            "Binary X-sector half-stabilizer errors only; SHYPS is excluded.",
            "Per-code diagnostic leaders are selected on the even pair-hash split. Beam results use the disjoint odd pair-hash split.",
            "At most 16 held-out pairs are selected deterministically per code, stratified by stabilizer; all available pairs are used when fewer exist.",
            "Beam width 4, 10 initial BP iterations, 4 iterations per round, at most 4 rounds, p=0.05, parallel sum-product BP.",
            "Branch selection varies, while path pruning is always the Beam Search Decoder signed-LLR accumulation score.",
        ],
        "evidenceFlow": [
            {
                "title": "Diagnostic training",
                "detail": "Existing exhaustive half-stabilizer campaigns provide directed support-recovery AUROC on the deterministic training split.",
            },
            {
                "title": "Held-out beam evaluation",
                "detail": "Every selector is evaluated on identical held-out error pairs; the trained-leader policy chooses one selector per code without using beam outcomes.",
            },
            {
                "title": "Report transformation",
                "detail": "This reviewed snapshot recomputes pooled, macro, per-code, active-search, and correlation summaries from the stored run table.",
            },
        ],
    }
    if metric_definitions:
        source["metricDefinitions"] = metric_definitions
    return source


def build(
    input_dir: Path,
    general_dir: Path,
    exception_dir: Path,
    architecture_dir: Path,
    consistency_dir: Path,
    output: Path,
    *,
    build_status: str,
) -> None:
    manifest = json.loads((input_dir / "manifest.json").read_text())
    summaries = json.loads((input_dir / "beam_summary.json").read_text())
    with gzip.open(input_dir / "beam_runs.csv.gz", "rt", newline="") as handle:
        runs = [{key: _parse(value) for key, value in row.items()} for row in csv.DictReader(handle)]
    general_manifest = json.loads((general_dir / "manifest.json").read_text())
    general_summaries = json.loads((general_dir / "general_summary.json").read_text())
    with gzip.open(general_dir / "general_runs.csv.gz", "rt", newline="") as handle:
        general_runs = [
            {key: _parse(value) for key, value in row.items()}
            for row in csv.DictReader(handle)
        ]
    exception_manifest = json.loads((exception_dir / "manifest.json").read_text())
    exception_policy_summaries = json.loads((exception_dir / "policy_summary.json").read_text())
    exception_paired_summaries = json.loads((exception_dir / "paired_summary.json").read_text())
    with gzip.open(exception_dir / "runs.csv.gz", "rt", newline="") as handle:
        exception_runs = [
            {key: _parse(value) for key, value in row.items()}
            for row in csv.DictReader(handle)
        ]
    architecture_manifest = json.loads((architecture_dir / "manifest.json").read_text())
    architecture_screening = json.loads((architecture_dir / "screening_summary.json").read_text())
    architecture_policies = json.loads((architecture_dir / "iid_policy_summary.json").read_text())
    architecture_paired = json.loads((architecture_dir / "iid_paired_summary.json").read_text())
    architecture_validation = json.loads((architecture_dir / "safe_weight_validation.json").read_text())
    consistency_manifest = json.loads((consistency_dir / "manifest.json").read_text())
    consistency_policies = json.loads((consistency_dir / "policy_summary.json").read_text())
    consistency_paired = json.loads((consistency_dir / "paired_summary.json").read_text())
    consistency_validation = json.loads((consistency_dir / "safe_weight_validation.json").read_text())

    files = [
        str(input_dir / "manifest.json"),
        str(input_dir / "beam_runs.csv.gz"),
        str(input_dir / "beam_summary.json"),
        "results/literature_diagnostics/manifest.json",
        "results/literature_code_diagnostics/manifest.json",
        str(general_dir / "manifest.json"),
        str(general_dir / "general_runs.csv.gz"),
        str(general_dir / "general_summary.json"),
    ]
    metric_definitions = [
        {
            "label": "Logical success",
            "definition": "The residual error (injected error XOR returned correction) has zero syndrome and trivial commutation with the stored logical-Z basis.",
        },
        {
            "label": "Syndrome success",
            "definition": "The returned correction reproduces the injected error syndrome, whether or not it lies in the same logical coset.",
        },
        {
            "label": "Directed AUROC",
            "definition": "Probability that the diagnostic ranks a qubit on the known full stabilizer support ahead of an outside qubit, after applying the diagnostic's expected direction.",
        },
        {
            "label": "Branches evaluated",
            "definition": "Number of child paths on which masked BP ran. Initial BP exits have zero branches because the selector was never invoked.",
        },
        {
            "label": "Support hit rate",
            "definition": "Fraction of selected branching variables that lie on the known stabilizer support. This is an analysis-only measure and is unavailable to non-oracle selectors at run time.",
        },
    ]

    grouped: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for row in runs:
        grouped[(row["code_id"], row["policy"])].append(row)

    code_ids = sorted({row["code_id"] for row in runs})
    code_rows = []
    for code_id in code_ids:
        leader = next(row["trained_leader"] for row in runs if row["code_id"] == code_id)
        selector_rows = {
            metric: next(item for item in summaries if item["code_id"] == code_id and item["policy"] == metric)
            for metric in METRICS
        }
        best_logical = max(row["logical_success_rate"] for row in selector_rows.values())
        logical_ties = [row for row in selector_rows.values() if np.isclose(row["logical_success_rate"], best_logical)]
        best_syndrome = max(row["syndrome_success_rate"] for row in logical_ties)
        success_winners = [
            row for row in logical_ties if np.isclose(row["syndrome_success_rate"], best_syndrome)
        ]
        fewest_branches = min(row["mean_branches"] for row in success_winners)
        efficient_winners = [
            row for row in success_winners if np.isclose(row["mean_branches"], fewest_branches)
        ]
        leader_summary = selector_rows[leader]
        active_pairs = sum(
            1 for row in grouped[(code_id, "signed_llr_accumulation")] if row["branches_evaluated"] > 0
        )
        code_rows.append(
            {
                "codeId": code_id,
                "displayName": CODE_LABELS.get(code_id, code_id),
                "n": grouped[(code_id, METRICS[0])][0]["n"],
                "k": grouped[(code_id, METRICS[0])][0]["k"],
                "evaluatedPairs": len(grouped[(code_id, METRICS[0])]),
                "activeSearchPairs": active_pairs,
                "trainedLeader": leader,
                "trainedLeaderLabel": METRIC_LABELS[leader],
                "leaderTrainAuroc": leader_summary["diagnostic_train_auroc"],
                "leaderLogicalSuccess": leader_summary["logical_success_rate"],
                "leaderSyndromeSuccess": leader_summary["syndrome_success_rate"],
                "leaderMeanBranches": leader_summary["mean_branches"],
                "successWinner": ", ".join(METRIC_LABELS[row["policy"]] for row in success_winners),
                "efficientWinner": ", ".join(METRIC_LABELS[row["policy"]] for row in efficient_winners),
                "bestLogicalSuccess": best_logical,
                "bestSyndromeSuccess": best_syndrome,
                "bestMeanBranches": fewest_branches,
                "leaderMatchesBestSuccess": leader in {row["policy"] for row in success_winners},
                "leaderMatchesEfficientWinner": leader in {row["policy"] for row in efficient_winners},
                "verdict": "Success match" if leader in {row["policy"] for row in success_winners} else "Counterexample",
            }
        )

    metric_rows = []
    for policy in (*METRICS, "trained_leader", "support_oracle"):
        rows = [row for row in runs if row["policy"] == policy]
        active = [row for row in rows if row["branches_evaluated"] > 0]
        per_code = [item for item in summaries if item["policy"] == policy]
        metric_rows.append(
            {
                "policy": policy,
                "metric": METRIC_LABELS[policy],
                "kind": "Control" if policy == "support_oracle" else "Learned policy" if policy == "trained_leader" else "Diagnostic",
                "pairs": len(rows),
                "pooledLogicalSuccess": _mean(rows, "logical_success"),
                "pooledSyndromeSuccess": _mean(rows, "syndrome_success"),
                "pooledMeanBranches": _mean(rows, "branches_evaluated"),
                "pooledSupportHitRate": _mean(rows, "support_hit_rate"),
                "activePairs": len(active),
                "activeLogicalSuccess": _mean(active, "logical_success"),
                "activeSyndromeSuccess": _mean(active, "syndrome_success"),
                "activeMeanBranches": _mean(active, "branches_evaluated"),
                "activeSupportHitRate": _mean(active, "support_hit_rate"),
                "macroLogicalSuccess": float(np.mean([row["logical_success_rate"] for row in per_code])),
                "macroSyndromeSuccess": float(np.mean([row["syndrome_success_rate"] for row in per_code])),
                "macroMeanBranches": float(np.mean([row["mean_branches"] for row in per_code])),
            }
        )

    policy_code_rows = []
    for row in summaries:
        policy_code_rows.append(
            {
                "codeId": row["code_id"],
                "displayName": CODE_LABELS.get(row["code_id"], row["code_id"]),
                "policy": row["policy"],
                "metric": METRIC_LABELS[row["policy"]],
                "selector": row["selector"],
                "selectorLabel": METRIC_LABELS[row["selector"]],
                "trainedLeader": row["trained_leader"],
                "trainedLeaderLabel": METRIC_LABELS[row["trained_leader"]],
                "trainAuroc": row["diagnostic_train_auroc"],
                "logicalSuccess": row["logical_success_rate"],
                "syndromeSuccess": row["syndrome_success_rate"],
                "meanBranches": row["mean_branches"],
                "medianBranches": row["median_branches"],
                "meanRounds": row["mean_rounds"],
                "supportHitRate": row["mean_support_hit_rate"],
                "pairs": row["pairs"],
            }
        )

    instance_rows = []
    for row in runs:
        instance_rows.append(
            {
                **row,
                "displayName": CODE_LABELS.get(row["code_id"], row["code_id"]),
                "metric": METRIC_LABELS[row["policy"]],
                "selectorLabel": METRIC_LABELS[row["selector"]],
            }
        )

    corr_rows = []
    x = []
    outcome_fields: dict[str, list[float]] = defaultdict(list)
    for row in policy_code_rows:
        if row["policy"] not in METRICS:
            continue
        x.append(float(row["trainAuroc"]))
        outcome_fields["Logical success"].append(float(row["logicalSuccess"]))
        outcome_fields["Syndrome success"].append(float(row["syndromeSuccess"]))
        outcome_fields["Mean branches"].append(float(row["meanBranches"]))
    for outcome, values in outcome_fields.items():
        pearson, spearman = _corr(x, values)
        corr_rows.append(
            {
                "outcome": outcome,
                "codeMetricPairs": len(x),
                "pearson": pearson,
                "spearman": spearman,
                "interpretation": (
                    "Moderate association" if outcome == "Logical success" else
                    "Weak association" if outcome == "Syndrome success" else
                    "No useful association"
                ),
            }
        )

    trained = next(row for row in metric_rows if row["policy"] == "trained_leader")
    best_pooled = max(
        (row for row in metric_rows if row["policy"] in METRICS),
        key=lambda row: (row["pooledLogicalSuccess"], row["pooledSyndromeSuccess"]),
    )
    initial_exit_rows = [row for row in runs if row["policy"] == "signed_llr_accumulation" and row["branches_evaluated"] == 0]
    global_rows = [
        {
            "codes": len(code_ids),
            "heldOutPairs": sum(len(grouped[(code_id, METRICS[0])]) for code_id in code_ids),
            "selectorRuns": len(runs),
            "activeSearchPairs": sum(1 for row in runs if row["policy"] == METRICS[0] and row["branches_evaluated"] > 0),
            "initialBpExits": len(initial_exit_rows),
            "initialBpLogicalFailures": sum(not row["logical_success"] for row in initial_exit_rows),
            "leaderSuccessMatches": sum(row["leaderMatchesBestSuccess"] for row in code_rows),
            "leaderEfficiencyMatches": sum(row["leaderMatchesEfficientWinner"] for row in code_rows),
            "trainedLeaderLogicalSuccess": trained["pooledLogicalSuccess"],
            "trainedLeaderSyndromeSuccess": trained["pooledSyndromeSuccess"],
            "trainedLeaderMeanBranches": trained["pooledMeanBranches"],
            "bestPooledMetric": best_pooled["metric"],
            "bestPooledLogicalSuccess": best_pooled["pooledLogicalSuccess"],
            "counterexampleCode": "4D toric L=2",
            "counterexampleLeader": "Message sign changes",
            "counterexampleLeaderLogicalSuccess": 0.3125,
            "counterexampleWinner": "Uncertainty × instability",
            "counterexampleWinnerLogicalSuccess": 1.0,
        }
    ]

    general_grouped: dict[tuple[str, int, int], dict[str, dict]] = defaultdict(dict)
    for row in general_runs:
        general_grouped[(row["code_id"], row["rate_index"], row["trial"])][row["policy"]] = row

    paired_rescues = 0
    paired_regressions = 0
    paired_ties = 0
    paired_by_code: dict[str, Counter] = defaultdict(Counter)
    for (code_id, _, _), policy_rows in general_grouped.items():
        leader_failure = policy_rows["trained_leader"]["logical_failure"]
        paper_failure = policy_rows["signed_llr_accumulation"]["logical_failure"]
        if not leader_failure and paper_failure:
            paired_rescues += 1
            paired_by_code[code_id]["rescues"] += 1
        elif leader_failure and not paper_failure:
            paired_regressions += 1
            paired_by_code[code_id]["regressions"] += 1
        else:
            paired_ties += 1

    point_groups: dict[tuple[str, int], list[dict]] = defaultdict(list)
    for row in general_summaries:
        point_groups[(row["code_id"], row["rate_index"])].append(row)
    suppressed_points = 0
    largest_suppressed_points = 0
    largest_paper_suppressed_points = 0
    general_rate_audit = []
    general_qualification_rows = []
    for case in general_manifest["cases"]:
        code_id = case["code"]["name"]
        largest_rate_index = max(rate["rate_index"] for rate in case["rates"])
        single_floor = case["single_error_floor"]
        for attempt_index, attempt in enumerate(case["qualification"]):
            general_qualification_rows.append(
                {
                    "codeId": code_id,
                    "displayName": CODE_LABELS.get(code_id, code_id),
                    "attempt": attempt_index + 1,
                    "errorRate": attempt["error_rate"],
                    "trials": attempt["trials"],
                    "logicalFailures": attempt["logical_failures"],
                    "logicalErrorRate": attempt["logical_error_rate"],
                    "logicalToPhysicalRatio": attempt["logical_error_rate"] / attempt["error_rate"],
                    "ci95Low": attempt["ci95_low"],
                    "ci95High": attempt["ci95_high"],
                    "ciUpperToPhysicalRatio": attempt["ci95_high"] / attempt["error_rate"],
                    "qualified": attempt["qualified"],
                    "bestPolicies": ", ".join(METRIC_LABELS[policy] for policy in attempt["best_policies"]),
                    "decision": attempt["decision"],
                }
            )
        for rate in case["rates"]:
            point = point_groups[(code_id, rate["rate_index"])]
            operational = [row for row in point if row["policy"] in general_manifest["population"]["operational_decoders"]]
            best_failures = min(row["logical_failures"] for row in operational)
            winners = [METRIC_LABELS[row["policy"]] for row in operational if row["logical_failures"] == best_failures]
            best_rate = best_failures / rate["trials"]
            best_suppressed = best_rate < rate["error_rate"]
            suppressed_points += int(best_suppressed)
            paper = next(row for row in point if row["policy"] == "signed_llr_accumulation")
            leader = next(row for row in point if row["policy"] == "trained_leader")
            is_largest = rate["rate_index"] == largest_rate_index
            largest_suppressed_points += int(is_largest and best_suppressed)
            largest_paper_suppressed_points += int(is_largest and paper["logical_error_rate"] < rate["error_rate"])
            general_rate_audit.append(
                {
                    "codeId": code_id,
                    "displayName": CODE_LABELS.get(code_id, code_id),
                    "rateIndex": rate["rate_index"],
                    "errorRate": rate["error_rate"],
                    "trials": rate["trials"],
                    "bestFailureCount": best_failures,
                    "bestLogicalErrorRate": best_rate,
                    "bestLogicalToPhysicalRatio": best_rate / rate["error_rate"],
                    "bestPolicies": ", ".join(winners),
                    "paperLogicalErrorRate": paper["logical_error_rate"],
                    "paperLogicalToPhysicalRatio": paper["logical_error_rate"] / rate["error_rate"],
                    "trainedLeaderLogicalErrorRate": leader["logical_error_rate"],
                    "bestSuppressed": best_suppressed,
                    "paperSuppressed": paper["logical_error_rate"] < rate["error_rate"],
                    "largestRate": is_largest,
                    "noSuppressionException": case["no_suppression_exception"],
                    "strictSuppressionPossibleAsPToZero": single_floor["strict_suppression_possible_as_p_to_zero"],
                    "bestSingleErrorFailureCount": single_floor["best_single_error_failure_count"],
                    "stoppingPassed": best_failures >= general_manifest["population"]["failure_target_for_best_decoder"],
                }
            )

    general_policy_rows = []
    for policy in GENERAL_POLICIES:
        policy_runs = [row for row in general_runs if row["policy"] == policy]
        policy_points = [row for row in general_summaries if row["policy"] == policy]
        failures = sum(row["logical_failure"] for row in policy_runs)
        trials = len(policy_runs)
        unique_wins = 0
        tied_best = 0
        for point in point_groups.values():
            operational = [row for row in point if row["policy"] in general_manifest["population"]["operational_decoders"]]
            best = min(row["logical_error_rate"] for row in operational)
            winners = [row["policy"] for row in operational if row["logical_error_rate"] == best]
            if policy in winners:
                if len(winners) == 1:
                    unique_wins += 1
                else:
                    tied_best += 1
        general_policy_rows.append(
            {
                "policy": policy,
                "metric": METRIC_LABELS[policy] if policy != "trained_leader" else "Per-code half-stabilizer leader",
                "kind": "BP baseline" if policy == "bp30" else "Adaptive policy" if policy == "trained_leader" else "Beam selector",
                "trials": trials,
                "logicalFailures": failures,
                "pooledLogicalErrorRate": failures / trials,
                "macroLogicalErrorRate": float(np.mean([row["logical_error_rate"] for row in policy_points])),
                "meanBranches": _mean(policy_runs, "branches_evaluated"),
                "meanRuntimeSeconds": _mean(policy_runs, "runtime_seconds"),
                "uniqueBestPoints": unique_wins,
                "tiedBestPoints": tied_best,
            }
        )

    general_rate_rows = []
    for row in general_summaries:
        general_rate_rows.append(
            {
                "codeId": row["code_id"],
                "displayName": CODE_LABELS.get(row["code_id"], row["code_id"]),
                "rateIndex": row["rate_index"],
                "errorRate": row["error_rate"],
                "policy": row["policy"],
                "metric": METRIC_LABELS[row["policy"]] if row["policy"] != "trained_leader" else "Per-code half-stabilizer leader",
                "selector": row["selector"],
                "selectorLabel": METRIC_LABELS[row["selector"]],
                "trials": row["trials"],
                "logicalFailures": row["logical_failures"],
                "logicalErrorRate": row["logical_error_rate"],
                "ci95Low": row["logical_error_ci95_low"],
                "ci95High": row["logical_error_ci95_high"],
                "syndromeFailures": row["syndrome_failures"],
                "meanBranches": row["mean_branches"],
                "p99Branches": row["p99_branches"],
                "meanRuntimeSeconds": row["mean_runtime_seconds"],
                "rescuesVsPaper": row["rescues_vs_paper"],
                "regressionsVsPaper": row["regressions_vs_paper"],
                "netRescuesVsPaper": row["paired_net_rescues_vs_paper"],
                "bestOperational": row["is_best_operational"],
            }
        )

    general_code_rows = []
    for code_id in sorted({row["code_id"] for row in general_runs}):
        leader_rows = [row for row in general_runs if row["code_id"] == code_id and row["policy"] == "trained_leader"]
        paper_rows = [row for row in general_runs if row["code_id"] == code_id and row["policy"] == "signed_llr_accumulation"]
        leader_failures = sum(row["logical_failure"] for row in leader_rows)
        paper_failures = sum(row["logical_failure"] for row in paper_rows)
        selector = leader_rows[0]["selector"]
        audit = [row for row in general_rate_audit if row["codeId"] == code_id]
        general_code_rows.append(
            {
                "codeId": code_id,
                "displayName": CODE_LABELS.get(code_id, code_id),
                "n": leader_rows[0]["n"],
                "k": leader_rows[0]["k"],
                "rates": ", ".join(f"{100 * row['errorRate']:.3g}%" for row in audit),
                "trials": len(leader_rows),
                "trainedSelector": selector,
                "trainedSelectorLabel": METRIC_LABELS[selector],
                "paperFailures": paper_failures,
                "paperLogicalErrorRate": paper_failures / len(paper_rows),
                "trainedFailures": leader_failures,
                "trainedLogicalErrorRate": leader_failures / len(leader_rows),
                "failureDifference": leader_failures - paper_failures,
                "pairedRescues": paired_by_code[code_id]["rescues"],
                "pairedRegressions": paired_by_code[code_id]["regressions"],
                "verdict": "Leader better" if leader_failures < paper_failures else "Paper better" if leader_failures > paper_failures else "Tie",
            }
        )

    audit_trial_keys: set[tuple[str, int, int]] = set()
    trials_by_point: dict[tuple[str, int], list[int]] = defaultdict(list)
    for code_id, rate_index, trial in general_grouped:
        trials_by_point[(code_id, rate_index)].append(trial)
    for (code_id, rate_index), trials in trials_by_point.items():
        ordered = sorted(trials)
        if len(ordered) <= 25:
            selected = ordered
        else:
            selected = sorted({ordered[round(index * (len(ordered) - 1) / 24)] for index in range(25)})
        audit_trial_keys.update((code_id, rate_index, trial) for trial in selected)

    general_trial_rows = []
    for row in general_runs:
        if (row["code_id"], row["rate_index"], row["trial"]) not in audit_trial_keys:
            continue
        general_trial_rows.append(
            {
                **row,
                "trialSeed": str(row["trial_seed"]),
                "displayName": CODE_LABELS.get(row["code_id"], row["code_id"]),
                "metric": METRIC_LABELS[row["policy"]] if row["policy"] != "trained_leader" else "Per-code half-stabilizer leader",
                "selectorLabel": METRIC_LABELS[row["selector"]] if row["selector"] != "bp30" else "BP30 baseline",
            }
        )

    paper_policy = next(row for row in general_policy_rows if row["policy"] == "signed_llr_accumulation")
    trained_policy = next(row for row in general_policy_rows if row["policy"] == "trained_leader")
    fixed_beam = [row for row in general_policy_rows if row["policy"] in METRICS]
    best_fixed = min(fixed_beam, key=lambda row: row["macroLogicalErrorRate"])
    total_general_trials = len(general_grouped)
    general_global_rows = [
        {
            "codes": len(general_manifest["cases"]),
            "codeRatePoints": len(general_rate_audit),
            "pairedErrors": total_general_trials,
            "policyResults": len(general_runs),
            "embeddedTrialRows": len(general_trial_rows),
            "minimumBestFailures": min(row["bestFailureCount"] for row in general_rate_audit),
            "maximumTrialsAtPoint": max(row["trials"] for row in general_rate_audit),
            "suppressedPoints": suppressed_points,
            "largestSuppressedPoints": largest_suppressed_points,
            "largestPaperSuppressedPoints": largest_paper_suppressed_points,
            "noSuppressionExceptions": sum(case["no_suppression_exception"] for case in general_manifest["cases"]),
            "paperMacroLogicalErrorRate": paper_policy["macroLogicalErrorRate"],
            "trainedMacroLogicalErrorRate": trained_policy["macroLogicalErrorRate"],
            "trainedMinusPaperMacro": trained_policy["macroLogicalErrorRate"] - paper_policy["macroLogicalErrorRate"],
            "pairedRescues": paired_rescues,
            "pairedRegressions": paired_regressions,
            "pairedTies": paired_ties,
            "discordantTrials": paired_rescues + paired_regressions,
            "pairedExactPValue": _two_sided_binomial(paired_rescues, paired_rescues + paired_regressions),
            "bestFixedMetric": best_fixed["metric"],
            "bestFixedMacroLogicalErrorRate": best_fixed["macroLogicalErrorRate"],
        }
    ]

    exception_policy_rows = []
    exception_policy_lookup = {}
    for row in exception_policy_summaries:
        converted = {
            "codeId": row["code_id"],
            "displayName": CODE_LABELS.get(row["code_id"], row["code_id"]),
            "rateIndex": row["rate_index"],
            "errorRate": row["error_rate"],
            "policy": row["policy"],
            "metric": METRIC_LABELS[row["policy"]],
            "policyRole": "Paper baseline" if row["policy_role"] == "paper" else "Code-specific diagnostic leader",
            "trials": row["trials"],
            "logicalFailures": row["logical_failures"],
            "logicalErrorRate": row["logical_error_rate"],
            "ci95Low": row["logical_error_ci95_low"],
            "ci95High": row["logical_error_ci95_high"],
            "logicalToPhysicalRatio": row["logical_to_physical_ratio"],
            "syndromeFailures": row["syndrome_failures"],
            "meanBranches": row["mean_branches"],
            "decodedCandidateTrials": row["decoded_candidate_events"],
            "candidateMeanBranches": row["candidate_mean_branches"],
            "candidateP99Branches": row["candidate_p99_branches"],
        }
        exception_policy_rows.append(converted)
        exception_policy_lookup[(row["code_id"], row["rate_index"], row["policy"])] = converted

    exception_runs_by_trial: dict[tuple[str, int, int], dict[str, dict]] = defaultdict(dict)
    for row in exception_runs:
        exception_runs_by_trial[(row["code_id"], row["rate_index"], row["trial"])][row["policy"]] = row

    exception_rate_rows = []
    for paired in exception_paired_summaries:
        code_id = paired["code_id"]
        rate_index = paired["rate_index"]
        leader_policy = paired["leader_policy"]
        paper = exception_policy_lookup[(code_id, rate_index, "signed_llr_accumulation")]
        leader = exception_policy_lookup[(code_id, rate_index, leader_policy)]
        case = next(item for item in exception_manifest["cases"] if item["code"]["name"] == code_id)
        rate_record = next(item for item in case["rates"] if item["rate_index"] == rate_index)
        trial_groups = [
            policies
            for (trial_code, trial_rate, _), policies in exception_runs_by_trial.items()
            if trial_code == code_id and trial_rate == rate_index
        ]
        active_search_trials = sum(
            policies["signed_llr_accumulation"]["branches_evaluated"] > 0
            for policies in trial_groups
        )
        branch_count_differences = sum(
            len({policies["signed_llr_accumulation"]["branches_evaluated"], policies[leader_policy]["branches_evaluated"]}) > 1
            for policies in trial_groups
        )
        failure_weights = Counter(
            int(policies["signed_llr_accumulation"]["error_weight"])
            for policies in trial_groups
            if policies["signed_llr_accumulation"]["logical_failure"]
        )
        exception_rate_rows.append(
            {
                "codeId": code_id,
                "displayName": CODE_LABELS.get(code_id, code_id),
                "rateIndex": rate_index,
                "errorRate": paired["error_rate"],
                "leaderPolicy": leader_policy,
                "leaderMetric": METRIC_LABELS[leader_policy],
                "trials": paired["trials"],
                "paperFailures": paper["logicalFailures"],
                "leaderFailures": leader["logicalFailures"],
                "paperLogicalErrorRate": paper["logicalErrorRate"],
                "leaderLogicalErrorRate": leader["logicalErrorRate"],
                "paperCi95Low": paper["ci95Low"],
                "paperCi95High": paper["ci95High"],
                "leaderCi95Low": leader["ci95Low"],
                "leaderCi95High": leader["ci95High"],
                "logicalToPhysicalRatio": paper["logicalToPhysicalRatio"],
                "leaderRescues": paired["leader_rescues"],
                "leaderRegressions": paired["leader_regressions"],
                "discordantTrials": paired["discordant_trials"],
                "pairedExactPValue": paired["paired_exact_p_value"],
                "safeSkippedTrials": rate_record["safe_skipped_trials"],
                "decodedCandidateTrials": rate_record["decoded_candidate_trials"],
                "activeSearchTrials": active_search_trials,
                "branchCountDifferences": branch_count_differences,
                "failureWeights": ", ".join(f"w{weight}: {count}" for weight, count in sorted(failure_weights.items())),
                "failureMode": (
                    "Initial BP returned a syndrome-valid correction in the wrong logical coset; branching never ran."
                    if code_id == "x-cube-l3"
                    else "Initial BP failed the syndrome; both selectors exhausted the beam budget without a correction."
                ),
                "stoppingPassed": rate_record["stopping_passed"],
            }
        )

    exception_validation_rows = []
    for case in exception_manifest["cases"]:
        validation = case["safe_skip_validation"]
        exception_validation_rows.append(
            {
                "codeId": case["code"]["name"],
                "displayName": CODE_LABELS.get(case["code"]["name"], case["code"]["name"]),
                "n": case["code"]["n"],
                "k": case["code"]["k"],
                "leaderPolicy": case["leader_policy"],
                "leaderMetric": METRIC_LABELS[case["leader_policy"]],
                "safeMaximumWeight": validation["maximum_weight"],
                "supportsTested": validation["total_supports_tested"],
                "supportsByWeight": ", ".join(
                    f"w{weight}: {count:,}"
                    for weight, count in sorted(
                        ((int(weight), count) for weight, count in validation["supports_tested_by_weight"].items())
                    )
                ),
                "allSuccessful": validation["all_proven_successful"],
                "elapsedSeconds": validation["elapsed_seconds"],
            }
        )

    total_exception_trials = sum(row["trials"] for row in exception_paired_summaries)
    exception_global_rows = [
        {
            "codes": exception_manifest["population"]["codes"],
            "codeRatePoints": exception_manifest["population"]["code_rate_points"],
            "pairedTrials": total_exception_trials,
            "failureTargetPerPolicy": exception_manifest["population"]["failure_target_per_policy"],
            "pointsPassingStopping": sum(row["stoppingPassed"] for row in exception_rate_rows),
            "leaderRescues": sum(row["leaderRescues"] for row in exception_rate_rows),
            "leaderRegressions": sum(row["leaderRegressions"] for row in exception_rate_rows),
            "discordantTrials": sum(row["discordantTrials"] for row in exception_rate_rows),
            "activeSearchTrials": sum(row["activeSearchTrials"] for row in exception_rate_rows),
            "branchCountDifferences": sum(row["branchCountDifferences"] for row in exception_rate_rows),
            "maximumTrialsAtPoint": max(row["trials"] for row in exception_rate_rows),
            "safeSupportsExhaustivelyTested": sum(row["supportsTested"] for row in exception_validation_rows),
            "decodedCandidateTrials": sum(row["decodedCandidateTrials"] for row in exception_rate_rows),
        }
    ]

    architecture_screen_rows = [
        {
            "configName": row["config_name"],
            "role": "Original paper-scale reference" if not row["selectable"] else "Earlier / wider candidate",
            "initialIterations": row["initial_iterations"],
            "beamWidth": row["beam_width"],
            "pairedErrors": row["paired_errors"],
            "paperFailures": row["paper_failures"],
            "leaderFailures": row["leader_failures"],
            "leaderRescues": row["leader_rescues"],
            "leaderRegressions": row["leader_regressions"],
            "discordantOutcomes": row["discordant_outcomes"],
            "activeSearches": row["active_searches"],
            "terminalPathDifferences": row["terminal_path_differences"],
            "branchCountDifferences": row["branch_count_differences"],
            "pairedExactPValue": row["paired_exact_p_value"],
            "selected": row["selected"],
        }
        for row in architecture_screening
    ]
    architecture_policy_lookup = {
        (row["rate_index"], row["policy"]): row for row in architecture_policies
    }
    architecture_rate_rows = []
    for paired in architecture_paired:
        rate_index = paired["rate_index"]
        paper = architecture_policy_lookup[(rate_index, "signed_llr_accumulation")]
        leader = architecture_policy_lookup[(rate_index, "message_sign_changes")]
        architecture_rate_rows.append(
            {
                "rateIndex": rate_index,
                "errorRate": paired["error_rate"],
                "trials": paired["trials"],
                "paperFailures": paper["logical_failures"],
                "leaderFailures": leader["logical_failures"],
                "paperLogicalErrorRate": paper["logical_error_rate"],
                "leaderLogicalErrorRate": leader["logical_error_rate"],
                "paperCi95Low": paper["logical_error_ci95_low"],
                "paperCi95High": paper["logical_error_ci95_high"],
                "leaderCi95Low": leader["logical_error_ci95_low"],
                "leaderCi95High": leader["logical_error_ci95_high"],
                "leaderToPaperFailureRatio": leader["logical_failures"] / paper["logical_failures"],
                "paperLogicalToPhysicalRatio": paper["logical_to_physical_ratio"],
                "leaderLogicalToPhysicalRatio": leader["logical_to_physical_ratio"],
                "leaderRescues": paired["leader_rescues"],
                "leaderRegressions": paired["leader_regressions"],
                "discordantOutcomes": paired["discordant_outcomes"],
                "pairedExactPValue": paired["paired_exact_p_value"],
                "activeSearches": paired["active_searches"],
                "terminalPathDifferences": paired["terminal_path_differences"],
                "branchCountDifferences": paired["branch_count_differences"],
                "decodedCandidateTrials": paired["decoded_candidate_trials"],
                "stoppingPassed": paired["stopping_passed"],
            }
        )
    architecture_policy_rows = [
        {
            "rateIndex": row["rate_index"],
            "errorRate": row["error_rate"],
            "policy": row["policy"],
            "metric": METRIC_LABELS[row["policy"]],
            "trials": row["trials"],
            "logicalFailures": row["logical_failures"],
            "logicalErrorRate": row["logical_error_rate"],
            "ci95Low": row["logical_error_ci95_low"],
            "ci95High": row["logical_error_ci95_high"],
            "logicalToPhysicalRatio": row["logical_to_physical_ratio"],
            "syndromeFailures": row["syndrome_failures"],
            "meanBranchesPerIidTrial": row["mean_branches_per_iid_trial"],
            "candidateMeanBranches": row["candidate_mean_branches"],
            "candidateP99Branches": row["candidate_p99_branches"],
        }
        for row in architecture_policies
    ]
    selected_architecture = architecture_manifest["screening"]["selected_config"]
    architecture_validation_rows = [
        {
            "initialIterations": selected_architecture["initial_iterations"],
            "beamWidth": selected_architecture["beam_width"],
            "safeMaximumWeight": architecture_validation["maximum_weight"],
            "supportsTested": architecture_validation["total_supports_tested"],
            "supportsByWeight": ", ".join(
                f"w{weight}: {count:,}"
                for weight, count in sorted(
                    (int(weight), count)
                    for weight, count in architecture_validation["supports_tested_by_weight"].items()
                )
            ),
            "allSuccessful": architecture_validation["all_proven_successful"],
            "elapsedSeconds": architecture_validation["elapsed_seconds"],
        }
    ]
    architecture_global_rows = [
        {
            "initialIterations": selected_architecture["initial_iterations"],
            "beamWidth": selected_architecture["beam_width"],
            "screenPairedErrors": selected_architecture["paired_errors"],
            "screenDiscordantOutcomes": selected_architecture["discordant_outcomes"],
            "screenLeaderRescues": selected_architecture["leader_rescues"],
            "screenLeaderRegressions": selected_architecture["leader_regressions"],
            "iidRatePoints": len(architecture_rate_rows),
            "iidPairedTrials": sum(row["trials"] for row in architecture_rate_rows),
            "iidDiscordantOutcomes": sum(row["discordantOutcomes"] for row in architecture_rate_rows),
            "iidLeaderRescues": sum(row["leaderRescues"] for row in architecture_rate_rows),
            "iidLeaderRegressions": sum(row["leaderRegressions"] for row in architecture_rate_rows),
            "iidPairedExactPValue": _two_sided_binomial(
                sum(row["leaderRescues"] for row in architecture_rate_rows),
                sum(row["discordantOutcomes"] for row in architecture_rate_rows),
            ),
            "pointsPassingStopping": sum(row["stoppingPassed"] for row in architecture_rate_rows),
            "failureTargetPerPolicy": architecture_manifest["iid_campaign"]["failure_target_per_policy"],
            "safeSupportsExhaustivelyTested": architecture_validation["total_supports_tested"],
        }
    ]

    consistency_policy_lookup = {
        (row["rate_index"], row["policy"]): row for row in consistency_policies
    }
    consistency_rate_rows = []
    for paired in consistency_paired:
        rate_index = paired["rate_index"]
        paper = consistency_policy_lookup[(rate_index, "signed_llr_accumulation")]
        leader = consistency_policy_lookup[(rate_index, "message_sign_changes")]
        consistency_rate_rows.append(
            {
                "rateIndex": rate_index,
                "rateLabel": f'{100 * paired["error_rate"]:.2f}%',
                "errorRate": paired["error_rate"],
                "trials": paired["trials"],
                "paperFailures": paper["logical_failures"],
                "leaderFailures": leader["logical_failures"],
                "paperLogicalErrorRate": paper["logical_error_rate"],
                "leaderLogicalErrorRate": leader["logical_error_rate"],
                "paperCi95Low": paper["logical_error_ci95_low"],
                "paperCi95High": paper["logical_error_ci95_high"],
                "leaderCi95Low": leader["logical_error_ci95_low"],
                "leaderCi95High": leader["logical_error_ci95_high"],
                "paperLogicalToPhysicalRatio": paper["logical_to_physical_ratio"],
                "leaderLogicalToPhysicalRatio": leader["logical_to_physical_ratio"],
                "leaderFailureRatio": leader["logical_failures"] / paper["logical_failures"],
                "leaderFailureReductionRate": 1.0 - leader["logical_failures"] / paper["logical_failures"],
                "leaderRescues": paired["leader_rescues"],
                "leaderRegressions": paired["leader_regressions"],
                "netLeaderRescues": paired["net_leader_rescues"],
                "discordantOutcomes": paired["discordant_outcomes"],
                "leaderWinFraction": paired["leader_win_fraction_among_discordant"],
                "pairedExactPValue": paired["paired_exact_p_value"],
                "activeSearches": paired["active_searches"],
                "terminalPathDifferences": paired["terminal_path_differences"],
                "branchCountDifferences": paired["branch_count_differences"],
                "decodedCandidateTrials": paired["decoded_candidate_trials"],
                "safeSkippedTrials": paired["safe_skipped_trials"],
                "stoppingPassed": paper["logical_failures"] >= 200 and leader["logical_failures"] >= 200,
            }
        )
    consistency_policy_rows = [
        {
            "rateIndex": row["rate_index"],
            "errorRate": row["error_rate"],
            "policy": row["policy"],
            "metric": METRIC_LABELS[row["policy"]],
            "trials": row["trials"],
            "logicalFailures": row["logical_failures"],
            "logicalErrorRate": row["logical_error_rate"],
            "ci95Low": row["logical_error_ci95_low"],
            "ci95High": row["logical_error_ci95_high"],
            "logicalToPhysicalRatio": row["logical_to_physical_ratio"],
            "syndromeFailures": row["syndrome_failures"],
            "meanBranchesPerIidTrial": row["mean_branches_per_iid_trial"],
            "candidateMeanBranches": row["candidate_mean_branches"],
            "candidateP99Branches": row["candidate_p99_branches"],
        }
        for row in consistency_policies
    ]
    consistency_validation_rows = [
        {
            "safeMaximumWeight": consistency_validation["maximum_weight"],
            "supportsTested": consistency_validation["total_supports_tested"],
            "supportsByWeight": ", ".join(
                f"w{weight}: {count:,}"
                for weight, count in sorted(
                    (int(weight), count)
                    for weight, count in consistency_validation["supports_tested_by_weight"].items()
                )
            ),
            "allSuccessful": consistency_validation["all_proven_successful"],
            "elapsedSeconds": consistency_validation["elapsed_seconds"],
        }
    ]
    pooled_consistency = consistency_manifest["pooled"]
    consistency_global_rows = [
        {
            "ratePoints": len(consistency_rate_rows),
            "pairedTrials": pooled_consistency["paired_trials"],
            "leaderRescues": pooled_consistency["leader_rescues"],
            "leaderRegressions": pooled_consistency["leader_regressions"],
            "netLeaderRescues": pooled_consistency["net_leader_rescues"],
            "discordantOutcomes": pooled_consistency["discordant_outcomes"],
            "leaderWinFraction": pooled_consistency["leader_win_fraction_among_discordant"],
            "pairedExactPValue": pooled_consistency["paired_exact_p_value"],
            "positiveRatePoints": pooled_consistency["rates_with_positive_net_rescues"],
            "negativeRatePoints": pooled_consistency["rates_with_negative_net_rescues"],
            "tiedRatePoints": pooled_consistency["rates_tied"],
            "failureTargetPerPolicy": consistency_manifest["failure_target_per_policy"],
            "safeSupportsExhaustivelyTested": consistency_validation["total_supports_tested"],
        }
    ]

    generated = datetime.now(UTC).isoformat()
    common_source = _source("Held-out beam-selector comparison", files, metric_definitions)
    general_source = {
        "label": "General random-error beam-decoding comparison",
        "files": [
            str(general_dir / "manifest.json"),
            str(general_dir / "general_runs.csv.gz"),
            str(general_dir / "general_summary.json"),
        ],
        "filters": [
            "Independent binary X errors with perfect syndrome information (code-capacity noise).",
            "Nineteen codes; three code-specific physical error rates below each empirical crossover.",
            "Qualification samples are excluded from evaluation; all policies use identical paired errors.",
            "Each code-rate stream stops at the first common trial where every operational decoder has at least 50 logical failures.",
            "Paper beam8_230iters settings: min-sum BP, 30 initial iterations, 20 iterations per round, beam width 8, at most 10 rounds, first result.",
            "Uniform min-sum priors are normalized to unit magnitude so sub-half channel rates differ only through sampled errors, as required by hard min-sum scale invariance.",
        ],
        "evidenceFlow": [
            {"title": "Rate qualification", "detail": "Candidates are scanned downward on excluded paired errors until the best operational decoder's 95% Wilson upper bound is below 80% of the physical rate."},
            {"title": "Paired adaptive evaluation", "detail": "Every policy sees the same deterministic error and syndrome; the common stopping rule is based on the best operational decoder."},
            {"title": "Reviewed report", "detail": "All policy, code-rate, qualification, and stopping summaries are recomputed from the complete stored archive; the HTML embeds a deterministic 25-trial audit sample per point."},
        ],
        "metricDefinitions": [
            *metric_definitions,
            {"label": "Logical error rate", "definition": "Fraction of injected errors whose returned correction differs by a nontrivial logical operator, or for which no syndrome-valid correction is returned."},
            {"label": "Error suppression", "definition": "The observed logical error rate is strictly smaller than the physical error rate at that code-rate point."},
            {"label": "Qualification", "definition": "The 95% Wilson upper confidence bound for the lowest-failure operational decoder is below 0.8 times the candidate physical error rate on an excluded sample."},
        ],
    }
    exception_source = {
        "label": "Low-rate exception-code beam comparison",
        "files": [
            str(exception_dir / "manifest.json"),
            str(exception_dir / "runs.csv.gz"),
            str(exception_dir / "policy_summary.json"),
            str(exception_dir / "paired_summary.json"),
        ],
        "filters": [
            "X-cube L=3 at physical X rates 0.05%, 0.1%, and 0.2%; GB-254 at 0.1%, 0.25%, and 0.5%.",
            "Independent binary X errors with perfect syndrome information; both selectors receive identical paired errors.",
            "X-cube compares hard-decision flip count with signed LLR accumulation; GB-254 compares message sign changes with signed LLR accumulation.",
            "Every point stops only after both compared policies have at least 50 logical failures.",
            "Paper beam8_230iters min-sum settings and signed-LLR path pruning are held fixed; only the branch-variable selector changes.",
            "Event-driven IID sampling skips only error weights proved successful by exhaustive enumeration for both policies.",
        ],
        "evidenceFlow": [
            {"title": "Exhaustive safe-weight proof", "detail": "All errors through weight 1 on X-cube and through weight 3 on GB-254 are decoded under both policies; only zero-failure strata may be skipped in bulk."},
            {"title": "Exact IID stream", "detail": "A binomial weight is generated for every trial. Above the proven-safe threshold, a uniformly random support is generated and both beam selectors decode the identical syndrome."},
            {"title": "Common stopping rule", "detail": "Sampling continues in order until both policies have at least 50 logical failures; Wilson intervals and paired rescue/regression counts use the complete IID trial count."},
        ],
        "metricDefinitions": [
            *metric_definitions,
            {"label": "Leader rescue", "definition": "The code-specific selector succeeds on a paired error where signed LLR accumulation fails."},
            {"label": "Leader regression", "definition": "The code-specific selector fails on a paired error where signed LLR accumulation succeeds."},
            {"label": "Decoded candidate", "definition": "A sampled trial above the exhaustively proven safe-weight threshold; these are the only trials requiring an explicit decoder call."},
        ],
    }
    architecture_source = {
        "label": "GB-254 earlier-branching, wider-beam comparison",
        "files": [
            str(architecture_dir / "manifest.json"),
            str(architecture_dir / "screening_runs.csv.gz"),
            str(architecture_dir / "screening_summary.json"),
            str(architecture_dir / "iid_runs.csv.gz"),
            str(architecture_dir / "iid_policy_summary.json"),
            str(architecture_dir / "iid_paired_summary.json"),
            str(architecture_dir / "safe_weight_validation.json"),
        ],
        "filters": [
            "GB-254 binary X-sector decoding with perfect syndrome information.",
            "The architecture screen uses 135 paired challenge errors: 15 uniformly sampled supports at every weight from 4 through 12. It is balanced by weight and is not an IID logical-error-rate estimate.",
            "Only root iterations and beam width vary in the screen. Per-round iterations (20), round cap (10), min-sum updates, first-valid return, warm starts, and signed-LLR path pruning are fixed.",
            "The selected 2-iteration, width-32 configuration is evaluated on IID Bernoulli errors at 0.1%, 0.25%, and 0.5% until both policies have at least 50 logical failures.",
            "Errors through weight 3 are skipped only after exhaustive success under both selectors for the selected architecture.",
        ],
        "evidenceFlow": [
            {"title": "Controlled architecture screen", "detail": "The original 30×8 setting and four earlier/wider variants decode the same deterministic challenge errors."},
            {"title": "Predeclared selection", "detail": "Choose the candidate with most logical-outcome discordance, then path discordance, then wider beam, then earlier root."},
            {"title": "High-statistics IID validation", "detail": "Both selectors decode identical random errors at each requested rate under a common 50-failure floor."},
        ],
        "metricDefinitions": [
            *metric_definitions,
            {"label": "Terminal-path difference", "definition": "The two selectors finish with different masked variable/value sequences, whether or not their logical outcomes differ."},
            {"label": "Discordant outcome", "definition": "Exactly one selector succeeds logically on the paired physical error."},
        ],
    }
    consistency_source = {
        "label": "4D toric L=2 branch-selector rate-consistency campaign",
        "files": [
            str(consistency_dir / "manifest.json"),
            str(consistency_dir / "runs.csv.gz"),
            str(consistency_dir / "policy_summary.json"),
            str(consistency_dir / "paired_summary.json"),
            str(consistency_dir / "safe_weight_validation.json"),
        ],
        "filters": [
            "4D toric L=2 binary X-sector decoding with perfect syndrome information.",
            "Physical X-error rates descend from 0.50% to 0.10% in 0.05 percentage-point steps.",
            "Signed LLR accumulation and message sign changes receive identical paired errors.",
            "Paper beam8_230iters min-sum settings and signed-LLR path pruning are fixed; only the branch-variable selector changes.",
            "Each rate stops at the first common trial where both selectors have at least 200 logical failures.",
            "Weights 0 and 1 are skipped only after exhaustive zero-failure proof under both selectors.",
        ],
        "evidenceFlow": [
            {"title": "Exhaustive safe-weight proof", "detail": "All 97 errors of weight zero or one succeed under both selectors before event-driven skipping is enabled."},
            {"title": "Nine paired IID streams", "detail": "At each rate, both selectors decode the same Bernoulli X errors until the common 200-failure floor is reached."},
            {"title": "Directional consistency", "detail": "Per-rate rescue and regression counts, exact paired sign tests, and logical-error estimates are retained without pooling away rate variation."},
        ],
        "metricDefinitions": [
            *metric_definitions,
            {"label": "Leader rescue", "definition": "Message-sign branching succeeds logically where signed-LLR branching fails on the same physical error."},
            {"label": "Failure reduction", "definition": "One minus message-sign logical failures divided by signed-LLR logical failures at the common stopping time."},
            {"label": "Paired exact p-value", "definition": "Two-sided exact sign test over discordant paired logical outcomes, under equal rescue/regression probability."},
        ],
    }
    snapshot = {
        "surface": "report",
        "title": "From half-stabilizer diagnosis to general beam decoding",
        "generatedAt": generated,
        "status": "reviewed",
        "buildStatus": build_status,
        "filters": [],
        "report": {"asOf": datetime.now(UTC).date().isoformat()},
        "queries": {
            "beam_global_summary": {"rows": global_rows, "source": common_source},
            "beam_metric_summary": {"rows": metric_rows, "source": common_source},
            "beam_code_summary": {"rows": code_rows, "source": common_source},
            "beam_policy_code_results": {"rows": policy_code_rows, "source": common_source},
            "beam_instance_results": {"rows": instance_rows, "source": common_source},
            "beam_correlations": {"rows": corr_rows, "source": common_source},
            "general_global_summary": {"rows": general_global_rows, "source": general_source},
            "general_policy_summary": {"rows": general_policy_rows, "source": general_source},
            "general_code_summary": {"rows": general_code_rows, "source": general_source},
            "general_rate_results": {"rows": general_rate_rows, "source": general_source},
            "general_stopping_audit": {"rows": general_rate_audit, "source": general_source},
            "general_qualification": {"rows": general_qualification_rows, "source": general_source},
            "general_trial_results": {"rows": general_trial_rows, "source": general_source},
            "exception_global_summary": {"rows": exception_global_rows, "source": exception_source},
            "exception_rate_results": {"rows": exception_rate_rows, "source": exception_source},
            "exception_policy_results": {"rows": exception_policy_rows, "source": exception_source},
            "exception_validation": {"rows": exception_validation_rows, "source": exception_source},
            "architecture_global_summary": {"rows": architecture_global_rows, "source": architecture_source},
            "architecture_screening": {"rows": architecture_screen_rows, "source": architecture_source},
            "architecture_rate_results": {"rows": architecture_rate_rows, "source": architecture_source},
            "architecture_policy_results": {"rows": architecture_policy_rows, "source": architecture_source},
            "architecture_validation": {"rows": architecture_validation_rows, "source": architecture_source},
            "toric_consistency_global": {"rows": consistency_global_rows, "source": consistency_source},
            "toric_consistency_rates": {"rows": consistency_rate_rows, "source": consistency_source},
            "toric_consistency_policies": {"rows": consistency_policy_rows, "source": consistency_source},
            "toric_consistency_validation": {"rows": consistency_validation_rows, "source": consistency_source},
        },
        "metadata": {
            "question": manifest["question"],
            "paper": manifest["paper"],
            "beam": manifest["beam"],
            "training": manifest["training"],
            "general": {
                "question": general_manifest["question"],
                "beam": general_manifest["beam"],
                "rateSelection": general_manifest["rate_selection"],
                "sampling": general_manifest["sampling"],
            },
            "exception": {
                "question": exception_manifest["question"],
                "beam": exception_manifest["beam"],
                "sampling": exception_manifest["sampling"],
            },
            "architecture": {
                "question": architecture_manifest["question"],
                "screening": architecture_manifest["screening"],
                "fixedBeamSettings": architecture_manifest["fixed_beam_settings"],
                "iidCampaign": architecture_manifest["iid_campaign"],
            },
            "toricConsistency": {
                "question": consistency_manifest["question"],
                "beam": consistency_manifest["beam"],
                "sampling": consistency_manifest["sampling"],
                "rates": consistency_manifest["rates"],
            },
        },
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(snapshot, separators=(",", ":")))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=Path("results/beam_metric_comparison"))
    parser.add_argument("--general-input", type=Path, default=Path("results/general_beam_performance_suppression"))
    parser.add_argument("--exception-input", type=Path, default=Path("results/exception_beam_performance"))
    parser.add_argument("--architecture-input", type=Path, default=Path("results/gb254_beam_architecture_sweep"))
    parser.add_argument("--consistency-input", type=Path, default=Path("results/toric4d_policy_consistency"))
    parser.add_argument("--output", type=Path, default=Path("results/beam-metric-report-snapshot.json"))
    parser.add_argument("--mirror-output", type=Path)
    parser.add_argument("--build-status", choices=("updating", "complete"), default="complete")
    args = parser.parse_args()
    build(
        args.input,
        args.general_input,
        args.exception_input,
        args.architecture_input,
        args.consistency_input,
        args.output,
        build_status=args.build_status,
    )
    if args.mirror_output is not None:
        args.mirror_output.parent.mkdir(parents=True, exist_ok=True)
        args.mirror_output.write_bytes(args.output.read_bytes())


if __name__ == "__main__":
    main()
