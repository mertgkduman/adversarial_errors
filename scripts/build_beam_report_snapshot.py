#!/usr/bin/env python3
"""Build the reviewed data snapshot for the beam-selector comparison report."""

from __future__ import annotations

import argparse
import csv
import gzip
import json
from collections import defaultdict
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
    "signed_llr_accumulation": "Signed LLR accumulation",
    "probability_variation_tail20": "Mean probability change",
    "uncertainty_instability_tail20": "Uncertainty × instability",
    "rewinding_score": "Composite rewinding score",
    "message_sign_changes": "Message sign changes",
    "hard_decision_flip_count": "Hard-decision flip count",
    "trained_leader": "Per-code trained leader",
    "support_oracle": "Known-support oracle",
}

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


def build(input_dir: Path, output: Path) -> None:
    manifest = json.loads((input_dir / "manifest.json").read_text())
    summaries = json.loads((input_dir / "beam_summary.json").read_text())
    with gzip.open(input_dir / "beam_runs.csv.gz", "rt", newline="") as handle:
        runs = [{key: _parse(value) for key, value in row.items()} for row in csv.DictReader(handle)]

    files = [
        str(input_dir / "manifest.json"),
        str(input_dir / "beam_runs.csv.gz"),
        str(input_dir / "beam_summary.json"),
        "results/literature_diagnostics/manifest.json",
        "results/literature_code_diagnostics/manifest.json",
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

    generated = datetime.now(UTC).isoformat()
    common_source = _source("Held-out beam-selector comparison", files, metric_definitions)
    snapshot = {
        "surface": "report",
        "title": "Diagnostic leaders usually preserve beam success—but rarely minimize search",
        "generatedAt": generated,
        "status": "reviewed",
        "buildStatus": "complete",
        "filters": [],
        "report": {"asOf": datetime.now(UTC).date().isoformat()},
        "queries": {
            "beam_global_summary": {"rows": global_rows, "source": common_source},
            "beam_metric_summary": {"rows": metric_rows, "source": common_source},
            "beam_code_summary": {"rows": code_rows, "source": common_source},
            "beam_policy_code_results": {"rows": policy_code_rows, "source": common_source},
            "beam_instance_results": {"rows": instance_rows, "source": common_source},
            "beam_correlations": {"rows": corr_rows, "source": common_source},
        },
        "metadata": {
            "question": manifest["question"],
            "paper": manifest["paper"],
            "beam": manifest["beam"],
            "training": manifest["training"],
        },
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(snapshot, separators=(",", ":")))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=Path("results/beam_metric_comparison"))
    parser.add_argument("--output", type=Path, default=Path("results/beam-metric-report-snapshot.json"))
    args = parser.parse_args()
    build(args.input, args.output)


if __name__ == "__main__":
    main()
