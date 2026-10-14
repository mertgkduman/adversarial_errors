#!/usr/bin/env python3
"""Sweep earlier/wider GB-254 beam settings, then run paired low-rate trials."""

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
from adversarial_errors.codes import generalized_bicycle_code
from adversarial_errors.experiments import environment_provenance
from adversarial_errors.graph import prepare_binary_graph

try:
    from scripts.run_exception_beam_performance import PAPER_POLICY, _two_sided_binomial
    from scripts.run_general_beam_performance import _logical_success, _sha256, _trial_seed, _wilson
except ModuleNotFoundError:
    from run_exception_beam_performance import PAPER_POLICY, _two_sided_binomial
    from run_general_beam_performance import _logical_success, _sha256, _trial_seed, _wilson


ROOT = Path(__file__).resolve().parents[1]
LEADER_POLICY = "message_sign_changes"
SELECTORS = (PAPER_POLICY, LEADER_POLICY)
RATES = (0.001, 0.0025, 0.005)
SCREEN_WEIGHTS = tuple(range(4, 13))
SCREEN_CONFIGS = (
    ("paper-30x8", 30, 8, False),
    ("early-8x32", 8, 32, True),
    ("early-4x32", 4, 32, True),
    ("early-2x16", 2, 16, True),
    ("early-2x32", 2, 32, True),
)

_VALIDATION_CODE: Any | None = None
_VALIDATION_GRAPH: Any | None = None
_VALIDATION_CONFIG: BeamSearchConfig | None = None


def _beam_config(initial_iterations: int, beam_width: int, error_rate: float) -> BeamSearchConfig:
    return BeamSearchConfig(
        initial_iterations=initial_iterations,
        iterations_per_round=20,
        max_rounds=10,
        beam_width=beam_width,
        error_rate=error_rate,
        clip=None,
        update_rule="min_sum",
    )


def _write_csv_gzip(path: Path, rows: list[dict[str, Any]]) -> None:
    with gzip.open(path, "wt", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def _screen_supports(code: Any, *, seed: int, per_weight: int) -> list[dict[str, Any]]:
    rng = np.random.default_rng(_trial_seed(seed, code.name, "gb254-architecture-screen", 0, 0))
    rows = []
    sample_index = 0
    for weight in SCREEN_WEIGHTS:
        seen: set[tuple[int, ...]] = set()
        while len(seen) < per_weight:
            seen.add(tuple(sorted(int(value) for value in rng.choice(code.n, weight, replace=False))))
        for support in sorted(seen):
            rows.append({"sample_index": sample_index, "error_weight": weight, "support": support})
            sample_index += 1
    return rows


def _outcome(code: Any, error: np.ndarray, result: BeamSearchResult) -> dict[str, Any]:
    logical_success = _logical_success(code, error, result.correction)
    return {
        "logical_success": logical_success,
        "logical_failure": not logical_success,
        "syndrome_success": result.syndrome_success,
        "rounds_completed": result.rounds_completed,
        "branches_evaluated": result.branches_evaluated,
        "selected_event_count": result.selected_event_count,
        "terminal_fixed": json.dumps(result.terminal_fixed, separators=(",", ":")),
    }


def _summarize_paired_rows(rows: list[dict[str, Any]]) -> dict[str, Any]:
    grouped: dict[int, dict[str, dict[str, Any]]] = {}
    for row in rows:
        grouped.setdefault(int(row["sample_index"]), {})[str(row["policy"])] = row
    rescues = regressions = both_fail = both_succeed = path_differences = branch_differences = active = 0
    for policies in grouped.values():
        paper = policies[PAPER_POLICY]
        leader = policies[LEADER_POLICY]
        paper_failed = bool(paper["logical_failure"])
        leader_failed = bool(leader["logical_failure"])
        rescues += int(paper_failed and not leader_failed)
        regressions += int(not paper_failed and leader_failed)
        both_fail += int(paper_failed and leader_failed)
        both_succeed += int(not paper_failed and not leader_failed)
        path_differences += int(paper["terminal_fixed"] != leader["terminal_fixed"])
        branch_differences += int(paper["branches_evaluated"] != leader["branches_evaluated"])
        active += int(paper["branches_evaluated"] > 0)
    discordant = rescues + regressions
    return {
        "paired_errors": len(grouped),
        "leader_rescues": rescues,
        "leader_regressions": regressions,
        "net_leader_rescues": rescues - regressions,
        "discordant_outcomes": discordant,
        "both_fail": both_fail,
        "both_succeed": both_succeed,
        "active_searches": active,
        "terminal_path_differences": path_differences,
        "branch_count_differences": branch_differences,
        "paired_exact_p_value": _two_sided_binomial(rescues, discordant),
    }


def _selection_key(summary: dict[str, Any]) -> tuple[int, int, int, int]:
    """Predeclared selection: outcome separation, path separation, width, then earliness."""
    return (
        int(summary["discordant_outcomes"]),
        int(summary["terminal_path_differences"]),
        int(summary["beam_width"]),
        -int(summary["initial_iterations"]),
    )


def _run_screen(output: Path, *, seed: int, per_weight: int) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    code = generalized_bicycle_code("gb-254")
    graph = prepare_binary_graph(code.hz)
    supports = _screen_supports(code, seed=seed, per_weight=per_weight)
    all_rows: list[dict[str, Any]] = []
    summaries = []
    for config_name, initial_iterations, beam_width, selectable in SCREEN_CONFIGS:
        config = _beam_config(initial_iterations, beam_width, 0.001)
        config_rows: list[dict[str, Any]] = []
        started = time.perf_counter()
        for index, sample in enumerate(supports, start=1):
            error = np.zeros(code.n, dtype=np.uint8)
            error[list(sample["support"])] = 1
            syndrome = binary_syndrome(code.hz, error)
            _, results, timings = run_prepared_binary_beam_search_many(
                graph,
                syndrome,
                selectors=SELECTORS,
                config=config,
            )
            for policy in SELECTORS:
                config_rows.append(
                    {
                        "config_name": config_name,
                        "initial_iterations": initial_iterations,
                        "beam_width": beam_width,
                        "sample_index": sample["sample_index"],
                        "error_weight": sample["error_weight"],
                        "error_support": json.dumps(sample["support"], separators=(",", ":")),
                        "syndrome_weight": int(syndrome.sum()),
                        "policy": policy,
                        **_outcome(code, error, results[policy]),
                        "runtime_seconds": timings[policy],
                    }
                )
            if index % 50 == 0:
                print(f"screen {config_name}: {index}/{len(supports)} errors", flush=True)
        paired = _summarize_paired_rows(config_rows)
        policy_failures = {
            policy: sum(row["logical_failure"] for row in config_rows if row["policy"] == policy)
            for policy in SELECTORS
        }
        summaries.append(
            {
                "config_name": config_name,
                "selectable": selectable,
                "initial_iterations": initial_iterations,
                "beam_width": beam_width,
                "iterations_per_round": config.iterations_per_round,
                "max_rounds": config.max_rounds,
                "paper_failures": policy_failures[PAPER_POLICY],
                "leader_failures": policy_failures[LEADER_POLICY],
                "elapsed_seconds": time.perf_counter() - started,
                **paired,
            }
        )
        all_rows.extend(config_rows)
        print(f"screen {config_name}: {summaries[-1]}", flush=True)

    selectable = [row for row in summaries if row["selectable"]]
    selected = max(selectable, key=_selection_key)
    for row in summaries:
        row["selected"] = row["config_name"] == selected["config_name"]
    _write_csv_gzip(output / "screening_runs.csv.gz", all_rows)
    (output / "screening_summary.json").write_text(json.dumps(summaries, indent=2, sort_keys=True) + "\n")
    return selected, summaries


def _init_validation_worker(config_record: dict[str, Any]) -> None:
    global _VALIDATION_CODE, _VALIDATION_GRAPH, _VALIDATION_CONFIG
    _VALIDATION_CODE = generalized_bicycle_code("gb-254")
    _VALIDATION_GRAPH = prepare_binary_graph(_VALIDATION_CODE.hz)
    _VALIDATION_CONFIG = _beam_config(
        int(config_record["initial_iterations"]),
        int(config_record["beam_width"]),
        0.001,
    )


def _validate_first_position(task: tuple[int, int]) -> dict[str, Any]:
    first, maximum_weight = task
    if _VALIDATION_CODE is None or _VALIDATION_GRAPH is None or _VALIDATION_CONFIG is None:
        raise RuntimeError("validation worker was not initialized")
    counts = {weight: 0 for weight in range(1, maximum_weight + 1)}
    failures = {policy: {weight: 0 for weight in counts} for policy in SELECTORS}
    examples = []
    for weight in range(1, maximum_weight + 1):
        tails = [()] if weight == 1 else itertools.combinations(range(first + 1, _VALIDATION_CODE.n), weight - 1)
        for tail in tails:
            support = (first, *tail)
            error = np.zeros(_VALIDATION_CODE.n, dtype=np.uint8)
            error[list(support)] = 1
            syndrome = binary_syndrome(_VALIDATION_CODE.hz, error)
            _, results, _ = run_prepared_binary_beam_search_many(
                _VALIDATION_GRAPH,
                syndrome,
                selectors=SELECTORS,
                config=_VALIDATION_CONFIG,
            )
            counts[weight] += 1
            for policy, result in results.items():
                if not _logical_success(_VALIDATION_CODE, error, result.correction):
                    failures[policy][weight] += 1
                    if len(examples) < 10:
                        examples.append({"policy": policy, "support": support})
    return {"counts": counts, "failures": failures, "examples": examples}


def _validate_safe_skip(selected: dict[str, Any], *, maximum_weight: int, workers: int) -> dict[str, Any]:
    code = generalized_bicycle_code("gb-254")
    counts = {weight: int(math.comb(code.n, weight)) for weight in range(maximum_weight + 1)}
    observed = {weight: int(weight == 0) for weight in counts}
    failures = {policy: {weight: 0 for weight in counts} for policy in SELECTORS}
    examples: list[dict[str, Any]] = []
    started = time.perf_counter()
    with ProcessPoolExecutor(
        max_workers=workers,
        initializer=_init_validation_worker,
        initargs=(selected,),
    ) as pool:
        futures = {
            pool.submit(_validate_first_position, (first, maximum_weight)): first
            for first in range(code.n)
        }
        for completed, future in enumerate(as_completed(futures), start=1):
            result = future.result()
            for weight, count in result["counts"].items():
                observed[int(weight)] += count
            for policy, by_weight in result["failures"].items():
                for weight, count in by_weight.items():
                    failures[policy][int(weight)] += count
            examples.extend(result["examples"][: max(0, 10 - len(examples))])
            if completed % 50 == 0:
                print(f"safe-weight validation: {completed}/{code.n} first positions", flush=True)
    if observed != counts:
        raise RuntimeError(f"safe-weight enumeration mismatch: {observed} != {counts}")
    if any(count for policy in failures.values() for count in policy.values()):
        raise RuntimeError(f"selected configuration is not safe through weight {maximum_weight}: {failures}; {examples}")
    return {
        "maximum_weight": maximum_weight,
        "supports_tested_by_weight": counts,
        "total_supports_tested": sum(counts.values()),
        "logical_failures_by_policy_and_weight": failures,
        "all_proven_successful": True,
        "workers": workers,
        "elapsed_seconds": time.perf_counter() - started,
    }


def _serialize_result(result: BeamSearchResult, runtime_seconds: float) -> dict[str, Any]:
    return {
        "syndrome_success": result.syndrome_success,
        "correction": None if result.correction is None else result.correction.copy(),
        "rounds_completed": result.rounds_completed,
        "branches_evaluated": result.branches_evaluated,
        "selected_event_count": result.selected_event_count,
        "terminal_fixed": json.dumps(result.terminal_fixed, separators=(",", ":")),
        "runtime_seconds": runtime_seconds,
    }


def _run_iid(
    output: Path,
    selected: dict[str, Any],
    *,
    seed: int,
    failure_target: int,
    max_trials: int,
    block_size: int,
    safe_skip_max_weight: int,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    code = generalized_bicycle_code("gb-254")
    graph = prepare_binary_graph(code.hz)
    all_rows: list[dict[str, Any]] = []
    policy_summaries = []
    paired_summaries = []
    for rate_index, error_rate in enumerate(RATES):
        config = _beam_config(selected["initial_iterations"], selected["beam_width"], error_rate)
        weight_rng = np.random.default_rng(_trial_seed(seed, code.name, "gb254-architecture-iid-weights", rate_index, 0))
        support_rng = np.random.default_rng(_trial_seed(seed, code.name, "gb254-architecture-iid-supports", rate_index, 0))
        cache: dict[bytes, dict[str, dict[str, Any]]] = {}
        rows: list[dict[str, Any]] = []
        failures = {policy: 0 for policy in SELECTORS}
        trials = decoded_candidates = skipped_safe = cache_hits = 0
        reached_target = False
        while trials < max_trials and not reached_target:
            current_block = min(block_size, max_trials - trials)
            weights = weight_rng.binomial(code.n, error_rate, size=current_block)
            offsets = np.flatnonzero(weights > safe_skip_max_weight)
            previous_offset = -1
            for offset in offsets:
                skipped_safe += int(offset - previous_offset - 1)
                previous_offset = int(offset)
                trial = trials + int(offset)
                weight = int(weights[offset])
                error = np.zeros(code.n, dtype=np.uint8)
                error[support_rng.choice(code.n, weight, replace=False)] = 1
                syndrome = binary_syndrome(code.hz, error)
                key = syndrome.tobytes()
                cached = cache.get(key)
                cache_hit = cached is not None
                if cached is None:
                    _, results, timings = run_prepared_binary_beam_search_many(
                        graph,
                        syndrome,
                        selectors=SELECTORS,
                        config=config,
                    )
                    cached = {policy: _serialize_result(results[policy], timings[policy]) for policy in SELECTORS}
                    cache[key] = cached
                else:
                    cache_hits += 1
                decoded_candidates += 1
                for policy in SELECTORS:
                    result = cached[policy]
                    logical_success = _logical_success(code, error, result["correction"])
                    failures[policy] += int(not logical_success)
                    rows.append(
                        {
                            "rate_index": rate_index,
                            "error_rate": error_rate,
                            "trial": trial,
                            "error_weight": weight,
                            "syndrome_weight": int(syndrome.sum()),
                            "policy": policy,
                            "logical_success": logical_success,
                            "logical_failure": not logical_success,
                            "syndrome_success": result["syndrome_success"],
                            "rounds_completed": result["rounds_completed"],
                            "branches_evaluated": result["branches_evaluated"],
                            "selected_event_count": result["selected_event_count"],
                            "terminal_fixed": result["terminal_fixed"],
                            "runtime_seconds": result["runtime_seconds"],
                            "syndrome_cache_hit": cache_hit,
                        }
                    )
                if min(failures.values()) >= failure_target:
                    trials = trial + 1
                    reached_target = True
                    break
            if not reached_target:
                skipped_safe += int(current_block - previous_offset - 1)
                trials += current_block
                if trials % (10 * block_size) == 0:
                    print(
                        f"iid p={error_rate:.4g}: {trials:,} trials, failures={failures}, "
                        f"decoded={decoded_candidates:,}, unique syndromes={len(cache):,}",
                        flush=True,
                    )
        if not reached_target:
            raise RuntimeError(f"p={error_rate}: did not reach {failure_target} failures per policy")

        paired = _summarize_paired_rows([{**row, "sample_index": row["trial"]} for row in rows])
        paired_summaries.append(
            {
                "rate_index": rate_index,
                "error_rate": error_rate,
                "trials": trials,
                "decoded_candidate_trials": decoded_candidates,
                "safe_skipped_trials": skipped_safe,
                "unique_syndromes": len(cache),
                "cache_hits": cache_hits,
                "stopping_passed": min(failures.values()) >= failure_target,
                **paired,
            }
        )
        for policy in SELECTORS:
            failure_count = failures[policy]
            low, high = _wilson(failure_count, trials)
            policy_rows = [row for row in rows if row["policy"] == policy]
            policy_summaries.append(
                {
                    "rate_index": rate_index,
                    "error_rate": error_rate,
                    "policy": policy,
                    "trials": trials,
                    "logical_failures": failure_count,
                    "logical_error_rate": failure_count / trials,
                    "logical_error_ci95_low": low,
                    "logical_error_ci95_high": high,
                    "logical_to_physical_ratio": failure_count / trials / error_rate,
                    "syndrome_failures": sum(not row["syndrome_success"] for row in policy_rows),
                    "mean_branches_per_iid_trial": sum(row["branches_evaluated"] for row in policy_rows) / trials,
                    "candidate_mean_branches": float(np.mean([row["branches_evaluated"] for row in policy_rows])),
                    "candidate_p99_branches": float(np.quantile([row["branches_evaluated"] for row in policy_rows], 0.99)),
                }
            )
        all_rows.extend(rows)
        print(f"iid p={error_rate:.4g}: complete at {trials:,}; failures={failures}; discordant={paired['discordant_outcomes']}", flush=True)
    _write_csv_gzip(output / "iid_runs.csv.gz", all_rows)
    (output / "iid_policy_summary.json").write_text(json.dumps(policy_summaries, indent=2, sort_keys=True) + "\n")
    (output / "iid_paired_summary.json").write_text(json.dumps(paired_summaries, indent=2, sort_keys=True) + "\n")
    return all_rows, policy_summaries, paired_summaries


def run(
    output: Path,
    *,
    seed: int,
    screen_per_weight: int,
    failure_target: int,
    max_trials: int,
    block_size: int,
    safe_skip_max_weight: int,
    validation_workers: int,
) -> dict[str, Any]:
    if output.exists() and any(output.iterdir()):
        raise FileExistsError(f"output directory is not empty: {output}")
    output.mkdir(parents=True)
    started = time.perf_counter()
    selected, screen_summaries = _run_screen(output, seed=seed, per_weight=screen_per_weight)
    print(f"selected configuration: {selected['config_name']}", flush=True)
    validation = _validate_safe_skip(selected, maximum_weight=safe_skip_max_weight, workers=validation_workers)
    (output / "safe_weight_validation.json").write_text(json.dumps(validation, indent=2, sort_keys=True) + "\n")
    _, policy_summaries, paired_summaries = _run_iid(
        output,
        selected,
        seed=seed,
        failure_target=failure_target,
        max_trials=max_trials,
        block_size=block_size,
        safe_skip_max_weight=safe_skip_max_weight,
    )
    code = generalized_bicycle_code("gb-254")
    manifest = {
        "schema_version": 1,
        "name": "gb254-earlier-branch-wider-beam-policy-comparison",
        "question": "Does earlier branching with a wider beam distinguish message-sign-change branching from signed-LLR accumulation on GB-254?",
        "code": code.validation_record(),
        "selectors": {"paper": PAPER_POLICY, "gb254_diagnostic_leader": LEADER_POLICY},
        "screening": {
            "population": "balanced deterministic challenge set; not an iid logical-error-rate estimate",
            "weights": list(SCREEN_WEIGHTS),
            "supports_per_weight": screen_per_weight,
            "paired_errors": len(SCREEN_WEIGHTS) * screen_per_weight,
            "configs": [dict(zip(("config_name", "initial_iterations", "beam_width", "selectable"), row)) for row in SCREEN_CONFIGS],
            "selection_rule": "maximize discordant logical outcomes, then terminal-path differences, then beam width, then earlier branching",
            "selected_config": selected,
            "summaries": screen_summaries,
        },
        "fixed_beam_settings": {
            "iterations_per_round": 20,
            "max_rounds": 10,
            "clip": None,
            "update_rule": "min_sum",
            "path_pruning": "signed-LLR reliability sum for both selectors",
            "first_syndrome_valid_result": True,
        },
        "iid_campaign": {
            "rates": list(RATES),
            "failure_target_per_policy": failure_target,
            "stopping": "first common trial at which both policies have at least the target logical failures",
            "maximum_trials_per_rate": max_trials,
            "block_size": block_size,
            "paired": True,
            "noise_model": "independent binary X errors; perfect syndrome (code capacity)",
            "event_driven_sampling": f"all errors through weight {safe_skip_max_weight} skipped only after exhaustive proof of success for both policies",
            "policy_summaries": policy_summaries,
            "paired_summaries": paired_summaries,
        },
        "safe_weight_validation": validation,
        "seed": seed,
        "elapsed_seconds": time.perf_counter() - started,
        "provenance": environment_provenance(),
    }
    manifest_path = output / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    artifacts = tuple(path for path in output.iterdir() if path.is_file() and path.name != "_COMPLETE.json")
    (output / "_COMPLETE.json").write_text(
        json.dumps(
            {"artifacts": {path.name: {"sha256": _sha256(path), "bytes": path.stat().st_size} for path in sorted(artifacts)}},
            indent=2,
            sort_keys=True,
        )
        + "\n"
    )
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "results/gb254_beam_architecture_sweep")
    parser.add_argument("--seed", type=int, default=20261014)
    parser.add_argument("--screen-per-weight", type=int, default=15)
    parser.add_argument("--failure-target", type=int, default=50)
    parser.add_argument("--max-trials", type=int, default=2_000_000_000)
    parser.add_argument("--block-size", type=int, default=1_000_000)
    parser.add_argument("--safe-skip-max-weight", type=int, default=3)
    parser.add_argument("--validation-workers", type=int, default=min(8, os.cpu_count() or 1))
    args = parser.parse_args()
    if min(args.screen_per_weight, args.failure_target, args.max_trials, args.block_size, args.validation_workers) < 1:
        parser.error("all count arguments must be positive")
    manifest = run(
        args.output,
        seed=args.seed,
        screen_per_weight=args.screen_per_weight,
        failure_target=args.failure_target,
        max_trials=args.max_trials,
        block_size=args.block_size,
        safe_skip_max_weight=args.safe_skip_max_weight,
        validation_workers=args.validation_workers,
    )
    print(json.dumps({"manifest": str(args.output / "manifest.json"), "selected": manifest["screening"]["selected_config"]}, indent=2))


if __name__ == "__main__":
    main()
