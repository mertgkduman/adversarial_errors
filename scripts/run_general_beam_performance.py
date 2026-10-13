#!/usr/bin/env python3
"""Paired general-noise comparison of paper beam branching policies."""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import math
import os
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Any

import numpy as np

from adversarial_errors.algebra import binary_syndrome
from adversarial_errors.beam import BeamSearchConfig, run_prepared_binary_beam_search_many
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
from adversarial_errors.graph import prepare_binary_graph

ROOT = Path(__file__).resolve().parents[1]
METRICS = tuple(LITERATURE_SCORE_DIRECTIONS)
OPERATIONAL_POLICIES = ("bp30", *METRICS)
ALL_POLICIES = (*OPERATIONAL_POLICIES, "trained_leader")
PAPER_POLICY = "signed_llr_accumulation"
RATE_CANDIDATES = (0.03, 0.05, 0.07, 0.09, 0.11, 0.13, 0.15, 0.18, 0.21, 0.25, 0.30)
RATE_TARGETS = (0.65, 0.82, 0.95)


def _suite() -> tuple[Any, ...]:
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
        *literature_candidate_suite(),
    )


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _trial_seed(seed: int, code_id: str, phase: str, rate_index: int, trial: int) -> int:
    payload = f"{seed}:{code_id}:{phase}:{rate_index}:{trial}".encode()
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], "little")


def _logical_success(code: Any, error: np.ndarray, correction: np.ndarray | None) -> bool:
    if correction is None:
        return False
    residual = error ^ np.asarray(correction, dtype=np.uint8)
    return bool(np.all(((code.logical_z @ residual) & 1) == 0))


def _sample_error(code: Any, error_rate: float, seed: int) -> np.ndarray:
    return (np.random.default_rng(seed).random(code.n) < error_rate).astype(np.uint8)


def _pilot_rates(
    code: Any,
    graph: Any,
    *,
    seed: int,
    pilot_trials: int,
) -> tuple[tuple[float, float, float], list[dict[str, Any]]]:
    rows: list[dict[str, Any]] = []
    for candidate_index, error_rate in enumerate(RATE_CANDIDATES):
        failures = 0
        branches: list[int] = []
        for trial in range(pilot_trials):
            trial_seed = _trial_seed(seed, code.name, "pilot", candidate_index, trial)
            error = _sample_error(code, error_rate, trial_seed)
            syndrome = binary_syndrome(code.hz, error)
            _, results, _ = run_prepared_binary_beam_search_many(
                graph,
                syndrome,
                selectors=(PAPER_POLICY,),
                config=BeamSearchConfig.paper_beam8(error_rate),
            )
            result = results[PAPER_POLICY]
            failures += int(not _logical_success(code, error, result.correction))
            branches.append(result.branches_evaluated)
        rows.append(
            {
                "error_rate": error_rate,
                "trials": pilot_trials,
                "paper_logical_failures": failures,
                "paper_logical_error_rate": failures / pilot_trials,
                "paper_mean_branches": float(np.mean(branches)),
            }
        )

    available = set(range(len(rows)))
    selected_indices: list[int] = []
    for target in RATE_TARGETS:
        chosen = min(
            available,
            key=lambda index: (
                abs(rows[index]["paper_logical_error_rate"] - target),
                abs(RATE_CANDIDATES[index] - 0.15),
                index,
            ),
        )
        selected_indices.append(chosen)
        available.remove(chosen)
    rates = tuple(sorted(float(rows[index]["error_rate"]) for index in selected_indices))
    return rates, rows


def _trial_rows(
    code: Any,
    graph: Any,
    error: np.ndarray,
    error_rate: float,
    *,
    rate_index: int,
    trial: int,
    trial_seed: int,
    trained_leader: str,
) -> list[dict[str, Any]]:
    syndrome = binary_syndrome(code.hz, error)
    bp, beam, timings = run_prepared_binary_beam_search_many(
        graph,
        syndrome,
        selectors=METRICS,
        config=BeamSearchConfig.paper_beam8(error_rate),
    )
    results = {"bp30": bp, **beam}
    rows = []
    for policy, result in results.items():
        logical_success = _logical_success(code, error, result.correction)
        rows.append(
            {
                "code_id": code.name,
                "n": code.n,
                "k": code.k,
                "rate_index": rate_index,
                "error_rate": error_rate,
                "trial": trial,
                "trial_seed": trial_seed,
                "error_weight": int(error.sum()),
                "syndrome_weight": int(syndrome.sum()),
                "policy": policy,
                "selector": policy,
                "policy_kind": "bp_baseline" if policy == "bp30" else "branch_policy",
                "is_paper_policy": policy == PAPER_POLICY,
                "trained_leader": trained_leader,
                "syndrome_success": result.syndrome_success,
                "logical_success": logical_success,
                "logical_failure": not logical_success,
                "rounds_completed": result.rounds_completed,
                "branches_evaluated": result.branches_evaluated,
                "runtime_seconds": timings[policy],
                "correction_weight": (
                    int(np.asarray(result.correction).sum())
                    if result.correction is not None
                    else None
                ),
            }
        )
    leader_row = next(row for row in rows if row["policy"] == trained_leader)
    rows.append(
        {
            **leader_row,
            "policy": "trained_leader",
            "selector": trained_leader,
            "policy_kind": "half_stabilizer_trained_policy",
            "is_paper_policy": False,
        }
    )
    return rows


def _wilson(failures: int, trials: int, z: float = 1.959963984540054) -> tuple[float, float]:
    rate = failures / trials
    denominator = 1.0 + z * z / trials
    center = (rate + z * z / (2.0 * trials)) / denominator
    radius = z * math.sqrt(rate * (1.0 - rate) / trials + z * z / (4.0 * trials * trials)) / denominator
    return max(0.0, center - radius), min(1.0, center + radius)


def _summarize_rate(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_policy: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        by_policy[row["policy"]].append(row)
    paper_by_trial = {row["trial"]: row for row in by_policy[PAPER_POLICY]}
    output = []
    for policy in ALL_POLICIES:
        group = by_policy[policy]
        trials = len(group)
        failures = sum(row["logical_failure"] for row in group)
        lower, upper = _wilson(failures, trials)
        rescues = sum(
            row["logical_success"] and paper_by_trial[row["trial"]]["logical_failure"]
            for row in group
        )
        regressions = sum(
            row["logical_failure"] and paper_by_trial[row["trial"]]["logical_success"]
            for row in group
        )
        output.append(
            {
                "code_id": group[0]["code_id"],
                "n": group[0]["n"],
                "k": group[0]["k"],
                "rate_index": group[0]["rate_index"],
                "error_rate": group[0]["error_rate"],
                "policy": policy,
                "selector": group[0]["selector"],
                "policy_kind": group[0]["policy_kind"],
                "trained_leader": group[0]["trained_leader"],
                "trials": trials,
                "logical_failures": failures,
                "logical_error_rate": failures / trials,
                "logical_error_ci95_low": lower,
                "logical_error_ci95_high": upper,
                "syndrome_failures": sum(not row["syndrome_success"] for row in group),
                "mean_branches": float(np.mean([row["branches_evaluated"] for row in group])),
                "p99_branches": float(np.quantile([row["branches_evaluated"] for row in group], 0.99)),
                "mean_runtime_seconds": float(np.mean([row["runtime_seconds"] for row in group])),
                "p99_runtime_seconds": float(np.quantile([row["runtime_seconds"] for row in group], 0.99)),
                "rescues_vs_paper": rescues,
                "regressions_vs_paper": regressions,
                "paired_net_rescues_vs_paper": rescues - regressions,
            }
        )
    minimum = min(row["logical_failures"] for row in output if row["policy"] in OPERATIONAL_POLICIES)
    for row in output:
        row["is_best_operational"] = row["policy"] in OPERATIONAL_POLICIES and row["logical_failures"] == minimum
        row["stopping_best_failure_count"] = minimum
    return output


def _write_csv_gzip(path: Path, rows: list[dict[str, Any]]) -> None:
    with gzip.open(path, "wt", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def _run_code(
    code: Any,
    trained_leader: str,
    output: str,
    *,
    seed: int,
    pilot_trials: int,
    failure_target: int,
    max_trials: int,
) -> dict[str, Any]:
    started = time.perf_counter()
    output_path = Path(output)
    graph = prepare_binary_graph(code.hz)
    rates, pilot = _pilot_rates(code, graph, seed=seed, pilot_trials=pilot_trials)
    all_rows: list[dict[str, Any]] = []
    summaries: list[dict[str, Any]] = []
    rate_records: list[dict[str, Any]] = []

    for rate_index, error_rate in enumerate(rates):
        rate_rows: list[dict[str, Any]] = []
        failures = {policy: 0 for policy in OPERATIONAL_POLICIES}
        for trial in range(max_trials):
            trial_seed = _trial_seed(seed, code.name, "evaluation", rate_index, trial)
            error = _sample_error(code, error_rate, trial_seed)
            trial_results = _trial_rows(
                code,
                graph,
                error,
                error_rate,
                rate_index=rate_index,
                trial=trial,
                trial_seed=trial_seed,
                trained_leader=trained_leader,
            )
            rate_rows.extend(trial_results)
            for row in trial_results:
                if row["policy"] in failures:
                    failures[row["policy"]] += int(row["logical_failure"])
            if min(failures.values()) >= failure_target:
                break
        else:
            raise RuntimeError(
                f"{code.name} p={error_rate}: best decoder has only "
                f"{min(failures.values())} failures after {max_trials} trials"
            )
        rate_summaries = _summarize_rate(rate_rows)
        all_rows.extend(rate_rows)
        summaries.extend(rate_summaries)
        rate_records.append(
            {
                "rate_index": rate_index,
                "error_rate": error_rate,
                "trials": len(rate_rows) // len(ALL_POLICIES),
                "best_failure_count": min(failures.values()),
                "failure_counts": failures,
            }
        )
        print(
            f"{code.name}: p={error_rate:.3f} stopped at "
            f"{rate_records[-1]['trials']} trials / best failures {min(failures.values())}",
            flush=True,
        )

    shard = output_path / "shards" / f"{code.name}.csv.gz"
    summary_path = output_path / "shards" / f"{code.name}.summary.json"
    _write_csv_gzip(shard, all_rows)
    summary_path.write_text(json.dumps(summaries, indent=2, sort_keys=True) + "\n")
    return {
        "code": code.validation_record(),
        "trained_leader": trained_leader,
        "rates": rate_records,
        "pilot": pilot,
        "pilot_targets": RATE_TARGETS,
        "pilot_candidates": RATE_CANDIDATES,
        "pilot_trials_per_candidate": pilot_trials,
        "run_rows": len(all_rows),
        "summary_rows": len(summaries),
        "elapsed_seconds": time.perf_counter() - started,
        "shard": str(shard.relative_to(output_path)),
        "summary_shard": str(summary_path.relative_to(output_path)),
    }


def _read_csv_gzip(path: Path) -> list[dict[str, str]]:
    with gzip.open(path, "rt", newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _trained_leaders() -> dict[str, str]:
    manifest = json.loads((ROOT / "results/beam_metric_comparison/manifest.json").read_text())
    return {case["code"]["name"]: case["trained_leader"] for case in manifest["cases"]}


def run(
    output: Path,
    *,
    code_names: set[str] | None,
    seed: int,
    pilot_trials: int,
    failure_target: int,
    max_trials: int,
    workers: int,
) -> dict[str, Any]:
    if output.exists() and any(output.iterdir()):
        raise FileExistsError(
            f"output directory is not empty: {output}; choose a fresh path"
        )
    (output / "shards").mkdir(parents=True)
    codes = tuple(code for code in _suite() if code_names is None or code.name in code_names)
    if not codes:
        raise ValueError("no codes selected")
    if code_names is not None and {code.name for code in codes} != code_names:
        missing = sorted(code_names - {code.name for code in codes})
        raise ValueError(f"unknown selected codes: {missing}")
    leaders = _trained_leaders()
    cases: list[dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=min(workers, len(codes))) as pool:
        futures = {
            pool.submit(
                _run_code,
                code,
                leaders[code.name],
                str(output),
                seed=seed,
                pilot_trials=pilot_trials,
                failure_target=failure_target,
                max_trials=max_trials,
            ): code.name
            for code in codes
        }
        for future in as_completed(futures):
            code_name = futures[future]
            cases.append(future.result())
            print(f"{code_name}: complete", flush=True)
    cases.sort(key=lambda item: item["code"]["name"])

    rows: list[dict[str, str]] = []
    summaries: list[dict[str, Any]] = []
    for case in cases:
        rows.extend(_read_csv_gzip(output / case["shard"]))
        summaries.extend(json.loads((output / case["summary_shard"]).read_text()))
    rows.sort(key=lambda row: (row["code_id"], int(row["rate_index"]), int(row["trial"]), row["policy"]))
    summaries.sort(key=lambda row: (row["code_id"], row["rate_index"], row["policy"]))
    runs_path = output / "general_runs.csv.gz"
    _write_csv_gzip(runs_path, rows)
    summary_path = output / "general_summary.json"
    summary_path.write_text(json.dumps(summaries, indent=2, sort_keys=True) + "\n")
    manifest = {
        "schema_version": 1,
        "name": "general-random-error-paper-beam-policy-comparison",
        "question": "Does the half-stabilizer diagnostic leader outperform the paper signed-LLR selector on ordinary random errors?",
        "population": {
            "codes": len(cases),
            "rates_per_code": 3,
            "code_rate_points": 3 * len(cases),
            "operational_decoders": list(OPERATIONAL_POLICIES),
            "reported_policies": list(ALL_POLICIES),
            "run_rows": len(rows),
            "failure_target_for_best_decoder": failure_target,
            "noise_model": "independent binary X errors; perfect syndrome (code capacity)",
        },
        "beam": {
            **BeamSearchConfig.paper_beam8(0.1).__dict__,
            "error_rate": "code/rate specific",
            "configuration_name": "beam8_230iters",
            "num_results": 1,
            "hard_decision": "1 when posterior LLR <= 0",
            "path_pruning": "sum of absolute signed-LLR accumulation over unmasked nodes divided by iterations",
            "branch_selector": "varied across six policies; paper baseline is signed_llr_accumulation",
            "warm_start": "final error-to-detector messages from parent path",
        },
        "rate_selection": {
            "candidate_rates": RATE_CANDIDATES,
            "paper_failure_targets": RATE_TARGETS,
            "pilot_trials_per_candidate": pilot_trials,
            "selection": "three distinct candidates nearest the deterministic pilot paper-policy failure targets",
            "pilot_samples_excluded_from_evaluation": True,
        },
        "sampling": {
            "paired": True,
            "seed": seed,
            "stopping": "first common trial where the minimum logical-failure count across operational decoders reaches target",
            "maximum_trials_per_code_rate": max_trials,
        },
        "cases": cases,
        "paper": "https://arxiv.org/html/2512.07057v2",
        "provenance": environment_provenance(),
    }
    manifest_path = output / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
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
        + "\n"
    )
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "results/general_beam_performance")
    parser.add_argument("--codes", help="Comma-separated code ids; default is the full 19-code suite")
    parser.add_argument("--seed", type=int, default=20261013)
    parser.add_argument("--pilot-trials", type=int, default=6)
    parser.add_argument("--failure-target", type=int, default=50)
    parser.add_argument("--max-trials", type=int, default=2000)
    parser.add_argument("--workers", type=int, default=min(6, os.cpu_count() or 1))
    args = parser.parse_args()
    if min(args.pilot_trials, args.failure_target, args.max_trials, args.workers) < 1:
        parser.error("pilot trials, failure target, maximum trials, and workers must be positive")
    if args.failure_target > args.max_trials:
        parser.error("failure target cannot exceed maximum trials")
    code_names = set(args.codes.split(",")) if args.codes else None
    manifest = run(
        args.output,
        code_names=code_names,
        seed=args.seed,
        pilot_trials=args.pilot_trials,
        failure_target=args.failure_target,
        max_trials=args.max_trials,
        workers=args.workers,
    )
    print(json.dumps({"manifest": str(args.output / "manifest.json"), **manifest["population"]}, indent=2))


if __name__ == "__main__":
    main()
