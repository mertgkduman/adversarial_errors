"""Compare masked-BP beam branching under every literature diagnostic."""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import shutil
import time
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np

from adversarial_errors.beam import BeamSearchConfig, run_binary_beam_search
from adversarial_errors.codes import (
    b1_lifted_product_code,
    bb_code,
    color_code,
    four_dimensional_toric_code,
    literature_candidate_suite,
    surface_code,
    x_cube_code,
)
from adversarial_errors.diagnostics import LITERATURE_SCORE_DIRECTIONS
from adversarial_errors.experiments import environment_provenance
from adversarial_errors.pairs import make_adversarial_pair

ROOT = Path(__file__).resolve().parents[1]
METRICS = tuple(LITERATURE_SCORE_DIRECTIONS)


def _baseline_suite() -> tuple[Any, ...]:
    return (
        surface_code(3),
        surface_code(7),
        color_code(3),
        color_code(7),
        color_code(11),
        bb_code(72),
        bb_code(144),
        four_dimensional_toric_code(2),
        x_cube_code(3),
        b1_lifted_product_code(),
    )


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _read_gzip_csv(path: Path) -> list[dict[str, str]]:
    with gzip.open(path, "rt", newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _partition(pair_hash: str) -> str:
    return "train" if int(pair_hash[:8], 16) % 2 == 0 else "test"


def _select_test_rows(rows: list[dict[str, str]], count: int) -> list[dict[str, str]]:
    by_check: dict[int, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        if _partition(row["pair_hash"]) == "test":
            by_check[int(row["stabilizer_index"])].append(row)
    for candidates in by_check.values():
        candidates.sort(key=lambda row: row["pair_hash"])
    selected: list[dict[str, str]] = []
    checks = sorted(by_check)
    depth = 0
    while len(selected) < count:
        added = False
        for check in checks:
            candidates = by_check[check]
            if depth < len(candidates):
                selected.append(candidates[depth])
                added = True
                if len(selected) == count:
                    break
        if not added:
            break
        depth += 1
    return selected


def _training_scores(
    pair_rows: list[dict[str, str]], metric_rows: list[dict[str, str]]
) -> dict[str, dict[str, float]]:
    train_pairs = {
        int(row["pair_index"])
        for row in pair_rows
        if _partition(row["pair_hash"]) == "train"
    }
    values: dict[str, dict[str, list[float]]] = {
        metric: {"auroc": [], "precision": [], "strict": []} for metric in METRICS
    }
    for row in metric_rows:
        if row["decoder"] != "binary" or int(row["pair_index"]) not in train_pairs:
            continue
        metric = row["metric"]
        values[metric]["auroc"].append(float(row["directed_auroc"]))
        values[metric]["precision"].append(float(row["precision_at_weight"]))
        values[metric]["strict"].append(float(row["strict_separation"].lower() == "true"))
    output: dict[str, dict[str, float]] = {}
    for metric, fields in values.items():
        if not fields["auroc"]:
            raise AssertionError(f"no training rows for {metric}")
        output[metric] = {
            "mean_directed_auroc": float(np.mean(fields["auroc"])),
            "mean_precision_at_weight": float(np.mean(fields["precision"])),
            "strict_recovery_rate": float(np.mean(fields["strict"])),
            "training_pairs": len(fields["auroc"]),
        }
    return output


def _leader(scores: dict[str, dict[str, float]]) -> str:
    order = {metric: index for index, metric in enumerate(METRICS)}
    return max(
        METRICS,
        key=lambda metric: (
            round(scores[metric]["mean_directed_auroc"], 12),
            round(scores[metric]["strict_recovery_rate"], 12),
            round(scores[metric]["mean_precision_at_weight"], 12),
            -order[metric],
        ),
    )


def _logical_success(code: Any, error: np.ndarray, correction: np.ndarray | None) -> bool:
    if correction is None:
        return False
    residual = np.asarray(error, dtype=np.uint8) ^ np.asarray(correction, dtype=np.uint8)
    return bool(np.all(((code.logical_z @ residual) & 1) == 0))


def _run_code(
    code: Any,
    source_root: Path,
    config: BeamSearchConfig,
    sample_per_code: int,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    pair_rows = _read_gzip_csv(source_root / code.name / "pairs.csv.gz")
    metric_rows = _read_gzip_csv(source_root / code.name / "metrics.csv.gz")
    training_scores = _training_scores(pair_rows, metric_rows)
    leader = _leader(training_scores)
    selected = _select_test_rows(pair_rows, sample_per_code)
    if not selected:
        raise AssertionError(f"{code.name}: no held-out beam instances")
    output: list[dict[str, Any]] = []
    started = time.perf_counter()
    for sample_index, row in enumerate(selected):
        pair = make_adversarial_pair(
            code,
            sector="x",
            stabilizer_index=int(row["stabilizer_index"]),
            selection="exhaustive",
            selection_index=int(row["split_index"]),
            error_rate=config.error_rate,
        )
        if pair.pair_hash != row["pair_hash"]:
            raise AssertionError(f"{code.name}: pair reconstruction changed")
        support = tuple(sorted(pair.first_support + pair.complement_support))
        error = (pair.first != 0).astype(np.uint8)
        metric_results: dict[str, Any] = {}
        for selector in (*METRICS, "support_oracle"):
            result = run_binary_beam_search(
                code.hz,
                pair.syndrome,
                selector=selector,
                oracle_support=support,
                config=config,
            )
            metric_results[selector] = result
            output.append(
                {
                    "code_id": code.name,
                    "n": code.n,
                    "k": code.k,
                    "sample_index": sample_index,
                    "pair_index": int(row["pair_index"]),
                    "pair_hash": pair.pair_hash,
                    "stabilizer_index": pair.stabilizer_index,
                    "split_index": pair.selection_index,
                    "check_weight": len(support),
                    "policy": selector,
                    "selector": selector,
                    "trained_leader": leader,
                    "is_trained_leader": selector == leader,
                    "diagnostic_train_auroc": (
                        training_scores[selector]["mean_directed_auroc"]
                        if selector in training_scores
                        else None
                    ),
                    "syndrome_success": result.syndrome_success,
                    "logical_success": _logical_success(code, error, result.correction),
                    "rounds_completed": result.rounds_completed,
                    "branches_evaluated": result.branches_evaluated,
                    "selected_event_count": result.selected_event_count,
                    "selected_support_events": result.selected_support_events,
                    "support_hit_rate": result.support_hit_rate,
                    "terminal_fixed": " ".join(f"{position}:{value}" for position, value in result.terminal_fixed),
                }
            )
        leader_result = metric_results[leader]
        output.append(
            {
                **{
                    key: value
                    for key, value in output[-2].items()
                    if key not in {
                        "policy", "selector", "diagnostic_train_auroc", "is_trained_leader",
                        "syndrome_success", "logical_success", "rounds_completed",
                        "branches_evaluated", "selected_event_count", "selected_support_events",
                        "support_hit_rate", "terminal_fixed",
                    }
                },
                "policy": "trained_leader",
                "selector": leader,
                "is_trained_leader": True,
                "diagnostic_train_auroc": training_scores[leader]["mean_directed_auroc"],
                "syndrome_success": leader_result.syndrome_success,
                "logical_success": _logical_success(code, error, leader_result.correction),
                "rounds_completed": leader_result.rounds_completed,
                "branches_evaluated": leader_result.branches_evaluated,
                "selected_event_count": leader_result.selected_event_count,
                "selected_support_events": leader_result.selected_support_events,
                "support_hit_rate": leader_result.support_hit_rate,
                "terminal_fixed": " ".join(
                    f"{position}:{value}" for position, value in leader_result.terminal_fixed
                ),
            }
        )
        print(f"{code.name}: beam sample {sample_index + 1}/{len(selected)}", flush=True)
    elapsed = time.perf_counter() - started
    return output, {
        "code": code.validation_record(),
        "training_scores": training_scores,
        "trained_leader": leader,
        "training_pairs": next(iter(training_scores.values()))["training_pairs"],
        "held_out_population": sum(_partition(row["pair_hash"]) == "test" for row in pair_rows),
        "evaluated_pairs": len(selected),
        "elapsed_seconds": elapsed,
    }


def _summaries(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[(row["code_id"], row["policy"])].append(row)
    summaries: list[dict[str, Any]] = []
    for (code_id, policy), group in sorted(grouped.items()):
        summaries.append(
            {
                "code_id": code_id,
                "policy": policy,
                "selector": group[0]["selector"],
                "pairs": len(group),
                "logical_success_rate": float(np.mean([row["logical_success"] for row in group])),
                "syndrome_success_rate": float(np.mean([row["syndrome_success"] for row in group])),
                "mean_branches": float(np.mean([row["branches_evaluated"] for row in group])),
                "median_branches": float(np.median([row["branches_evaluated"] for row in group])),
                "mean_rounds": float(np.mean([row["rounds_completed"] for row in group])),
                "mean_support_hit_rate": float(np.mean([row["support_hit_rate"] for row in group])),
                "diagnostic_train_auroc": group[0]["diagnostic_train_auroc"],
                "trained_leader": group[0]["trained_leader"],
            }
        )
    return summaries


def run(output: Path, *, sample_per_code: int, config: BeamSearchConfig) -> dict[str, Any]:
    if output.exists():
        shutil.rmtree(output)
    output.mkdir(parents=True)
    suites = (
        (ROOT / "results/literature_diagnostics", _baseline_suite()),
        (ROOT / "results/literature_code_diagnostics", literature_candidate_suite()),
    )
    rows: list[dict[str, Any]] = []
    cases: list[dict[str, Any]] = []
    for source_root, codes in suites:
        for code in codes:
            code_rows, case = _run_code(code, source_root, config, sample_per_code)
            rows.extend(code_rows)
            cases.append(case)
    summaries = _summaries(rows)
    fields = list(rows[0])
    runs_path = output / "beam_runs.csv.gz"
    with gzip.open(runs_path, "wt", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    summary_path = output / "beam_summary.json"
    summary_path.write_text(json.dumps(summaries, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    manifest = {
        "schema_version": 1,
        "name": "beam-branch-diagnostic-comparison",
        "question": "Does the held-out code-level half-stabilizer AUROC leader also maximize beam decoding success?",
        "population": {
            "codes": len(cases),
            "held_out_pairs_evaluated": sum(case["evaluated_pairs"] for case in cases),
            "policies_per_pair": len(METRICS) + 2,
            "run_rows": len(rows),
            "selection": "deterministic stabilizer-stratified sample from pair-hash held-out partition",
            "excluded_codes": ["SHYPS"],
        },
        "beam": {
            **config.__dict__,
            "bp_update": "parallel sum-product",
            "branch_selector": "varied",
            "path_pruning": "paper signed-LLR accumulation sum, held fixed",
            "early_return": "first syndrome-valid solution",
        },
        "training": {
            "partition": "pair_hash first 32 bits parity: even=train, odd=held-out",
            "leader_primary": "mean directed AUROC",
            "leader_tiebreakers": ["strict recovery rate", "precision at weight", "stable metric order"],
        },
        "policies": [*METRICS, "trained_leader", "support_oracle"],
        "cases": cases,
        "paper": "https://arxiv.org/html/2512.07057v2",
        "provenance": environment_provenance(),
    }
    manifest_path = output / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    complete_path = output / "_COMPLETE.json"
    artifacts = (runs_path, summary_path, manifest_path)
    complete_path.write_text(
        json.dumps(
            {
                "artifacts": {
                    path.name: {"sha256": _sha256(path), "bytes": path.stat().st_size}
                    for path in artifacts
                }
            },
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "results/beam_metric_comparison")
    parser.add_argument("--sample-per-code", type=int, default=8)
    parser.add_argument("--initial-iters", type=int, default=20)
    parser.add_argument("--iters-per-round", type=int, default=8)
    parser.add_argument("--max-rounds", type=int, default=6)
    parser.add_argument("--beam-width", type=int, default=8)
    args = parser.parse_args()
    if args.sample_per_code < 1:
        parser.error("--sample-per-code must be positive")
    config = BeamSearchConfig(
        initial_iterations=args.initial_iters,
        iterations_per_round=args.iters_per_round,
        max_rounds=args.max_rounds,
        beam_width=args.beam_width,
    )
    manifest = run(args.output, sample_per_code=args.sample_per_code, config=config)
    print(json.dumps({"manifest": str(args.output / "manifest.json"), **manifest["population"]}, indent=2))


if __name__ == "__main__":
    main()
