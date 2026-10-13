"""Exhaustively evaluate 4D-toric and X-cube half-stabilizer errors."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import shutil
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np

from adversarial_errors.batch import batched_binary_traces, batched_bp4_traces
from adversarial_errors.codes import b1_lifted_product_code, four_dimensional_toric_code, x_cube_code
from adversarial_errors.diagnostics import bp4_sector_llr, build_marginal_diagnostic_vector, rank_support_score
from adversarial_errors.experiments import environment_provenance
from adversarial_errors.pairs import eligible_stabilizers, make_adversarial_pair

ROOT = Path(__file__).resolve().parents[1]
WINDOWS = (6, 20)
LOW_IS_SUPPORT = {"abs_time_mean", "lag_two_residual"}
SCORE_TYPES = {
    "abs_time_mean": "component",
    "mean_absolute": "component",
    "rms_deviation": "component",
    "period_two_amplitude": "component",
    "sign_flip_rate": "component",
    "lag_two_residual": "component",
    "ambiguity": "group",
    "oscillation": "group",
    "periodicity": "group",
    "composite": "composite",
}


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _score_vectors(trace: np.ndarray, window: int) -> dict[str, np.ndarray]:
    vector = build_marginal_diagnostic_vector(trace, window)
    scores = {name: vector.raw[:, index] for index, name in enumerate(vector.feature_names)}
    scores.update({name: vector.group_scores[:, index] for index, name in enumerate(vector.group_names)})
    scores["composite"] = vector.composite
    return scores


def _full_css_syndrome(code: Any, sector: str, binary_syndrome: np.ndarray) -> np.ndarray:
    if sector == "x":
        return np.concatenate([np.zeros(code.hx.shape[0], dtype=np.uint8), binary_syndrome])
    return np.concatenate([binary_syndrome, np.zeros(code.hz.shape[0], dtype=np.uint8)])


def _aggregate_summary(aggregate: dict[tuple[str, int, str], dict[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for (decoder, window, score_name), values in sorted(aggregate.items()):
        count = int(values["count"])
        margins = np.asarray(values["margins"], dtype=np.float64)
        result[f"{decoder}/window_{window}/{score_name}"] = {
            "instances": count,
            "strict_recovery_count": int(values["strict"]),
            "strict_recovery_rate": float(values["strict"] / count),
            "mean_directed_auroc": float(values["auroc"] / count),
            "mean_retention_auroc": float(values["retention"] / count),
            "mean_precision_at_weight": float(values["precision"] / count),
            "minimum_directed_auroc": float(values["min_auroc"]),
            "minimum_precision_at_weight": float(values["min_precision"]),
            "median_separation_margin": float(np.median(margins)),
            "minimum_separation_margin": float(margins.min()),
        }
    return result


def _run_case(
    output: Path,
    *,
    code: Any,
    sector: str,
    batch_size: int,
    limit: int | None,
) -> dict[str, Any]:
    case_dir = output / f"{code.name}-{sector}"
    complete_path = case_dir / "_COMPLETE.json"
    if complete_path.exists() and limit is None:
        return json.loads((case_dir / "summary.json").read_text())
    if case_dir.exists():
        shutil.rmtree(case_dir)
    shard_dir = case_dir / "trace_shards"
    shard_dir.mkdir(parents=True)

    checks = code.hx if sector == "x" else code.hz
    opposing = code.hz if sector == "x" else code.hx
    pair_rows: list[dict[str, Any]] = []
    unique_binary: list[np.ndarray] = []
    unique_full: list[np.ndarray] = []
    syndrome_indices: dict[bytes, int] = {}
    for stabilizer_index in eligible_stabilizers(code, sector):
        weight = int(checks[stabilizer_index].sum())
        split_count = math.comb(weight, weight // 2) // 2
        for split_index in range(split_count):
            if limit is not None and len(pair_rows) >= limit:
                break
            pair = make_adversarial_pair(
                code,
                sector=sector,
                stabilizer_index=stabilizer_index,
                selection="exhaustive",
                selection_index=split_index,
                error_rate=0.05,
            )
            key = pair.syndrome.tobytes()
            if key not in syndrome_indices:
                syndrome_indices[key] = len(unique_binary)
                unique_binary.append(np.asarray(pair.syndrome))
                unique_full.append(_full_css_syndrome(code, sector, pair.syndrome))
            trace_index = syndrome_indices[key]
            shard_index, trace_offset = divmod(trace_index, batch_size)
            support = tuple(sorted(pair.first_support + pair.complement_support))
            pair_rows.append(
                {
                    "pair_index": len(pair_rows),
                    "code": code.name,
                    "sector": sector,
                    "check_weight": len(support),
                    "stabilizer_index": stabilizer_index,
                    "split_index": split_index,
                    "first_support": " ".join(map(str, pair.first_support)),
                    "complement_support": " ".join(map(str, pair.complement_support)),
                    "stabilizer_support": " ".join(map(str, support)),
                    "pair_hash": pair.pair_hash,
                    "equal_posterior": pair.equal_posterior,
                    "proof_all": all(pair.proof.values()),
                    "unique_syndrome_index": trace_index,
                    "trace_shard": shard_index,
                    "trace_offset": trace_offset,
                }
            )
        if limit is not None and len(pair_rows) >= limit:
            break

    if len({row["pair_hash"] for row in pair_rows}) != len(pair_rows):
        raise AssertionError("pair hashes are not unique")
    if not all(row["equal_posterior"] and row["proof_all"] for row in pair_rows):
        raise AssertionError("one or more exhaustive pairs failed validation")
    pair_by_trace: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for row in pair_rows:
        pair_by_trace[int(row["unique_syndrome_index"])].append(row)

    pair_path = case_dir / "pairs.csv"
    with pair_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(pair_rows[0]))
        writer.writeheader()
        writer.writerows(pair_rows)

    metrics_path = case_dir / "metrics.csv"
    metric_fields = [
        "pair_index", "code", "sector", "check_weight", "stabilizer_index", "split_index",
        "unique_syndrome_index", "trace_shard", "trace_offset", "decoder", "window", "score_name",
        "score_type", "expected_direction", "retention_auroc", "directed_auroc", "precision_at_weight",
        "strict_separation", "separation_margin", "support_mean", "outside_mean", "support_minimum",
        "outside_maximum",
    ]
    aggregate: dict[tuple[str, int, str], dict[str, Any]] = {}
    shard_paths: list[Path] = []
    with metrics_path.open("w", newline="", encoding="utf-8") as metric_handle:
        writer = csv.DictWriter(metric_handle, fieldnames=metric_fields)
        writer.writeheader()
        for start in range(0, len(unique_binary), batch_size):
            stop = min(start + batch_size, len(unique_binary))
            binary_syndromes = np.stack(unique_binary[start:stop])
            full_syndromes = np.stack(unique_full[start:stop])
            binary = batched_binary_traces(opposing, binary_syndromes, iterations=20, error_rate=0.05, clip=50.0)
            bp4 = batched_bp4_traces(code.pauli_checks, full_syndromes, iterations=20, error_rate=0.05, clip=50.0)
            bp4_scalar = np.stack([bp4_sector_llr(trace, sector) for trace in bp4.trace])
            derived: dict[str, np.ndarray] = {}
            for window in WINDOWS:
                derived[f"binary_abs_time_mean_w{window}"] = np.abs(binary.trace[:, -window:].mean(axis=1))
                derived[f"binary_mean_absolute_w{window}"] = np.abs(binary.trace[:, -window:]).mean(axis=1)
                derived[f"bp4_abs_time_mean_w{window}"] = np.abs(bp4_scalar[:, -window:].mean(axis=1))
                derived[f"bp4_mean_absolute_w{window}"] = np.abs(bp4_scalar[:, -window:]).mean(axis=1)
            shard_index = start // batch_size
            shard_path = shard_dir / f"shard-{shard_index:03d}.npz"
            np.savez_compressed(
                shard_path,
                unique_syndrome_index=np.arange(start, stop, dtype=np.int64),
                binary_syndrome=binary_syndromes,
                bp4_syndrome=full_syndromes,
                binary_llr=binary.trace,
                bp4_log_weights=bp4.trace,
                bp4_sector_llr=bp4_scalar,
                binary_first_syndrome_match=binary.first_syndrome_match,
                binary_final_syndrome_match=binary.final_syndrome_match,
                binary_clipped_events=binary.clipped_events,
                bp4_first_syndrome_match=bp4.first_syndrome_match,
                bp4_final_syndrome_match=bp4.final_syndrome_match,
                bp4_clipped_events=bp4.clipped_events,
                **derived,
            )
            shard_paths.append(shard_path)

            for local_index in range(stop - start):
                trace_index = start + local_index
                scalar_traces = {
                    "binary": binary.trace[local_index],
                    "bp4": bp4_scalar[local_index],
                }
                for pair_row in pair_by_trace[trace_index]:
                    support = np.fromstring(str(pair_row["stabilizer_support"]), sep=" ", dtype=np.int64)
                    for decoder, scalar_trace in scalar_traces.items():
                        for window in WINDOWS:
                            for score_name, raw_score in _score_vectors(scalar_trace, window).items():
                                raw_ranking = rank_support_score(raw_score, support)
                                direction = "low" if score_name in LOW_IS_SUPPORT else "high"
                                directed = -raw_score if direction == "low" else raw_score
                                ranking = rank_support_score(directed, support)
                                writer.writerow(
                                    {
                                        **{key: pair_row[key] for key in (
                                            "pair_index", "code", "sector", "check_weight", "stabilizer_index",
                                            "split_index", "unique_syndrome_index", "trace_shard", "trace_offset",
                                        )},
                                        "decoder": decoder,
                                        "window": window,
                                        "score_name": score_name,
                                        "score_type": SCORE_TYPES[score_name],
                                        "expected_direction": direction,
                                        "retention_auroc": max(raw_ranking.auroc, 1.0 - raw_ranking.auroc),
                                        "directed_auroc": ranking.auroc,
                                        "precision_at_weight": ranking.precision_at_support_size,
                                        "strict_separation": ranking.strict_separation,
                                        "separation_margin": ranking.separation_margin,
                                        "support_mean": ranking.support_mean,
                                        "outside_mean": ranking.outside_mean,
                                        "support_minimum": ranking.support_minimum,
                                        "outside_maximum": ranking.outside_maximum,
                                    }
                                )
                                key = (decoder, window, score_name)
                                stats = aggregate.setdefault(
                                    key,
                                    {"count": 0, "strict": 0, "auroc": 0.0, "retention": 0.0, "precision": 0.0,
                                     "min_auroc": 1.0, "min_precision": 1.0, "margins": []},
                                )
                                stats["count"] += 1
                                stats["strict"] += int(ranking.strict_separation)
                                stats["auroc"] += ranking.auroc
                                stats["retention"] += max(raw_ranking.auroc, 1.0 - raw_ranking.auroc)
                                stats["precision"] += ranking.precision_at_support_size
                                stats["min_auroc"] = min(stats["min_auroc"], ranking.auroc)
                                stats["min_precision"] = min(stats["min_precision"], ranking.precision_at_support_size)
                                stats["margins"].append(ranking.separation_margin)
            print(
                f"{code.name}/{sector}: decoded and scored {stop}/{len(unique_binary)} unique syndromes "
                f"({len(pair_rows)} exhaustive pairs)",
                flush=True,
            )

    summary = {
        "code": code.name,
        "sector": sector,
        "check_weights": sorted(set(int(value) for value in checks.sum(axis=1))),
        "eligible_stabilizers": len(eligible_stabilizers(code, sector)),
        "pairs": len(pair_rows),
        "unique_syndromes": len(unique_binary),
        "decode_reuse_count": len(pair_rows) - len(unique_binary),
        "trace_shards": len(shard_paths),
        "metric_summaries": _aggregate_summary(aggregate),
    }
    summary_path = case_dir / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    artifacts = [pair_path, metrics_path, summary_path, *shard_paths]
    complete_path.write_text(
        json.dumps(
            {
                "artifacts": {
                    str(path.relative_to(case_dir)): {"sha256": _sha256(path), "bytes": path.stat().st_size}
                    for path in artifacts
                }
            },
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    return summary


def run(output: Path, *, batch_size: int = 128, limit: int | None = None) -> dict[str, Any]:
    output.mkdir(parents=True, exist_ok=True)
    codes = (four_dimensional_toric_code(2), x_cube_code(3), b1_lifted_product_code())
    case_summaries = [
        _run_case(output, code=code, sector=sector, batch_size=batch_size, limit=limit)
        for code in codes
        for sector in ("x", "z")
    ]
    manifest = {
        "schema_version": 1,
        "name": "even-weight-candidates-exhaustive-half-stabilizer-sweep",
        "codes": [code.validation_record() for code in codes],
        "population": {
            "selection": "all non-complementary half-splits of every even-weight X/Z generator",
            "pairs": int(sum(item["pairs"] for item in case_summaries)),
            "unique_syndromes": int(sum(item["unique_syndromes"] for item in case_summaries)),
            "decoder_reuse": "identical syndromes decoded once; every pair is separately validated and scored",
        },
        "decoder": {
            "names": ["binary", "bp4"],
            "error_rate": 0.05,
            "iterations": 20,
            "clip": 50.0,
            "damping": 0.0,
            "schedule": "parallel",
            "early_stopping": False,
            "bp4_scalar": "CSS sector LLR: log P(no sector component) - log P(sector component)",
            "batching_validation": "tests/test_batch.py compares batched and single-decoder traces",
        },
        "diagnostic": {
            "windows": list(WINDOWS),
            "support_target": "full stabilizer support (selected half union complementary half)",
            "score_direction": {name: ("low" if name in LOW_IS_SUPPORT else "high") for name in SCORE_TYPES},
            "strict_success": "minimum directed support score exceeds maximum outside score by more than 1e-12",
        },
        "cases": case_summaries,
        "provenance": environment_provenance(),
    }
    manifest_path = output / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "results/even_weight_candidates")
    parser.add_argument("--batch-size", type=int, default=128)
    parser.add_argument("--limit", type=int, help="development-only per-case pair limit")
    arguments = parser.parse_args()
    manifest = run(arguments.output, batch_size=arguments.batch_size, limit=arguments.limit)
    print(json.dumps({"manifest": str(arguments.output / "manifest.json"), **manifest["population"]}, indent=2))


if __name__ == "__main__":
    main()
