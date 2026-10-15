"""Reproducible experiment orchestration, artifacts, and replay."""

from __future__ import annotations

import csv
import hashlib
import json
import platform
import subprocess
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from pydantic import BaseModel, ConfigDict, Field, model_validator

from . import __version__
from .affine import run_affine_binary_ensemble
from .algebra import in_row_space, pauli_syndrome
from .bp import BinaryBPConfig, run_binary_bp
from .bp4 import BP4Config, run_bp4
from .codes import named_code, standard_suite
from .diagnostics import bp4_projections, diagnose_scalar_trace
from .models import CSSCode
from .pairs import AdversarialPair, make_adversarial_pair


class ExperimentConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = None
    code: str
    distance: int | None = None
    sector: Literal["x", "z"] = "x"
    stabilizer_index: int | None = None
    selection: Literal["deterministic", "random", "exhaustive"] = "deterministic"
    selection_index: int = 0
    seed: int = 0
    error_rate: float = Field(default=0.05, gt=0.0, lt=1.0)
    pair_tolerance: float = Field(default=1e-12, ge=0.0, allow_inf_nan=False)
    iterations: int = Field(default=20, ge=1)
    window: int = Field(default=6, ge=1)
    decoders: tuple[Literal["binary", "bp4", "affine_binary"], ...] = ("binary", "bp4")
    affine_ensemble_size: int = Field(default=2, ge=1)
    affine_rows_per_member: int = Field(default=1, ge=1)
    affine_seed: int | None = None
    clip: float = Field(default=50.0, gt=0.0)
    damping: float = Field(default=0.0, ge=0.0, lt=1.0)
    max_trace_bytes: int = Field(default=512 * 1024 * 1024, ge=1)

    @model_validator(mode="after")
    def validate_window_and_decoders(self) -> "ExperimentConfig":
        if self.window > self.iterations:
            raise ValueError("window cannot exceed iterations")
        if not self.decoders or len(set(self.decoders)) != len(self.decoders):
            raise ValueError("decoders must be a nonempty unique list")
        return self


class CampaignConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: int = 1
    experiments: tuple[ExperimentConfig, ...]

    @model_validator(mode="after")
    def validate_experiments(self) -> "CampaignConfig":
        if not self.experiments:
            raise ValueError("campaign requires at least one experiment")
        return self


@dataclass(frozen=True)
class ExperimentArtifacts:
    output_dir: Path
    manifest_path: Path
    trace_path: Path
    summary_path: Path
    figure_paths: tuple[Path, ...]
    manifest: dict[str, Any]


def load_campaign_config(path: str | Path) -> CampaignConfig:
    with Path(path).open("rb") as handle:
        raw = tomllib.load(handle)
    if "experiments" not in raw:
        raw = {"schema_version": 1, "experiments": [raw]}
    return CampaignConfig.model_validate(raw)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _json_bytes(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def _git_provenance() -> dict[str, Any]:
    def run(*args: str) -> str | None:
        try:
            completed = subprocess.run(
                ["git", *args],
                check=True,
                capture_output=True,
                text=True,
                timeout=5,
            )
        except (OSError, subprocess.CalledProcessError, subprocess.TimeoutExpired):
            return None
        return completed.stdout.strip()

    status = run("status", "--porcelain")
    return {
        "commit": run("rev-parse", "HEAD"),
        "branch": run("branch", "--show-current"),
        "dirty": None if status is None else bool(status),
    }


def environment_provenance() -> dict[str, Any]:
    import matplotlib as mpl
    import pydantic

    return {
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "numpy": np.__version__,
        "matplotlib": mpl.__version__,
        "pydantic": pydantic.__version__,
        "adversarial_errors": __version__,
        "git": _git_provenance(),
    }


def _binary_outcome(code: CSSCode, pair: AdversarialPair, error: np.ndarray, correction: np.ndarray, syndrome_match: bool) -> dict[str, Any]:
    residual = error ^ correction
    stabilizers = code.hx if pair.sector == "x" else code.hz
    if np.array_equal(correction, error):
        residual_class = "exact_representative"
    elif syndrome_match and in_row_space(residual, stabilizers):
        residual_class = "stabilizer_equivalent"
    elif not syndrome_match:
        residual_class = "syndrome_failure"
    else:
        residual_class = "logical_failure"
    return {
        "residual_class": residual_class,
        "syndrome_match": syndrome_match,
        "residual_weight": int(residual.sum()),
        "exact_match": bool(np.array_equal(correction, error)),
    }


def _pauli_stabilizer_matrix(code: CSSCode) -> np.ndarray:
    zeros_x = np.zeros_like(code.hx)
    zeros_z = np.zeros_like(code.hz)
    return np.vstack(
        [
            np.concatenate([code.hx, zeros_x], axis=1),
            np.concatenate([zeros_z, code.hz], axis=1),
        ]
    ).astype(np.uint8)


def _bp4_outcome(code: CSSCode, error: np.ndarray, correction: np.ndarray, syndrome_match: bool) -> dict[str, Any]:
    residual = error ^ correction
    symplectic = np.concatenate([residual & 1, (residual >> 1) & 1]).astype(np.uint8)
    if np.array_equal(correction, error):
        residual_class = "exact_representative"
    elif syndrome_match and in_row_space(symplectic, _pauli_stabilizer_matrix(code)):
        residual_class = "stabilizer_equivalent"
    elif not syndrome_match:
        residual_class = "syndrome_failure"
    else:
        residual_class = "logical_failure"
    return {
        "residual_class": residual_class,
        "syndrome_match": syndrome_match,
        "residual_weight": int(np.count_nonzero(residual)),
        "exact_match": bool(np.array_equal(correction, error)),
    }


def _pair_manifest(pair: AdversarialPair) -> dict[str, Any]:
    return {
        "pair_hash": pair.pair_hash,
        "sector": pair.sector,
        "stabilizer_index": pair.stabilizer_index,
        "stabilizer_support": sorted(pair.first_support + pair.complement_support),
        "first_support": list(pair.first_support),
        "complement_support": list(pair.complement_support),
        "first_weight": pair.first_weight,
        "complement_weight": pair.complement_weight,
        "syndrome": pair.syndrome.tolist(),
        "selection": pair.selection,
        "selection_index": pair.selection_index,
        "seed": pair.seed,
        "channel_model": pair.channel_model,
        "error_rate": pair.error_rate,
        "pair_tolerance": pair.pair_tolerance,
        "prior_log_ratio": pair.prior_log_ratio,
        "equal_posterior": pair.equal_posterior,
        "proof": dict(pair.proof),
    }


def _write_summary(path: Path, rows: list[dict[str, Any]]) -> None:
    fieldnames = list(rows[0])
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _plot_trace(path: Path, traces: dict[str, np.ndarray], pair: AdversarialPair) -> None:
    figure, axis = plt.subplots(figsize=(8, 4.5), constrained_layout=True)
    for label, trace in traces.items():
        if trace.ndim != 2:
            continue
        first_mean = trace[:, list(pair.first_support)].mean(axis=1)
        complement_mean = trace[:, list(pair.complement_support)].mean(axis=1)
        iterations = np.arange(1, trace.shape[0] + 1)
        axis.plot(iterations, first_mean, label=f"{label}: first", linewidth=1.6)
        axis.plot(iterations, complement_mean, label=f"{label}: complement", linestyle="--", linewidth=1.3)
    axis.axhline(0.0, color="black", linewidth=0.7)
    axis.set_xlabel("BP iteration")
    axis.set_ylabel("LLR / local contrast")
    axis.set_title("Half-stabilizer marginal trace")
    axis.legend(fontsize=7, ncol=2)
    figure.savefig(path, dpi=150, metadata={"Software": "adversarial-errors"})
    plt.close(figure)


def _plot_temporal_mean(path: Path, traces: dict[str, np.ndarray], pair: AdversarialPair, window: int) -> None:
    labels: list[str] = []
    first_values: list[float] = []
    complement_values: list[float] = []
    for label, trace in traces.items():
        if trace.ndim != 2:
            continue
        mean = trace[-window:].mean(axis=0)
        labels.append(label)
        first_values.append(float(np.mean(np.abs(mean[list(pair.first_support)]))))
        complement_values.append(float(np.mean(np.abs(mean[list(pair.complement_support)]))))
    positions = np.arange(len(labels))
    figure, axis = plt.subplots(figsize=(7, 4.2), constrained_layout=True)
    axis.bar(positions - 0.18, first_values, width=0.36, label="first half")
    axis.bar(positions + 0.18, complement_values, width=0.36, label="complement")
    axis.set_xticks(positions, labels)
    axis.set_ylabel("mean |time-averaged LLR / contrast|")
    axis.set_title(f"Tail-window ambiguity (last {window} iterations)")
    axis.legend()
    figure.savefig(path, dpi=150, metadata={"Software": "adversarial-errors"})
    plt.close(figure)


def run_experiment(config: ExperimentConfig, output_dir: str | Path) -> ExperimentArtifacts:
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    code = named_code(config.code, config.distance)
    pair = make_adversarial_pair(
        code,
        sector=config.sector,
        stabilizer_index=config.stabilizer_index,
        selection=config.selection,
        seed=config.seed,
        selection_index=config.selection_index,
        error_rate=config.error_rate,
        tolerance=config.pair_tolerance,
    )
    representative_errors = {"first": pair.first, "complement": pair.complement}
    trace_arrays: dict[str, np.ndarray] = {}
    scalar_plot_traces: dict[str, np.ndarray] = {}
    decoder_manifest: dict[str, Any] = {}
    summary_rows: list[dict[str, Any]] = []

    if "binary" in config.decoders:
        checks = code.hz if pair.sector == "x" else code.hx
        binary_details: dict[str, Any] = {}
        for representative, pauli_error in representative_errors.items():
            result = run_binary_bp(
                checks,
                pair.syndrome,
                error_rate=config.error_rate,
                config=BinaryBPConfig(
                    iterations=config.iterations,
                    clip=config.clip,
                    damping=config.damping,
                    trace_mode="full",
                    max_trace_bytes=config.max_trace_bytes,
                ),
            )
            assert result.trace is not None
            key = f"binary_{representative}_llr"
            trace_arrays[key] = result.trace
            scalar_plot_traces[f"binary/{representative}"] = result.trace
            diagnostics = diagnose_scalar_trace(
                result.trace,
                first_support=pair.first_support,
                complement_support=pair.complement_support,
                window=config.window,
            )
            binary_error = (pauli_error != 0).astype(np.uint8)
            outcome = _binary_outcome(code, pair, binary_error, result.final_snapshot.hard_decision, result.final_snapshot.syndrome_match)
            binary_details[representative] = {
                "first_syndrome_match": result.first_syndrome_match,
                "termination": "iteration_limit",
                "iterations_completed": result.final_state.iteration,
                "clipped_events": result.clipped_events,
                "outcome": outcome,
                "diagnostics": diagnostics.summary(),
            }
            for support_name, metrics in diagnostics.support_metrics.items():
                summary_rows.append(
                    {
                        "decoder": "binary",
                        "representative": representative,
                        "support": support_name,
                        "residual_class": outcome["residual_class"],
                        **metrics,
                    }
                )
        decoder_manifest["binary"] = {
            "graph_hash": result.graph_hash,
            "config_hash": result.config_hash,
            "llr_sign": "log(P(bit=0)/P(bit=1)); negative favors an error",
            "representatives": binary_details,
        }

    if "affine_binary" in config.decoders:
        checks = code.hz if pair.sector == "x" else code.hx
        binary_stabilizer = (pair.stabilizer != 0).astype(np.uint8)
        construction_seed = config.seed if config.affine_seed is None else config.affine_seed
        affine_details: dict[str, Any] = {}
        affine_members: list[dict[str, Any]] | None = None
        for representative, pauli_error in representative_errors.items():
            binary_error = (pauli_error != 0).astype(np.uint8)
            affine = run_affine_binary_ensemble(
                checks,
                pair.syndrome,
                binary_error,
                binary_stabilizer,
                error_rate=config.error_rate,
                config=BinaryBPConfig(
                    iterations=config.iterations,
                    clip=config.clip,
                    damping=config.damping,
                    trace_mode="full",
                    max_trace_bytes=config.max_trace_bytes,
                ),
                ensemble_size=config.affine_ensemble_size,
                rows_per_member=config.affine_rows_per_member,
                seed=construction_seed,
            )
            trace_arrays[f"affine_binary_{representative}_probability"] = affine.marginal_probability_trace
            trace_arrays[f"affine_binary_{representative}_llr"] = affine.posterior_llr_trace
            for member, member_result in zip(affine.members, affine.member_results, strict=True):
                assert member_result.trace is not None
                trace_arrays[f"affine_binary_{representative}_member_{member.member_index}_llr"] = member_result.trace
            scalar_plot_traces[f"affine binary/{representative}"] = affine.posterior_llr_trace
            diagnostics = diagnose_scalar_trace(
                affine.posterior_llr_trace,
                first_support=pair.first_support,
                complement_support=pair.complement_support,
                window=config.window,
            )
            outcome = _binary_outcome(
                code,
                pair,
                binary_error,
                affine.final_hard_decision,
                affine.syndrome_match,
            )
            affine_details[representative] = {
                "first_syndrome_match": affine.first_syndrome_match,
                "termination": "iteration_limit",
                "iterations_completed": config.iterations,
                "clipped_events": sum(result.clipped_events for result in affine.member_results),
                "virtual_syndromes": [bits.tolist() for bits in affine.member_virtual_syndromes],
                "member_first_syndrome_matches": [result.first_syndrome_match for result in affine.member_results],
                "outcome": outcome,
                "diagnostics": diagnostics.summary(),
            }
            if affine_members is None:
                affine_members = [
                    {
                        "member_index": member.member_index,
                        "matrix_hash": member.matrix_hash,
                        "graph_hash": result.graph_hash,
                        "splitter_rows": member.splitter_rows.tolist(),
                    }
                    for member, result in zip(affine.members, affine.member_results, strict=True)
                ]
            for support_name, metrics in diagnostics.support_metrics.items():
                summary_rows.append(
                    {
                        "decoder": "affine_binary",
                        "representative": representative,
                        "support": support_name,
                        "residual_class": outcome["residual_class"],
                        **metrics,
                    }
                )
        assert affine_members is not None
        decoder_manifest["affine_binary"] = {
            "config_hash": affine.config_hash,
            "construction_seed": construction_seed,
            "ensemble_size": config.affine_ensemble_size,
            "rows_per_member": config.affine_rows_per_member,
            "averaging": "arithmetic mean of P(bit=1), converted to log(P(0)/P(1))",
            "syndrome_conditioning": "oracle-conditioned on the injected representative",
            "llr_sign": "log(P(bit=0)/P(bit=1)); negative favors an error",
            "members": affine_members,
            "representatives": affine_details,
        }

    if "bp4" in config.decoders:
        bp4_details: dict[str, Any] = {}
        for representative, pauli_error in representative_errors.items():
            full_syndrome = pauli_syndrome(code.pauli_checks, pauli_error)
            result4 = run_bp4(
                code.pauli_checks,
                full_syndrome,
                error_rate=config.error_rate,
                config=BP4Config(
                    iterations=config.iterations,
                    clip=config.clip,
                    damping=config.damping,
                    trace_mode="full",
                    max_trace_bytes=config.max_trace_bytes,
                ),
            )
            assert result4.trace is not None
            trace_arrays[f"bp4_{representative}_log_weights"] = result4.trace
            projections = bp4_projections(result4.trace, pair.stabilizer)
            for projection_name, values in projections.items():
                trace_arrays[f"bp4_{representative}_{projection_name}"] = values
            contrast = projections["identity_vs_stabilizer_pauli"]
            scalar_plot_traces[f"bp4/{representative}"] = contrast
            diagnostics4 = diagnose_scalar_trace(
                contrast,
                first_support=pair.first_support,
                complement_support=pair.complement_support,
                window=config.window,
            )
            outcome4 = _bp4_outcome(code, pauli_error, result4.final_snapshot.hard_decision, result4.final_snapshot.syndrome_match)
            bp4_details[representative] = {
                "first_syndrome_match": result4.first_syndrome_match,
                "termination": "iteration_limit",
                "iterations_completed": result4.final_state.iteration,
                "clipped_events": result4.clipped_events,
                "outcome": outcome4,
                "diagnostics": diagnostics4.summary(),
                "projections": ["identity_vs_stabilizer_pauli", "identity_vs_any_error_llr", "pauli_entropy"],
            }
            for support_name, metrics in diagnostics4.support_metrics.items():
                summary_rows.append(
                    {
                        "decoder": "bp4",
                        "representative": representative,
                        "support": support_name,
                        "residual_class": outcome4["residual_class"],
                        **metrics,
                    }
                )
        decoder_manifest["bp4"] = {
            "graph_hash": result4.graph_hash,
            "config_hash": result4.config_hash,
            "state_order": ["I", "X", "Z", "Y"],
            "representatives": bp4_details,
        }

    trace_path = output / "traces.npz"
    summary_path = output / "summary.csv"
    trace_figure = output / "marginal_trace.png"
    mean_figure = output / "temporal_mean.png"
    np.savez_compressed(trace_path, **trace_arrays)
    _write_summary(summary_path, summary_rows)
    _plot_trace(trace_figure, scalar_plot_traces, pair)
    _plot_temporal_mean(mean_figure, scalar_plot_traces, pair, config.window)
    artifacts = {
        path.name: _sha256(path)
        for path in (trace_path, summary_path, trace_figure, mean_figure)
    }
    resolved = config.model_dump(mode="json")
    run_id = hashlib.sha256(_json_bytes({"config": resolved, "code_hash": code.matrix_hash, "pair_hash": pair.pair_hash})).hexdigest()[:16]
    manifest = {
        "schema_version": 1,
        "run_id": run_id,
        "resolved_config": resolved,
        "code": code.validation_record(),
        "pair": _pair_manifest(pair),
        "decoders": decoder_manifest,
        "provenance": environment_provenance(),
        "artifacts": artifacts,
    }
    manifest_path = output / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
    return ExperimentArtifacts(
        output_dir=output,
        manifest_path=manifest_path,
        trace_path=trace_path,
        summary_path=summary_path,
        figure_paths=(trace_figure, mean_figure),
        manifest=manifest,
    )


def run_campaign(config: CampaignConfig, output_dir: str | Path) -> dict[str, Any]:
    root = Path(output_dir)
    root.mkdir(parents=True, exist_ok=True)
    runs: list[dict[str, Any]] = []
    for index, experiment in enumerate(config.experiments):
        label = experiment.name or f"{experiment.code}-{experiment.sector}"
        safe_label = "".join(character if character.isalnum() or character in "-_" else "-" for character in label).strip("-")
        relative = Path(f"{index + 1:02d}-{safe_label}")
        artifacts = run_experiment(experiment, root / relative)
        runs.append(
            {
                "name": label,
                "path": relative.as_posix(),
                "run_id": artifacts.manifest["run_id"],
                "manifest_sha256": _sha256(artifacts.manifest_path),
            }
        )
    campaign = {
        "schema_version": config.schema_version,
        "resolved_config": config.model_dump(mode="json"),
        "runs": runs,
        "provenance": environment_provenance(),
    }
    campaign_path = root / "campaign.json"
    campaign_path.write_text(json.dumps(campaign, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
    return campaign


def replay_manifest(manifest_path: str | Path, output_dir: str | Path) -> dict[str, Any]:
    source_manifest_path = Path(manifest_path)
    source = json.loads(source_manifest_path.read_text(encoding="utf-8"))
    config = ExperimentConfig.model_validate(source["resolved_config"])
    source_trace_path = source_manifest_path.parent / "traces.npz"
    with np.load(source_trace_path) as source_archive:
        expected = {name: source_archive[name].copy() for name in source_archive.files}
    replayed = run_experiment(config, output_dir)
    with np.load(replayed.trace_path) as replay_archive:
        actual_names = set(replay_archive.files)
        trace_equal = actual_names == set(expected) and all(
            np.allclose(replay_archive[name], expected[name], rtol=1e-12, atol=1e-12) for name in expected
        )
    discrete_equal = (
        replayed.manifest["run_id"] == source["run_id"]
        and replayed.manifest["pair"] == source["pair"]
        and replayed.manifest["decoders"] == source["decoders"]
    )
    comparison = {"trace_equal": trace_equal, "discrete_equal": discrete_equal, "passed": trace_equal and discrete_equal}
    comparison_path = Path(output_dir) / "replay_comparison.json"
    comparison_path.write_text(json.dumps(comparison, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return comparison


def validate_suite() -> list[dict[str, Any]]:
    return [code.validation_record() for code in standard_suite()]
