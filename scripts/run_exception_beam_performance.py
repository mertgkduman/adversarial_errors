#!/usr/bin/env python3
"""Focused low-rate beam-policy comparison for X-cube L=3 and GB-254."""

from __future__ import annotations

import argparse
import csv
import gzip
import itertools
import json
import math
import os
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import asdict
from pathlib import Path
from typing import Any

import numpy as np

from adversarial_errors.algebra import binary_syndrome
from adversarial_errors.beam import BeamSearchConfig, BeamSearchResult, run_prepared_binary_beam_search_many
from adversarial_errors.codes import generalized_bicycle_code, x_cube_code
from adversarial_errors.experiments import environment_provenance
from adversarial_errors.graph import prepare_binary_graph

try:
    from scripts.run_general_beam_performance import (
        _logical_success,
        _sha256,
        _trial_seed,
        _wilson,
    )
except ModuleNotFoundError:  # Direct execution adds scripts/ rather than the repository root.
    from run_general_beam_performance import (
        _logical_success,
        _sha256,
        _trial_seed,
        _wilson,
    )


ROOT = Path(__file__).resolve().parents[1]
PAPER_POLICY = "signed_llr_accumulation"
CASES = {
    "x-cube-l3": {
        "code_factory": lambda: x_cube_code(3),
        "leader": "hard_decision_flip_count",
        "rates": (0.0005, 0.001, 0.002),
        "safe_skip_max_weight": 1,
    },
    "gb-254": {
        "code_factory": lambda: generalized_bicycle_code("gb-254"),
        "leader": "message_sign_changes",
        "rates": (0.001, 0.0025, 0.005),
        "safe_skip_max_weight": 3,
    },
}

_VALIDATION_CODE: Any | None = None
_VALIDATION_GRAPH: Any | None = None
_VALIDATION_SELECTORS: tuple[str, ...] = ()


def _init_validation_worker(code_id: str, leader: str) -> None:
    global _VALIDATION_CODE, _VALIDATION_GRAPH, _VALIDATION_SELECTORS
    _VALIDATION_CODE = CASES[code_id]["code_factory"]()
    _VALIDATION_GRAPH = prepare_binary_graph(_VALIDATION_CODE.hz)
    _VALIDATION_SELECTORS = (PAPER_POLICY, leader)


def _validate_first_position(task: tuple[int, int]) -> dict[str, Any]:
    first, maximum_weight = task
    if _VALIDATION_CODE is None or _VALIDATION_GRAPH is None:
        raise RuntimeError("validation worker was not initialized")
    code = _VALIDATION_CODE
    counts = {weight: 0 for weight in range(1, maximum_weight + 1)}
    failures = {policy: {weight: 0 for weight in counts} for policy in _VALIDATION_SELECTORS}
    examples: list[dict[str, Any]] = []
    for weight in range(1, maximum_weight + 1):
        if weight == 1:
            tails = [()]
        else:
            tails = itertools.combinations(range(first + 1, code.n), weight - 1)
        for tail in tails:
            support = (first, *tail)
            error = np.zeros(code.n, dtype=np.uint8)
            error[list(support)] = 1
            syndrome = binary_syndrome(code.hz, error)
            _, beam, _ = run_prepared_binary_beam_search_many(
                _VALIDATION_GRAPH,
                syndrome,
                selectors=_VALIDATION_SELECTORS,
                config=BeamSearchConfig.paper_beam8(0.001),
            )
            counts[weight] += 1
            for policy, result in beam.items():
                if not _logical_success(code, error, result.correction):
                    failures[policy][weight] += 1
                    if len(examples) < 10:
                        examples.append({"policy": policy, "support": support})
    return {"counts": counts, "failures": failures, "examples": examples}


def _validate_safe_skip(
    code_id: str,
    maximum_weight: int,
    leader: str,
    *,
    workers: int,
) -> dict[str, Any]:
    code = CASES[code_id]["code_factory"]()
    counts = {weight: int(math.comb(code.n, weight)) for weight in range(maximum_weight + 1)}
    observed = {weight: 0 for weight in range(maximum_weight + 1)}
    observed[0] = 1
    failures = {
        policy: {weight: 0 for weight in range(maximum_weight + 1)}
        for policy in (PAPER_POLICY, leader)
    }
    examples: list[dict[str, Any]] = []
    started = time.perf_counter()
    with ProcessPoolExecutor(
        max_workers=workers,
        initializer=_init_validation_worker,
        initargs=(code_id, leader),
    ) as pool:
        futures = {
            pool.submit(_validate_first_position, (first, maximum_weight)): first
            for first in range(code.n)
        }
        completed = 0
        for future in as_completed(futures):
            result = future.result()
            completed += 1
            for weight, count in result["counts"].items():
                observed[int(weight)] += count
            for policy, by_weight in result["failures"].items():
                for weight, count in by_weight.items():
                    failures[policy][int(weight)] += count
            examples.extend(result["examples"][: max(0, 10 - len(examples))])
            if completed % 50 == 0:
                print(
                    f"{code_id}: safe-skip validation {completed}/{code.n} first positions",
                    flush=True,
                )
    if observed != counts:
        raise RuntimeError(f"{code_id}: safe-skip enumeration mismatch: {observed} != {counts}")
    total_failures = sum(sum(by_weight.values()) for by_weight in failures.values())
    if total_failures:
        raise RuntimeError(
            f"{code_id}: cannot skip weights <= {maximum_weight}; failures={failures}; "
            f"examples={examples}"
        )
    return {
        "maximum_weight": maximum_weight,
        "supports_tested_by_weight": counts,
        "total_supports_tested": sum(counts.values()),
        "logical_failures_by_policy_and_weight": failures,
        "all_proven_successful": True,
        "beam_rate_used_for_validation": 0.001,
        "min_sum_rate_invariance": "uniform min-sum priors are normalized to unit magnitude below p=0.5",
        "workers": workers,
        "elapsed_seconds": time.perf_counter() - started,
    }


def _two_sided_binomial(successes: int, trials: int) -> float:
    if trials == 0:
        return 1.0
    tail = min(successes, trials - successes)
    return min(1.0, 2.0 * sum(math.comb(trials, index) for index in range(tail + 1)) / 2**trials)


def _serialize_result(result: BeamSearchResult, runtime_seconds: float) -> dict[str, Any]:
    return {
        "syndrome_success": result.syndrome_success,
        "correction": None if result.correction is None else result.correction.copy(),
        "rounds_completed": result.rounds_completed,
        "branches_evaluated": result.branches_evaluated,
        "runtime_seconds": runtime_seconds,
    }


def _write_csv_gzip(path: Path, rows: list[dict[str, Any]]) -> None:
    with gzip.open(path, "wt", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def _summarize_policy_rows(
    rows: list[dict[str, Any]],
    *,
    code: Any,
    rate_index: int,
    error_rate: float,
    leader: str,
    trials: int,
    failures: dict[str, int],
) -> list[dict[str, Any]]:
    output = []
    for policy in (PAPER_POLICY, leader):
        group = [row for row in rows if row["policy"] == policy]
        failure_count = failures[policy]
        low, high = _wilson(failure_count, trials)
        output.append(
            {
                "code_id": code.name,
                "n": code.n,
                "k": code.k,
                "rate_index": rate_index,
                "error_rate": error_rate,
                "policy": policy,
                "policy_role": "paper" if policy == PAPER_POLICY else "code_specific_leader",
                "trials": trials,
                "logical_failures": failure_count,
                "logical_error_rate": failure_count / trials,
                "logical_error_ci95_low": low,
                "logical_error_ci95_high": high,
                "logical_to_physical_ratio": failure_count / trials / error_rate,
                "syndrome_failures": sum(not row["syndrome_success"] for row in group),
                "mean_branches": sum(row["branches_evaluated"] for row in group) / trials,
                "decoded_candidate_events": len(group),
                "candidate_mean_branches": float(np.mean([row["branches_evaluated"] for row in group])) if group else 0.0,
                "candidate_p99_branches": float(np.quantile([row["branches_evaluated"] for row in group], 0.99)) if group else 0.0,
                "candidate_estimated_mean_runtime_seconds": float(np.mean([row["estimated_runtime_seconds"] for row in group])) if group else 0.0,
            }
        )
    return output


def _paired_summary(
    rows: list[dict[str, Any]],
    leader: str,
    *,
    code_id: str,
    rate_index: int,
    error_rate: float,
    trials: int,
) -> dict[str, Any]:
    by_trial: dict[int, dict[str, dict[str, Any]]] = {}
    for row in rows:
        by_trial.setdefault(row["trial"], {})[row["policy"]] = row
    rescues = 0
    regressions = 0
    both_fail = 0
    both_succeed = 0
    for policies in by_trial.values():
        paper_failed = policies[PAPER_POLICY]["logical_failure"]
        leader_failed = policies[leader]["logical_failure"]
        if paper_failed and not leader_failed:
            rescues += 1
        elif not paper_failed and leader_failed:
            regressions += 1
        elif paper_failed:
            both_fail += 1
        else:
            both_succeed += 1
    discordant = rescues + regressions
    return {
        "code_id": code_id,
        "rate_index": rate_index,
        "error_rate": error_rate,
        "leader_policy": leader,
        "trials": trials,
        "leader_rescues": rescues,
        "leader_regressions": regressions,
        "net_rescues": rescues - regressions,
        "both_fail": both_fail,
        "both_succeed": both_succeed + trials - len(by_trial),
        "discordant_trials": discordant,
        "leader_win_fraction_among_discordant": rescues / discordant if discordant else None,
        "paired_exact_p_value": _two_sided_binomial(rescues, discordant),
    }


def _run_case(
    code_id: str,
    output: Path,
    *,
    seed: int,
    failure_target: int,
    max_trials: int,
    block_size: int,
    validation_workers: int,
) -> dict[str, Any]:
    specification = CASES[code_id]
    code = specification["code_factory"]()
    leader = specification["leader"]
    selectors = (PAPER_POLICY, leader)
    graph = prepare_binary_graph(code.hz)
    safe_skip_max_weight = specification["safe_skip_max_weight"]
    safe_skip_validation = _validate_safe_skip(
        code_id,
        safe_skip_max_weight,
        leader,
        workers=validation_workers,
    )
    print(
        f"{code.name}: proved all {safe_skip_validation['total_supports_tested']:,} "
        f"errors of weight <= {safe_skip_max_weight} succeed for both policies",
        flush=True,
    )
    config_records = []
    all_rows: list[dict[str, Any]] = []
    all_policy_summaries: list[dict[str, Any]] = []
    all_paired_summaries: list[dict[str, Any]] = []
    rate_records = []
    started = time.perf_counter()

    for rate_index, error_rate in enumerate(specification["rates"]):
        config = BeamSearchConfig.paper_beam8(error_rate)
        config_records.append(asdict(config))
        cache: dict[bytes, dict[str, dict[str, Any]]] = {}
        rate_rows: list[dict[str, Any]] = []
        failures = {policy: 0 for policy in selectors}
        cache_hits = 0
        decode_seconds = 0.0
        skipped_safe_trials = 0
        weight_seed = _trial_seed(seed, code.name, "exception-low-rate-weights", rate_index, 0)
        support_seed = _trial_seed(seed, code.name, "exception-low-rate-supports", rate_index, 0)
        weight_rng = np.random.default_rng(weight_seed)
        support_rng = np.random.default_rng(support_seed)
        trials = 0
        reached_target = False
        while trials < max_trials and not reached_target:
            current_block = min(block_size, max_trials - trials)
            weights = weight_rng.binomial(code.n, error_rate, size=current_block)
            candidate_offsets = np.flatnonzero(weights > safe_skip_max_weight)
            previous_offset = -1
            for offset in candidate_offsets:
                skipped_safe_trials += int(offset - previous_offset - 1)
                previous_offset = int(offset)
                trial = trials + int(offset)
                weight = int(weights[offset])
                error = np.zeros(code.n, dtype=np.uint8)
                error[support_rng.choice(code.n, weight, replace=False)] = 1
                trial_seed = support_seed
                syndrome = binary_syndrome(code.hz, error)
                key = syndrome.tobytes()
                cached = cache.get(key)
                cache_hit = cached is not None
                if cached is None:
                    _, beam, timings = run_prepared_binary_beam_search_many(
                        graph,
                        syndrome,
                        selectors=selectors,
                        config=config,
                    )
                    cached = {
                        policy: _serialize_result(beam[policy], timings[policy])
                        for policy in selectors
                    }
                    cache[key] = cached
                    decode_seconds += max(timings[policy] for policy in selectors)
                else:
                    cache_hits += 1

                for policy in selectors:
                    result = cached[policy]
                    logical_success = _logical_success(code, error, result["correction"])
                    failures[policy] += int(not logical_success)
                    rate_rows.append(
                        {
                            "code_id": code.name,
                            "n": code.n,
                            "k": code.k,
                            "rate_index": rate_index,
                            "error_rate": error_rate,
                            "trial": trial,
                            "weight_stream_seed": weight_seed,
                            "support_stream_seed": support_seed,
                            "error_weight": weight,
                            "syndrome_weight": int(syndrome.sum()),
                            "policy": policy,
                            "policy_role": "paper" if policy == PAPER_POLICY else "code_specific_leader",
                            "logical_success": logical_success,
                            "logical_failure": not logical_success,
                            "syndrome_success": result["syndrome_success"],
                            "rounds_completed": result["rounds_completed"],
                            "branches_evaluated": result["branches_evaluated"],
                            "estimated_runtime_seconds": result["runtime_seconds"],
                            "syndrome_cache_hit": cache_hit,
                        }
                    )
                if min(failures.values()) >= failure_target:
                    trials = trial + 1
                    reached_target = True
                    break
            if not reached_target:
                skipped_safe_trials += int(current_block - previous_offset - 1)
                trials += current_block
                if trials % (10 * block_size) == 0:
                    print(
                        f"{code.name} p={error_rate:.4g}: {trials:,} trials, "
                        f"failures={failures}, decoded candidates={len(rate_rows) // 2:,}, "
                        f"unique syndromes={len(cache):,}",
                        flush=True,
                    )
        if not reached_target:
            raise RuntimeError(
                f"{code.name} p={error_rate}: policy failures {failures} after "
                f"{max_trials:,} trials; target is {failure_target} each"
            )

        policy_summaries = _summarize_policy_rows(
            rate_rows,
            code=code,
            rate_index=rate_index,
            error_rate=error_rate,
            leader=leader,
            trials=trials,
            failures=failures,
        )
        paired = _paired_summary(
            rate_rows,
            leader,
            code_id=code.name,
            rate_index=rate_index,
            error_rate=error_rate,
            trials=trials,
        )
        all_rows.extend(rate_rows)
        all_policy_summaries.extend(policy_summaries)
        all_paired_summaries.append(paired)
        rate_records.append(
            {
                "rate_index": rate_index,
                "error_rate": error_rate,
                "trials": trials,
                "failure_counts": failures,
                "stopping_passed": min(failures.values()) >= failure_target,
                "unique_syndromes": len(cache),
                "cache_hits": cache_hits,
                "cache_hit_rate_among_decoded_candidates": cache_hits / (len(rate_rows) // len(selectors)),
                "safe_skipped_trials": skipped_safe_trials,
                "decoded_candidate_trials": len(rate_rows) // len(selectors),
                "unique_decode_wall_seconds": decode_seconds,
            }
        )
        print(
            f"{code.name} p={error_rate:.4g}: complete after {trials:,} trials; "
            f"failures={failures}; rescues/regressions={paired['leader_rescues']}/"
            f"{paired['leader_regressions']}",
            flush=True,
        )

    shard = output / "shards" / f"{code.name}.csv.gz"
    summary_shard = output / "shards" / f"{code.name}.summary.json"
    paired_shard = output / "shards" / f"{code.name}.paired.json"
    _write_csv_gzip(shard, all_rows)
    summary_shard.write_text(json.dumps(all_policy_summaries, indent=2, sort_keys=True) + "\n")
    paired_shard.write_text(json.dumps(all_paired_summaries, indent=2, sort_keys=True) + "\n")
    return {
        "code": code.validation_record(),
        "leader_policy": leader,
        "rates": rate_records,
        "beam_configs": config_records,
        "safe_skip_validation": safe_skip_validation,
        "run_rows": len(all_rows),
        "elapsed_seconds": time.perf_counter() - started,
        "shard": str(shard.relative_to(output)),
        "summary_shard": str(summary_shard.relative_to(output)),
        "paired_shard": str(paired_shard.relative_to(output)),
    }


def run(
    output: Path,
    *,
    code_names: tuple[str, ...],
    seed: int,
    failure_target: int,
    max_trials: int,
    block_size: int,
    validation_workers: int,
) -> dict[str, Any]:
    if output.exists() and any(output.iterdir()):
        raise FileExistsError(f"output directory is not empty: {output}")
    (output / "shards").mkdir(parents=True)
    unknown = sorted(set(code_names) - set(CASES))
    if unknown:
        raise ValueError(f"unknown codes: {unknown}")

    cases = [
        _run_case(
            code_id,
            output,
            seed=seed,
            failure_target=failure_target,
            max_trials=max_trials,
            block_size=block_size,
            validation_workers=validation_workers,
        )
        for code_id in code_names
    ]
    rows: list[dict[str, str]] = []
    policy_summaries: list[dict[str, Any]] = []
    paired_summaries: list[dict[str, Any]] = []
    for case in cases:
        with gzip.open(output / case["shard"], "rt", newline="", encoding="utf-8") as handle:
            rows.extend(csv.DictReader(handle))
        policy_summaries.extend(json.loads((output / case["summary_shard"]).read_text()))
        paired_summaries.extend(json.loads((output / case["paired_shard"]).read_text()))

    rows.sort(key=lambda row: (row["code_id"], int(row["rate_index"]), int(row["trial"]), row["policy"]))
    policy_summaries.sort(key=lambda row: (row["code_id"], row["rate_index"], row["policy"]))
    paired_summaries.sort(key=lambda row: (row["code_id"], row["rate_index"]))
    runs_path = output / "runs.csv.gz"
    policy_path = output / "policy_summary.json"
    paired_path = output / "paired_summary.json"
    _write_csv_gzip(runs_path, rows)
    policy_path.write_text(json.dumps(policy_summaries, indent=2, sort_keys=True) + "\n")
    paired_path.write_text(json.dumps(paired_summaries, indent=2, sort_keys=True) + "\n")

    reference_config = BeamSearchConfig.paper_beam8(0.001)
    manifest = {
        "schema_version": 1,
        "name": "exception-code-low-rate-beam-policy-comparison",
        "question": "Do code-specific half-stabilizer diagnostic leaders beat signed LLR accumulation as beam branch selectors on low-rate random errors?",
        "population": {
            "codes": len(cases),
            "code_rate_points": sum(len(case["rates"]) for case in cases),
            "failure_target_per_policy": failure_target,
            "noise_model": "independent binary X errors; perfect syndrome (code capacity)",
            "run_rows": len(rows),
        },
        "beam": {
            **asdict(reference_config),
            "error_rate": "fixed by code/rate point",
            "configuration_name": "beam8_230iters",
            "path_pruning": "paper signed-LLR reliability sum for both branch selectors",
            "branch_selectors": {
                "paper": PAPER_POLICY,
                "x-cube-l3": CASES["x-cube-l3"]["leader"],
                "gb-254": CASES["gb-254"]["leader"],
            },
            "warm_start": "final error-to-detector messages from parent path",
        },
        "sampling": {
            "paired": True,
            "seed": seed,
            "rates": {code_id: list(CASES[code_id]["rates"]) for code_id in code_names},
            "stopping": "first common trial at which both compared policies have at least the target number of logical failures",
            "maximum_trials_per_code_rate": max_trials,
            "weight_stream_block_size": block_size,
            "syndrome_cache": "deterministic decoder outputs cached by syndrome; logical success reevaluated for every sampled physical error",
            "event_driven_sampling": "binomial weights are generated for every IID trial; supports are generated and decoded only above a code-specific exhaustively proven safe weight threshold",
        },
        "cases": cases,
        "paper": "https://arxiv.org/html/2512.07057v2",
        "provenance": environment_provenance(),
    }
    manifest_path = output / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    artifacts = (runs_path, policy_path, paired_path, manifest_path)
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
        default=ROOT / "results/exception_beam_performance",
    )
    parser.add_argument(
        "--codes",
        default=",".join(CASES),
        help="Comma-separated subset of x-cube-l3,gb-254",
    )
    parser.add_argument("--seed", type=int, default=20261014)
    parser.add_argument("--failure-target", type=int, default=50)
    parser.add_argument("--max-trials", type=int, default=2_000_000_000)
    parser.add_argument("--block-size", type=int, default=1_000_000)
    parser.add_argument(
        "--validation-workers",
        type=int,
        default=min(8, os.cpu_count() or 1),
    )
    args = parser.parse_args()
    if min(args.failure_target, args.max_trials, args.block_size, args.validation_workers) < 1:
        parser.error("failure target, limits, block size, and workers must be positive")
    if args.failure_target > args.max_trials:
        parser.error("failure target cannot exceed maximum trials")
    code_names = tuple(item.strip() for item in args.codes.split(",") if item.strip())
    manifest = run(
        args.output,
        code_names=code_names,
        seed=args.seed,
        failure_target=args.failure_target,
        max_trials=args.max_trials,
        block_size=args.block_size,
        validation_workers=args.validation_workers,
    )
    print(json.dumps({"manifest": str(args.output / "manifest.json"), **manifest["population"]}, indent=2))


if __name__ == "__main__":
    main()
