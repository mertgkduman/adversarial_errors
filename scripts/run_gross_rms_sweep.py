"""Run an exhaustive Gross-code half-stabilizer support-ranking sweep."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np

from adversarial_errors.algebra import stable_array_hash
from adversarial_errors.bp import BinaryBPConfig, run_binary_bp
from adversarial_errors.codes import bb_code
from adversarial_errors.diagnostics import rank_support_score, tail_score_vectors
from adversarial_errors.experiments import environment_provenance
from adversarial_errors.pairs import eligible_stabilizers, make_adversarial_pair


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def summarize(rows: list[dict[str, Any]], primary_window: int) -> dict[str, Any]:
    grouped: dict[tuple[int, str], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[(int(row["window"]), str(row["metric"]))].append(row)
    metrics: dict[str, Any] = {}
    for (window, metric), group in sorted(grouped.items()):
        exact = np.asarray([bool(row["strict_separation"]) for row in group])
        precision = np.asarray([float(row["precision_at_weight"]) for row in group])
        auroc = np.asarray([float(row["auroc"]) for row in group])
        margin = np.asarray([float(row["separation_margin"]) for row in group])
        metrics[f"window_{window}/{metric}"] = {
            "instances": len(group),
            "strict_support_recovery_count": int(exact.sum()),
            "strict_support_recovery_rate": float(exact.mean()),
            "mean_precision_at_weight": float(precision.mean()),
            "minimum_precision_at_weight": float(precision.min()),
            "mean_auroc": float(auroc.mean()),
            "minimum_auroc": float(auroc.min()),
            "median_separation_margin": float(np.median(margin)),
            "minimum_separation_margin": float(margin.min()),
        }
    return {
        "primary_metric": f"window_{primary_window}/rms_deviation",
        "metric_summaries": metrics,
    }


def run(output: Path, *, limit: int | None = None) -> dict[str, Any]:
    output.mkdir(parents=True, exist_ok=True)
    code = bb_code(144)
    stabilizers = eligible_stabilizers(code, "x")
    iterations = 20
    windows = (4, 6, 10, 20)
    primary_window = 6
    config = BinaryBPConfig(iterations=iterations, clip=50.0, damping=0.0, trace_mode="full")
    pairs: list[tuple[int, int]] = []
    for stabilizer_index in stabilizers:
        weight = int(code.hx[stabilizer_index].sum())
        split_count = math.comb(weight, weight // 2) // 2
        pairs.extend((stabilizer_index, split_index) for split_index in range(split_count))
    if limit is not None:
        pairs = pairs[:limit]

    traces = np.empty((len(pairs), iterations, code.n), dtype=np.float64)
    support_masks = np.zeros((len(pairs), code.n), dtype=np.uint8)
    syndromes = np.empty((len(pairs), code.hz.shape[0]), dtype=np.uint8)
    stabilizer_indices = np.empty(len(pairs), dtype=np.int64)
    split_indices = np.empty(len(pairs), dtype=np.int64)
    pair_hashes: list[str] = []
    rows: list[dict[str, Any]] = []

    for instance_index, (stabilizer_index, split_index) in enumerate(pairs):
        pair = make_adversarial_pair(
            code,
            sector="x",
            stabilizer_index=stabilizer_index,
            selection="exhaustive",
            selection_index=split_index,
            error_rate=0.05,
        )
        result = run_binary_bp(code.hz, pair.syndrome, error_rate=0.05, config=config)
        assert result.trace is not None
        trace = np.asarray(result.trace)
        support = np.asarray(sorted(pair.first_support + pair.complement_support), dtype=np.int64)
        traces[instance_index] = trace
        support_masks[instance_index, support] = 1
        syndromes[instance_index] = pair.syndrome
        stabilizer_indices[instance_index] = stabilizer_index
        split_indices[instance_index] = split_index
        pair_hashes.append(pair.pair_hash)
        trace_hash = stable_array_hash(trace)
        for window in windows:
            for metric, score in tail_score_vectors(trace, window).items():
                ranking = rank_support_score(score, support)
                rows.append(
                    {
                        "instance_index": instance_index,
                        "stabilizer_index": stabilizer_index,
                        "split_index": split_index,
                        "pair_hash": pair.pair_hash,
                        "trace_hash": trace_hash,
                        "window": window,
                        "metric": metric,
                        "support_weight": ranking.support_size,
                        "support": " ".join(str(index) for index in support),
                        "top_indices": " ".join(str(index) for index in ranking.top_indices),
                        "strict_separation": ranking.strict_separation,
                        "precision_at_weight": ranking.precision_at_support_size,
                        "auroc": ranking.auroc,
                        "separation_margin": ranking.separation_margin,
                        "support_mean": ranking.support_mean,
                        "outside_mean": ranking.outside_mean,
                        "support_minimum": ranking.support_minimum,
                        "outside_maximum": ranking.outside_maximum,
                        "clipped_events": result.clipped_events,
                        "first_syndrome_match": result.first_syndrome_match,
                        "final_syndrome_match": result.final_snapshot.syndrome_match,
                    }
                )
        if (instance_index + 1) % 50 == 0 or instance_index + 1 == len(pairs):
            print(f"completed {instance_index + 1}/{len(pairs)} instances", flush=True)

    if len(set(pair_hashes)) != len(pair_hashes):
        raise AssertionError("pair hashes must be unique")
    unique_syndromes = len({row.tobytes() for row in syndromes})
    metrics_path = output / "instance_metrics.csv"
    traces_path = output / "traces.npz"
    summary_path = output / "summary.json"
    manifest_path = output / "manifest.json"
    write_csv(metrics_path, rows)
    np.savez_compressed(
        traces_path,
        binary_llr=traces,
        support_mask=support_masks,
        syndrome=syndromes,
        stabilizer_index=stabilizer_indices,
        split_index=split_indices,
        pair_hash=np.asarray(pair_hashes),
    )
    summary = summarize(rows, primary_window)
    summary.update(
        {
            "instances": len(pairs),
            "eligible_stabilizers": len(stabilizers),
            "splits_per_stabilizer": 10,
            "unique_pair_hashes": len(set(pair_hashes)),
            "unique_syndromes": unique_syndromes,
        }
    )
    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    manifest = {
        "schema_version": 1,
        "name": "gross-144-exhaustive-x-rms-support-ranking",
        "code": code.validation_record(),
        "population": {
            "sector": "x",
            "stabilizer_indices": list(stabilizers),
            "all_noncomplementary_half_splits": True,
            "instances": len(pairs),
        },
        "decoder": {
            "name": "binary",
            "error_rate": 0.05,
            "iterations": iterations,
            "clip": 50.0,
            "damping": 0.0,
            "trace_mode": "full",
            "llr_sign": "log(P(bit=0)/P(bit=1)); negative favors an error",
        },
        "diagnostic": {
            "windows": list(windows),
            "primary_window": primary_window,
            "score_direction": "descending; larger values are predicted support",
            "strict_success": "minimum support score exceeds maximum outside-support score by more than 1e-12",
            "support_target": "full selected stabilizer support",
        },
        "summary": summary,
        "provenance": environment_provenance(),
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    manifest["artifacts"] = {
        path.name: {"sha256": sha256(path), "bytes": path.stat().st_size}
        for path in (metrics_path, traces_path, summary_path)
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("results/gross_rms_sweep"))
    parser.add_argument("--limit", type=int)
    arguments = parser.parse_args()
    manifest = run(arguments.output, limit=arguments.limit)
    print(json.dumps({"manifest": str(arguments.output / "manifest.json"), "instances": manifest["summary"]["instances"]}, indent=2))


if __name__ == "__main__":
    main()
