"""Evaluate a fixed marginal-dynamics feature vector on retained BP traces."""

from __future__ import annotations

import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np

from adversarial_errors.diagnostics import (
    build_marginal_diagnostic_vector,
    rank_support_score,
)
from adversarial_errors.experiments import environment_provenance

ROOT = Path(__file__).resolve().parents[1]
EXISTING_RUNS = (
    ROOT / "results/baseline/01-surface-d3-x",
    ROOT / "results/distance7/01-surface-d7-x",
    ROOT / "results/baseline/02-color-d3-x",
    ROOT / "results/distance7/02-color-d7-x",
    ROOT / "results/distance11/01-color-d11-x",
    ROOT / "results/baseline/03-bb-72-x",
    ROOT / "results/baseline/04-gross-144-x",
)
WINDOWS = (6, 20)
LOW_IS_SUPPORT = {"abs_time_mean", "lag_two_residual"}


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _safe_name(name: str) -> str:
    return name.replace("-", "_")


def _evaluation_rows(
    *,
    population: str,
    code: str,
    instance_index: int,
    stabilizer_index: int,
    split_index: int,
    trace: np.ndarray,
    support: np.ndarray,
    window: int,
) -> tuple[list[dict[str, Any]], dict[str, np.ndarray]]:
    vector = build_marginal_diagnostic_vector(trace, window)
    scores: list[tuple[str, str, str, np.ndarray]] = []
    for feature_index, feature_name in enumerate(vector.feature_names):
        direction = "low" if feature_name in LOW_IS_SUPPORT else "high"
        scores.append((feature_name, "component", direction, vector.raw[:, feature_index]))
    for group_index, group_name in enumerate(vector.group_names):
        scores.append((group_name, "group", "high", vector.group_scores[:, group_index]))
    scores.append(("composite", "composite", "high", vector.composite))

    rows: list[dict[str, Any]] = []
    for score_name, score_type, direction, raw_score in scores:
        raw_ranking = rank_support_score(raw_score, support)
        directed_score = -raw_score if direction == "low" else raw_score
        directed_ranking = rank_support_score(directed_score, support)
        rows.append(
            {
                "population": population,
                "code": code,
                "instance_index": instance_index,
                "stabilizer_index": stabilizer_index,
                "split_index": split_index,
                "window": window,
                "score_name": score_name,
                "score_type": score_type,
                "expected_direction": direction,
                "retention_auroc": max(raw_ranking.auroc, 1.0 - raw_ranking.auroc),
                "directed_auroc": directed_ranking.auroc,
                "precision_at_weight": directed_ranking.precision_at_support_size,
                "strict_separation": directed_ranking.strict_separation,
                "separation_margin": directed_ranking.separation_margin,
                "support_weight": directed_ranking.support_size,
            }
        )
    arrays = {
        "raw": vector.raw,
        "directed": vector.directed_percentiles,
        "groups": vector.group_scores,
        "composite": vector.composite,
    }
    return rows, arrays


def _summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    grouped: dict[tuple[str, int, str], list[dict[str, Any]]] = defaultdict(list)
    per_code: dict[tuple[str, int], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[(str(row["population"]), int(row["window"]), str(row["score_name"]))].append(row)
        if row["population"] == "existing_primary" and row["score_name"] == "composite":
            per_code[(str(row["code"]), int(row["window"]))].append(row)

    aggregates: dict[str, Any] = {}
    for (population, window, score_name), group in sorted(grouped.items()):
        aggregates[f"{population}/window_{window}/{score_name}"] = {
            "instances": len(group),
            "mean_retention_auroc": float(np.mean([float(row["retention_auroc"]) for row in group])),
            "mean_directed_auroc": float(np.mean([float(row["directed_auroc"]) for row in group])),
            "mean_precision_at_weight": float(np.mean([float(row["precision_at_weight"]) for row in group])),
            "strict_recovery_count": int(sum(bool(row["strict_separation"]) for row in group)),
            "strict_recovery_rate": float(np.mean([bool(row["strict_separation"]) for row in group])),
            "median_separation_margin": float(np.median([float(row["separation_margin"]) for row in group])),
        }

    existing_composite = {
        f"{code}/window_{window}": {
            "strict_separation": bool(group[0]["strict_separation"]),
            "precision_at_weight": float(group[0]["precision_at_weight"]),
            "directed_auroc": float(group[0]["directed_auroc"]),
            "separation_margin": float(group[0]["separation_margin"]),
        }
        for (code, window), group in sorted(per_code.items())
    }
    component_names = (
        "abs_time_mean",
        "mean_absolute",
        "rms_deviation",
        "period_two_amplitude",
        "sign_flip_rate",
        "lag_two_residual",
    )
    winners: dict[str, Any] = {}
    for population in ("existing_primary", "gross_sweep"):
        for window in WINDOWS:
            values = {
                name: aggregates[f"{population}/window_{window}/{name}"]["mean_retention_auroc"]
                for name in component_names
            }
            best_value = max(values.values())
            winners[f"{population}/window_{window}"] = {
                "metrics": [name for name, value in values.items() if np.isclose(value, best_value)],
                "mean_retention_auroc": best_value,
            }
    return {
        "aggregate_metrics": aggregates,
        "existing_code_composite": existing_composite,
        "retention_winners": winners,
    }


def run(output: Path) -> dict[str, Any]:
    output.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, Any]] = []
    arrays: dict[str, np.ndarray] = {}
    feature_names: tuple[str, ...] | None = None
    group_names: tuple[str, ...] | None = None

    for instance_index, run_dir in enumerate(EXISTING_RUNS):
        run_manifest = json.loads((run_dir / "manifest.json").read_text())
        with np.load(run_dir / "traces.npz") as retained:
            trace = np.asarray(retained["binary_first_llr"])
        support = np.asarray(run_manifest["pair"]["stabilizer_support"], dtype=np.int64)
        code_name = str(run_manifest["code"]["name"])
        for window in WINDOWS:
            evaluated, vector_arrays = _evaluation_rows(
                population="existing_primary",
                code=code_name,
                instance_index=instance_index,
                stabilizer_index=int(run_manifest["pair"]["stabilizer_index"]),
                split_index=int(run_manifest["pair"]["selection_index"]),
                trace=trace,
                support=support,
                window=window,
            )
            rows.extend(evaluated)
            prefix = f"existing_{_safe_name(code_name)}_w{window}"
            arrays.update({f"{prefix}_{name}": value for name, value in vector_arrays.items()})
            vector = build_marginal_diagnostic_vector(trace, window)
            feature_names = vector.feature_names
            group_names = vector.group_names

    gross_path = ROOT / "results/gross_rms_sweep/traces.npz"
    with np.load(gross_path) as retained:
        gross_traces = np.asarray(retained["binary_llr"])
        gross_supports = np.asarray(retained["support_mask"])
        gross_stabilizers = np.asarray(retained["stabilizer_index"])
        gross_splits = np.asarray(retained["split_index"])
    for window in WINDOWS:
        raw_vectors = np.empty((gross_traces.shape[0], gross_traces.shape[2], 6), dtype=np.float64)
        directed_vectors = np.empty_like(raw_vectors)
        group_vectors = np.empty((gross_traces.shape[0], gross_traces.shape[2], 3), dtype=np.float64)
        composites = np.empty((gross_traces.shape[0], gross_traces.shape[2]), dtype=np.float64)
        for instance_index, trace in enumerate(gross_traces):
            support = np.flatnonzero(gross_supports[instance_index])
            evaluated, vector_arrays = _evaluation_rows(
                population="gross_sweep",
                code="gross-144",
                instance_index=instance_index,
                stabilizer_index=int(gross_stabilizers[instance_index]),
                split_index=int(gross_splits[instance_index]),
                trace=trace,
                support=support,
                window=window,
            )
            rows.extend(evaluated)
            raw_vectors[instance_index] = vector_arrays["raw"]
            directed_vectors[instance_index] = vector_arrays["directed"]
            group_vectors[instance_index] = vector_arrays["groups"]
            composites[instance_index] = vector_arrays["composite"]
        arrays[f"gross_w{window}_raw"] = raw_vectors
        arrays[f"gross_w{window}_directed"] = directed_vectors
        arrays[f"gross_w{window}_groups"] = group_vectors
        arrays[f"gross_w{window}_composite"] = composites

    assert feature_names is not None and group_names is not None
    arrays["feature_names"] = np.asarray(feature_names)
    arrays["group_names"] = np.asarray(group_names)
    metrics_path = output / "evaluation_metrics.csv"
    vectors_path = output / "feature_vectors.npz"
    summary_path = output / "summary.json"
    manifest_path = output / "manifest.json"
    with metrics_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    np.savez_compressed(vectors_path, **arrays)
    summary = _summarize(rows)
    summary.update(
        {
            "existing_primary_instances": len(EXISTING_RUNS),
            "gross_instances": int(gross_traces.shape[0]),
            "windows": list(WINDOWS),
            "feature_names": list(feature_names),
            "group_names": list(group_names),
        }
    )
    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    manifest = {
        "schema_version": 1,
        "name": "marginal-dynamics-diagnostic-vector-evaluation",
        "sources": [str(path.relative_to(ROOT)) for path in EXISTING_RUNS] + [str(gross_path.relative_to(ROOT))],
        "windows": list(WINDOWS),
        "feature_vector": {
            "components": list(feature_names),
            "directions": {
                "abs_time_mean": "low",
                "mean_absolute": "high",
                "rms_deviation": "high",
                "period_two_amplitude": "high",
                "sign_flip_rate": "high",
                "lag_two_residual": "low",
            },
            "groups": {
                "ambiguity": ["abs_time_mean"],
                "oscillation": ["mean_absolute", "rms_deviation", "period_two_amplitude"],
                "periodicity": ["sign_flip_rate", "lag_two_residual"],
            },
            "normalization": "tie-aware within-trace percentile rank",
            "fusion": "equal mean within groups, then equal mean across three groups",
            "uses_support_labels": False,
        },
        "evaluation": {
            "target": "known full stabilizer support",
            "retention_auroc": "max(raw AUROC, 1 - raw AUROC); orientation audit only",
            "strict_success": "minimum directed support score exceeds maximum outside score by more than 1e-12",
        },
        "summary": summary,
        "provenance": environment_provenance(),
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    manifest["artifacts"] = {
        path.name: {"sha256": _sha256(path), "bytes": path.stat().st_size}
        for path in (metrics_path, vectors_path, summary_path)
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return manifest


def main() -> None:
    output = ROOT / "results/diagnostic_vector"
    manifest = run(output)
    print(json.dumps({"manifest": str(output / "manifest.json"), "rows": len(manifest["summary"]["aggregate_metrics"])}, indent=2))


if __name__ == "__main__":
    main()
