#!/usr/bin/env python3
"""Paper-beam policy comparison below each code's empirical crossover."""

from __future__ import annotations

import argparse
import json
import math
import os
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Any

import numpy as np

from adversarial_errors.algebra import binary_syndrome
from adversarial_errors.beam import BeamSearchConfig, run_prepared_binary_beam_search_many
from adversarial_errors.experiments import environment_provenance
from adversarial_errors.graph import prepare_binary_graph

from run_general_beam_performance import (
    ALL_POLICIES,
    METRICS,
    OPERATIONAL_POLICIES,
    PAPER_POLICY,
    ROOT,
    _logical_success,
    _read_csv_gzip,
    _sample_error,
    _sha256,
    _suite,
    _summarize_rate,
    _trained_leaders,
    _trial_rows,
    _trial_seed,
    _wilson,
    _write_csv_gzip,
)

RATE_CANDIDATES = (
    0.10,
    0.09,
    0.08,
    0.07,
    0.06,
    0.05,
    0.04,
    0.03,
    0.025,
    0.020,
    0.015,
    0.012,
    0.010,
    0.008,
    0.006,
    0.005,
    0.004,
    0.003,
    0.0025,
    0.002,
    0.0015,
    0.0012,
    0.001,
    0.0008,
    0.0006,
    0.0005,
)
RATE_MULTIPLIERS = (0.8, 0.9, 1.0)
QUALIFICATION_FAILURES = 15
QUALIFICATION_RATIO = 0.8
FALLBACK_RATES = (0.0005, 0.0006, 0.0008)


def _single_error_floor(code: Any, graph: Any) -> dict[str, Any]:
    failures = {policy: 0 for policy in OPERATIONAL_POLICIES}
    failing_positions = {policy: [] for policy in OPERATIONAL_POLICIES}
    config = BeamSearchConfig.paper_beam8(0.01)
    for position in range(code.n):
        error = np.zeros(code.n, dtype=np.uint8)
        error[position] = 1
        syndrome = binary_syndrome(code.hz, error)
        bp, beam, _ = run_prepared_binary_beam_search_many(
            graph,
            syndrome,
            selectors=METRICS,
            config=config,
        )
        results = {"bp30": bp, **beam}
        for policy, result in results.items():
            if not _logical_success(code, error, result.correction):
                failures[policy] += 1
                failing_positions[policy].append(position)
    minimum = min(failures.values())
    return {
        "failure_counts": failures,
        "failing_positions": failing_positions,
        "best_single_error_failure_count": minimum,
        "best_policies": [policy for policy, count in failures.items() if count == minimum],
        "strict_suppression_possible_as_p_to_zero": minimum == 0,
    }


def _qualify_candidate(
    code: Any,
    graph: Any,
    error_rate: float,
    *,
    seed: int,
    candidate_index: int,
    maximum_trials: int,
) -> dict[str, Any]:
    failures = {policy: 0 for policy in OPERATIONAL_POLICIES}
    branches = 0
    qualification_limit = QUALIFICATION_RATIO * error_rate
    minimum_zero_failure_trials = math.ceil(5.0 / error_rate)
    adaptive_maximum = min(maximum_trials, max(256, math.ceil(100.0 / error_rate)))
    for trial in range(adaptive_maximum):
        trial_seed = _trial_seed(seed, code.name, "suppression-qualification", candidate_index, trial)
        error = _sample_error(code, error_rate, trial_seed)
        syndrome = binary_syndrome(code.hz, error)
        bp, beam, _ = run_prepared_binary_beam_search_many(
            graph,
            syndrome,
            selectors=METRICS,
            config=BeamSearchConfig.paper_beam8(error_rate),
        )
        results = {"bp30": bp, **beam}
        for policy, result in results.items():
            failures[policy] += int(not _logical_success(code, error, result.correction))
        branches += beam[PAPER_POLICY].branches_evaluated
        trials = trial + 1
        best_failures = min(failures.values())
        lower, upper = _wilson(best_failures, trials)
        enough_failures = best_failures >= QUALIFICATION_FAILURES
        sparse_but_bounded = trials >= minimum_zero_failure_trials
        if enough_failures and lower >= qualification_limit:
            return {
                "error_rate": error_rate,
                "qualified": False,
                "trials": trials,
                "logical_failures": best_failures,
                "logical_error_rate": best_failures / trials,
                "failure_counts": failures,
                "best_policies": [policy for policy, count in failures.items() if count == best_failures],
                "ci95_low": lower,
                "ci95_high": upper,
                "mean_branches": branches / trials,
                "decision": "95% Wilson lower bound is at or above 80% of physical error rate",
            }
        if trials >= 64 and (enough_failures or sparse_but_bounded):
            if upper < qualification_limit:
                return {
                    "error_rate": error_rate,
                    "qualified": True,
                    "trials": trials,
                    "logical_failures": best_failures,
                    "logical_error_rate": best_failures / trials,
                    "failure_counts": failures,
                    "best_policies": [policy for policy, count in failures.items() if count == best_failures],
                    "ci95_low": lower,
                    "ci95_high": upper,
                    "mean_branches": branches / trials,
                    "decision": "95% Wilson upper bound is below 80% of physical error rate",
                }
    best_failures = min(failures.values())
    lower, upper = _wilson(best_failures, adaptive_maximum)
    return {
        "error_rate": error_rate,
        "qualified": upper < qualification_limit,
        "trials": adaptive_maximum,
        "logical_failures": best_failures,
        "logical_error_rate": best_failures / adaptive_maximum,
        "failure_counts": failures,
        "best_policies": [policy for policy, count in failures.items() if count == best_failures],
        "ci95_low": lower,
        "ci95_high": upper,
        "mean_branches": branches / adaptive_maximum,
        "decision": (
            "qualified at trial cap"
            if upper < qualification_limit
            else "inconclusive or not suppressed at trial cap"
        ),
    }


def _select_rates(
    code: Any,
    graph: Any,
    *,
    seed: int,
    qualification_max_trials: int,
    single_error_floor: dict[str, Any],
) -> tuple[tuple[float, float, float], list[dict[str, Any]], bool]:
    if not single_error_floor["strict_suppression_possible_as_p_to_zero"]:
        return FALLBACK_RATES, [], True
    records: list[dict[str, Any]] = []
    maximum_rate: float | None = None
    for candidate_index, error_rate in enumerate(RATE_CANDIDATES):
        record = _qualify_candidate(
            code,
            graph,
            error_rate,
            seed=seed,
            candidate_index=candidate_index,
            maximum_trials=qualification_max_trials,
        )
        records.append(record)
        print(
            f"{code.name}: qualify p={error_rate:.4g} "
            f"LER={record['logical_error_rate']:.4g} "
            f"CI=[{record['ci95_low']:.4g},{record['ci95_high']:.4g}] "
            f"n={record['trials']} -> {'PASS' if record['qualified'] else 'reject'}",
            flush=True,
        )
        if record["qualified"]:
            maximum_rate = error_rate
            break
    if maximum_rate is None:
        raise RuntimeError(f"{code.name}: no candidate demonstrated error suppression")
    rates = tuple(round(maximum_rate * multiplier, 7) for multiplier in RATE_MULTIPLIERS)
    if len(set(rates)) != 3:
        raise RuntimeError(f"{code.name}: selected rates are not distinct: {rates}")
    return rates, records, False


def _run_code(
    code: Any,
    trained_leader: str,
    output: str,
    *,
    seed: int,
    qualification_max_trials: int,
    failure_target: int,
    max_trials: int,
    qualification_only: bool,
) -> dict[str, Any]:
    started = time.perf_counter()
    output_path = Path(output)
    graph = prepare_binary_graph(code.hz)
    single_error_floor = _single_error_floor(code, graph)
    rates, qualification, no_suppression_exception = _select_rates(
        code,
        graph,
        seed=seed,
        qualification_max_trials=qualification_max_trials,
        single_error_floor=single_error_floor,
    )
    if qualification_only:
        return {
            "code": code.validation_record(),
            "trained_leader": trained_leader,
            "selected_rates": rates,
            "qualification": qualification,
            "single_error_floor": single_error_floor,
            "no_suppression_exception": no_suppression_exception,
            "elapsed_seconds": time.perf_counter() - started,
        }

    all_rows: list[dict[str, Any]] = []
    summaries: list[dict[str, Any]] = []
    rate_records: list[dict[str, Any]] = []
    for rate_index, error_rate in enumerate(rates):
        rate_rows: list[dict[str, Any]] = []
        failures = {policy: 0 for policy in OPERATIONAL_POLICIES}
        for trial in range(max_trials):
            trial_seed = _trial_seed(seed, code.name, "suppression-evaluation", rate_index, trial)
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
        paper = next(row for row in rate_summaries if row["policy"] == PAPER_POLICY)
        rate_records.append(
            {
                "rate_index": rate_index,
                "error_rate": error_rate,
                "trials": len(rate_rows) // len(ALL_POLICIES),
                "best_failure_count": min(failures.values()),
                "failure_counts": failures,
                "paper_logical_error_rate": paper["logical_error_rate"],
                "paper_ci95_low": paper["logical_error_ci95_low"],
                "paper_ci95_high": paper["logical_error_ci95_high"],
                "paper_is_suppressed": paper["logical_error_rate"] < error_rate,
            }
        )
        print(
            f"{code.name}: p={error_rate:.4g} stopped at "
            f"{rate_records[-1]['trials']} trials / best failures {min(failures.values())} / "
            f"paper LER {paper['logical_error_rate']:.4g}",
            flush=True,
        )
        best_logical_error_rate = min(row["logical_error_rate"] for row in rate_summaries if row["policy"] in OPERATIONAL_POLICIES)
        rate_records[-1]["best_logical_error_rate"] = best_logical_error_rate
        rate_records[-1]["best_is_suppressed"] = best_logical_error_rate < error_rate
    if not rate_records[-1]["best_is_suppressed"] and not no_suppression_exception:
        raise RuntimeError(
            f"{code.name}: final largest-rate best LER "
            f"{rate_records[-1]['best_logical_error_rate']:.6g} is not below "
            f"physical rate {rate_records[-1]['error_rate']:.6g}"
        )
    shard = output_path / "shards" / f"{code.name}.csv.gz"
    summary_path = output_path / "shards" / f"{code.name}.summary.json"
    _write_csv_gzip(shard, all_rows)
    summary_path.write_text(json.dumps(summaries, indent=2, sort_keys=True) + "\n")
    return {
        "code": code.validation_record(),
        "trained_leader": trained_leader,
        "selected_rates": rates,
        "rates": rate_records,
        "qualification": qualification,
        "single_error_floor": single_error_floor,
        "no_suppression_exception": no_suppression_exception,
        "qualification_samples_excluded_from_evaluation": True,
        "run_rows": len(all_rows),
        "summary_rows": len(summaries),
        "elapsed_seconds": time.perf_counter() - started,
        "shard": str(shard.relative_to(output_path)),
        "summary_shard": str(summary_path.relative_to(output_path)),
    }


def run(
    output: Path,
    *,
    code_names: set[str] | None,
    seed: int,
    qualification_max_trials: int,
    failure_target: int,
    max_trials: int,
    workers: int,
    qualification_only: bool,
) -> dict[str, Any]:
    if output.exists() and any(output.iterdir()):
        raise FileExistsError(f"output directory is not empty: {output}; choose a fresh path")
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
                qualification_max_trials=qualification_max_trials,
                failure_target=failure_target,
                max_trials=max_trials,
                qualification_only=qualification_only,
            ): code.name
            for code in codes
        }
        for future in as_completed(futures):
            code_name = futures[future]
            cases.append(future.result())
            print(f"{code_name}: complete", flush=True)
    cases.sort(key=lambda item: item["code"]["name"])

    manifest: dict[str, Any] = {
        "schema_version": 1,
        "name": "suppression-regime-random-error-paper-beam-policy-comparison",
        "question": "Do half-stabilizer diagnostic leaders improve paper-beam branching below each code's empirical crossover?",
        "population": {
            "codes": len(cases),
            "rates_per_code": 3,
            "code_rate_points": 3 * len(cases),
            "failure_target_for_best_decoder": failure_target,
            "noise_model": "independent binary X errors; perfect syndrome (code capacity)",
            "qualification_only": qualification_only,
        },
        "beam": {
            **BeamSearchConfig.paper_beam8(0.01).__dict__,
            "error_rate": "code/rate specific",
            "configuration_name": "beam8_230iters",
            "num_results": 1,
            "hard_decision": "1 when posterior LLR <= 0",
            "path_pruning": "sum of absolute signed-LLR accumulation over unmasked nodes divided by iterations",
            "branch_selector": "varied across six policies; paper baseline is signed_llr_accumulation",
            "warm_start": "final error-to-detector messages from parent path",
        },
        "rate_selection": {
            "candidate_rates_descending": RATE_CANDIDATES,
            "qualification_policy": "best observed operational decoder; all policies evaluated on paired qualification errors",
            "criterion": "95% Wilson upper bound for best operational logical-error rate is below 80% of physical error rate",
            "qualification_ratio": QUALIFICATION_RATIO,
            "minimum_logical_failures_before_non-sparse_decision": QUALIFICATION_FAILURES,
            "maximum_trials_per_candidate": qualification_max_trials,
            "reported_rate_multipliers": RATE_MULTIPLIERS,
            "qualification_samples_excluded_from_evaluation": True,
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
    if not qualification_only:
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
        manifest["population"].update(
            {
                "operational_decoders": list(OPERATIONAL_POLICIES),
                "reported_policies": list(ALL_POLICIES),
                "run_rows": len(rows),
            }
        )
    manifest_path = output / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    artifacts = [manifest_path]
    if not qualification_only:
        artifacts.extend([output / "general_runs.csv.gz", output / "general_summary.json"])
    (output / "_COMPLETE.json").write_text(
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
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "results/general_beam_performance_suppression",
    )
    parser.add_argument("--codes", help="Comma-separated code ids; default is the full 19-code suite")
    parser.add_argument("--seed", type=int, default=20261014)
    parser.add_argument("--qualification-max-trials", type=int, default=50000)
    parser.add_argument("--failure-target", type=int, default=50)
    parser.add_argument("--max-trials", type=int, default=1000000)
    parser.add_argument("--workers", type=int, default=min(6, os.cpu_count() or 1))
    parser.add_argument("--qualification-only", action="store_true")
    args = parser.parse_args()
    if min(
        args.qualification_max_trials,
        args.failure_target,
        args.max_trials,
        args.workers,
    ) < 1:
        parser.error("trial limits, failure target, and workers must be positive")
    code_names = set(args.codes.split(",")) if args.codes else None
    manifest = run(
        args.output,
        code_names=code_names,
        seed=args.seed,
        qualification_max_trials=args.qualification_max_trials,
        failure_target=args.failure_target,
        max_trials=args.max_trials,
        workers=args.workers,
        qualification_only=args.qualification_only,
    )
    print(json.dumps({"manifest": str(args.output / "manifest.json"), **manifest["population"]}, indent=2))


if __name__ == "__main__":
    main()
