#!/usr/bin/env python3
"""High-statistics 4D toric L=2 signed-LLR versus message-sign rate curve."""

from __future__ import annotations

import argparse
import csv
import gzip
import json
import math
import time
from dataclasses import asdict
from pathlib import Path
from typing import Any

import numpy as np

from adversarial_errors.algebra import binary_syndrome
from adversarial_errors.beam import BeamSearchConfig, BeamSearchResult, run_prepared_binary_beam_search_many
from adversarial_errors.codes import four_dimensional_toric_code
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
RATES = (0.005, 0.0045, 0.004, 0.0035, 0.003, 0.0025, 0.002, 0.0015, 0.001)


def _write_csv_gzip(path: Path, rows: list[dict[str, Any]]) -> None:
    with gzip.open(path, "wt", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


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


def _validate_safe_weights() -> dict[str, Any]:
    code = four_dimensional_toric_code(2)
    graph = prepare_binary_graph(code.hz)
    config = BeamSearchConfig.paper_beam8(0.001)
    failures = {policy: [] for policy in SELECTORS}
    started = time.perf_counter()
    for position in range(code.n):
        error = np.zeros(code.n, dtype=np.uint8)
        error[position] = 1
        syndrome = binary_syndrome(code.hz, error)
        _, results, _ = run_prepared_binary_beam_search_many(
            graph,
            syndrome,
            selectors=SELECTORS,
            config=config,
        )
        for policy, result in results.items():
            if not _logical_success(code, error, result.correction):
                failures[policy].append(position)
    if any(failures.values()):
        raise RuntimeError(f"cannot skip weight <= 1: {failures}")
    return {
        "maximum_weight": 1,
        "supports_tested_by_weight": {0: 1, 1: code.n},
        "total_supports_tested": code.n + 1,
        "logical_failures_by_policy": {policy: 0 for policy in SELECTORS},
        "all_proven_successful": True,
        "beam_rate_used_for_validation": 0.001,
        "min_sum_rate_invariance": "uniform min-sum priors are normalized to unit magnitude below p=0.5",
        "elapsed_seconds": time.perf_counter() - started,
    }


def _paired_summary(
    rows: list[dict[str, Any]],
    *,
    rate_index: int,
    error_rate: float,
    trials: int,
    safe_skipped_trials: int,
    decoded_candidate_trials: int,
) -> dict[str, Any]:
    grouped: dict[int, dict[str, dict[str, Any]]] = {}
    for row in rows:
        grouped.setdefault(int(row["trial"]), {})[str(row["policy"])] = row
    rescues = regressions = both_fail = candidate_both_succeed = active = path_differences = branch_differences = 0
    for policies in grouped.values():
        paper = policies[PAPER_POLICY]
        leader = policies[LEADER_POLICY]
        paper_failed = bool(paper["logical_failure"])
        leader_failed = bool(leader["logical_failure"])
        rescues += int(paper_failed and not leader_failed)
        regressions += int(not paper_failed and leader_failed)
        both_fail += int(paper_failed and leader_failed)
        candidate_both_succeed += int(not paper_failed and not leader_failed)
        active += int(paper["branches_evaluated"] > 0)
        path_differences += int(paper["terminal_fixed"] != leader["terminal_fixed"])
        branch_differences += int(paper["branches_evaluated"] != leader["branches_evaluated"])
    discordant = rescues + regressions
    return {
        "rate_index": rate_index,
        "error_rate": error_rate,
        "trials": trials,
        "decoded_candidate_trials": decoded_candidate_trials,
        "safe_skipped_trials": safe_skipped_trials,
        "leader_rescues": rescues,
        "leader_regressions": regressions,
        "net_leader_rescues": rescues - regressions,
        "discordant_outcomes": discordant,
        "both_fail": both_fail,
        "both_succeed": safe_skipped_trials + candidate_both_succeed,
        "leader_win_fraction_among_discordant": rescues / discordant if discordant else None,
        "paired_exact_p_value": _two_sided_binomial(rescues, discordant),
        "active_searches": active,
        "terminal_path_differences": path_differences,
        "branch_count_differences": branch_differences,
    }


def _policy_summaries(
    rows: list[dict[str, Any]],
    *,
    rate_index: int,
    error_rate: float,
    trials: int,
    failures: dict[str, int],
) -> list[dict[str, Any]]:
    output = []
    for policy in SELECTORS:
        group = [row for row in rows if row["policy"] == policy]
        failure_count = failures[policy]
        low, high = _wilson(failure_count, trials)
        output.append(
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
                "syndrome_failures": sum(not row["syndrome_success"] for row in group),
                "mean_branches_per_iid_trial": sum(row["branches_evaluated"] for row in group) / trials,
                "candidate_mean_branches": float(np.mean([row["branches_evaluated"] for row in group])),
                "candidate_p99_branches": float(np.quantile([row["branches_evaluated"] for row in group], 0.99)),
                "candidate_mean_runtime_seconds": float(np.mean([row["runtime_seconds"] for row in group])),
            }
        )
    return output


def _run_rates(
    output: Path,
    *,
    seed: int,
    failure_target: int,
    max_trials: int,
    block_size: int,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    code = four_dimensional_toric_code(2)
    graph = prepare_binary_graph(code.hz)
    all_rows: list[dict[str, Any]] = []
    policy_summaries: list[dict[str, Any]] = []
    paired_summaries: list[dict[str, Any]] = []
    rate_records: list[dict[str, Any]] = []
    for rate_index, error_rate in enumerate(RATES):
        config = BeamSearchConfig.paper_beam8(error_rate)
        weight_rng = np.random.default_rng(
            _trial_seed(seed, code.name, "toric4d-consistency-weights", rate_index, 0)
        )
        support_rng = np.random.default_rng(
            _trial_seed(seed, code.name, "toric4d-consistency-supports", rate_index, 0)
        )
        cache: dict[bytes, dict[str, dict[str, Any]]] = {}
        rows: list[dict[str, Any]] = []
        failures = {policy: 0 for policy in SELECTORS}
        trials = decoded_candidates = safe_skipped = cache_hits = 0
        reached_target = False
        decode_seconds = 0.0
        while trials < max_trials and not reached_target:
            current_block = min(block_size, max_trials - trials)
            weights = weight_rng.binomial(code.n, error_rate, size=current_block)
            offsets = np.flatnonzero(weights > 1)
            previous_offset = -1
            for offset in offsets:
                safe_skipped += int(offset - previous_offset - 1)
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
                    cached = {
                        policy: _serialize_result(results[policy], timings[policy])
                        for policy in SELECTORS
                    }
                    cache[key] = cached
                    decode_seconds += max(timings.values())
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
                safe_skipped += int(current_block - previous_offset - 1)
                trials += current_block
                if trials % (20 * block_size) == 0:
                    print(
                        f"p={error_rate:.4g}: {trials:,} trials, failures={failures}, "
                        f"decoded={decoded_candidates:,}",
                        flush=True,
                    )
        if not reached_target:
            raise RuntimeError(
                f"p={error_rate}: failures={failures} after {max_trials:,}; target={failure_target}"
            )
        paired = _paired_summary(
            rows,
            rate_index=rate_index,
            error_rate=error_rate,
            trials=trials,
            safe_skipped_trials=safe_skipped,
            decoded_candidate_trials=decoded_candidates,
        )
        policies = _policy_summaries(
            rows,
            rate_index=rate_index,
            error_rate=error_rate,
            trials=trials,
            failures=failures,
        )
        paired_summaries.append(paired)
        policy_summaries.extend(policies)
        rate_records.append(
            {
                "rate_index": rate_index,
                "error_rate": error_rate,
                "trials": trials,
                "failure_counts": failures,
                "stopping_passed": min(failures.values()) >= failure_target,
                "decoded_candidate_trials": decoded_candidates,
                "safe_skipped_trials": safe_skipped,
                "unique_syndromes": len(cache),
                "cache_hits": cache_hits,
                "unique_decode_wall_seconds": decode_seconds,
            }
        )
        all_rows.extend(rows)
        print(
            f"p={error_rate:.4g}: complete at {trials:,}; failures={failures}; "
            f"rescues/regressions={paired['leader_rescues']}/{paired['leader_regressions']}",
            flush=True,
        )
    _write_csv_gzip(output / "runs.csv.gz", all_rows)
    (output / "policy_summary.json").write_text(
        json.dumps(policy_summaries, indent=2, sort_keys=True) + "\n"
    )
    (output / "paired_summary.json").write_text(
        json.dumps(paired_summaries, indent=2, sort_keys=True) + "\n"
    )
    return all_rows, policy_summaries, paired_summaries, rate_records


def run(
    output: Path,
    *,
    seed: int,
    failure_target: int,
    max_trials: int,
    block_size: int,
) -> dict[str, Any]:
    if output.exists() and any(output.iterdir()):
        raise FileExistsError(f"output directory is not empty: {output}")
    output.mkdir(parents=True)
    started = time.perf_counter()
    validation = _validate_safe_weights()
    (output / "safe_weight_validation.json").write_text(
        json.dumps(validation, indent=2, sort_keys=True) + "\n"
    )
    _, policy_summaries, paired_summaries, rate_records = _run_rates(
        output,
        seed=seed,
        failure_target=failure_target,
        max_trials=max_trials,
        block_size=block_size,
    )
    pooled_rescues = sum(row["leader_rescues"] for row in paired_summaries)
    pooled_regressions = sum(row["leader_regressions"] for row in paired_summaries)
    code = four_dimensional_toric_code(2)
    config = BeamSearchConfig.paper_beam8(RATES[0])
    manifest = {
        "schema_version": 1,
        "name": "toric4d-l2-beam-policy-rate-consistency",
        "question": "Is the 4D toric L=2 message-sign branch-selector advantage consistent as the physical X-error rate decreases?",
        "code": code.validation_record(),
        "selectors": {"paper": PAPER_POLICY, "half_stabilizer_leader": LEADER_POLICY},
        "rates": list(RATES),
        "failure_target_per_policy": failure_target,
        "beam": {
            **asdict(config),
            "error_rate": "set by rate point",
            "configuration_name": "beam8_230iters",
            "path_pruning": "signed-LLR reliability sum for both selectors",
            "warm_start": "final error-to-detector messages from parent path",
        },
        "sampling": {
            "paired": True,
            "seed": seed,
            "noise_model": "independent binary X errors; perfect syndrome (code capacity)",
            "stopping": "first common trial at which both policies have at least the target logical failures",
            "maximum_trials_per_rate": max_trials,
            "weight_stream_block_size": block_size,
            "event_driven_sampling": "binomial weights generated for every IID trial; weights 0 and 1 skipped only after exhaustive zero-failure proof",
            "syndrome_cache": "deterministic decoder outputs cached by syndrome; logical success reevaluated for every sampled physical error",
        },
        "safe_weight_validation": validation,
        "rate_records": rate_records,
        "policy_summaries": policy_summaries,
        "paired_summaries": paired_summaries,
        "pooled": {
            "paired_trials": sum(row["trials"] for row in paired_summaries),
            "leader_rescues": pooled_rescues,
            "leader_regressions": pooled_regressions,
            "net_leader_rescues": pooled_rescues - pooled_regressions,
            "discordant_outcomes": pooled_rescues + pooled_regressions,
            "leader_win_fraction_among_discordant": pooled_rescues / (pooled_rescues + pooled_regressions),
            "paired_exact_p_value": _two_sided_binomial(
                pooled_rescues,
                pooled_rescues + pooled_regressions,
            ),
            "rates_with_positive_net_rescues": sum(
                row["net_leader_rescues"] > 0 for row in paired_summaries
            ),
            "rates_with_negative_net_rescues": sum(
                row["net_leader_rescues"] < 0 for row in paired_summaries
            ),
            "rates_tied": sum(row["net_leader_rescues"] == 0 for row in paired_summaries),
        },
        "elapsed_seconds": time.perf_counter() - started,
        "provenance": environment_provenance(),
    }
    manifest_path = output / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    artifacts = tuple(
        path for path in output.iterdir() if path.is_file() and path.name != "_COMPLETE.json"
    )
    (output / "_COMPLETE.json").write_text(
        json.dumps(
            {
                "artifacts": {
                    path.name: {"sha256": _sha256(path), "bytes": path.stat().st_size}
                    for path in sorted(artifacts)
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
        default=ROOT / "results/toric4d_policy_consistency",
    )
    parser.add_argument("--seed", type=int, default=20261014)
    parser.add_argument("--failure-target", type=int, default=200)
    parser.add_argument("--max-trials", type=int, default=100_000_000)
    parser.add_argument("--block-size", type=int, default=100_000)
    args = parser.parse_args()
    if min(args.failure_target, args.max_trials, args.block_size) < 1:
        parser.error("failure target, maximum trials, and block size must be positive")
    manifest = run(
        args.output,
        seed=args.seed,
        failure_target=args.failure_target,
        max_trials=args.max_trials,
        block_size=args.block_size,
    )
    print(json.dumps({"manifest": str(args.output / "manifest.json"), **manifest["pooled"]}, indent=2))


if __name__ == "__main__":
    main()
