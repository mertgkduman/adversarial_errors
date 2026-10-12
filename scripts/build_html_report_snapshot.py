"""Convert experiment artifacts into reviewed rows for the HTML report."""

from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "results" / "baseline"
DISTANCE7 = ROOT / "results" / "distance7"
DISTANCE11 = ROOT / "results" / "distance11"
COLOR_CONTROLS = ROOT / "results" / "color_locality_controls"
OUTPUT = ROOT / "results" / "html-report-snapshot.json"


def source_metadata(label: str, files: list[str], definitions: list[dict]) -> dict:
    return {
        "label": label,
        "files": files,
        "filters": [
            "Baseline and distance campaigns use 20 fixed iterations with six-iteration tails; the color locality/control campaign uses 60 iterations with 20-iteration tails. All runs use p=0.05 in the X-error sector.",
            "One deterministic half-stabilizer pair from the first eligible generator per code.",
        ],
        "evidenceFlow": [
            {
                "title": "Experiment execution",
                "detail": "The adversarial-errors CLI generated validated manifests, complete NPZ traces, CSV summaries, and fixed figures for 19 runs: the seven-code distance baseline plus 12 color d=11 boundary/interior split and numerical-control runs.",
            },
            {
                "title": "Report transformation",
                "detail": "This snapshot expands NPZ arrays into per-iteration/per-qubit rows and recomputes each run's configured tail means directly from the stored traces.",
            },
        ],
        "metricDefinitions": definitions,
    }


def main() -> None:
    run_dirs = [
        path
        for campaign in (BASELINE, DISTANCE7, DISTANCE11, COLOR_CONTROLS)
        for path in sorted(campaign.glob("[0-9][0-9]-*"))
        if path.is_dir()
    ]
    if len(run_dirs) != 19:
        raise RuntimeError(f"expected 19 experiment runs, found {len(run_dirs)}")

    code_rows: list[dict] = []
    outcome_rows: list[dict] = []
    support_metric_rows: list[dict] = []
    aggregate_rows: list[dict] = []
    trace_rows: list[dict] = []
    tail_rows: list[dict] = []
    source_files: list[str] = []

    for run_dir in run_dirs:
        manifest_path = run_dir / "manifest.json"
        summary_path = run_dir / "summary.csv"
        trace_path = run_dir / "traces.npz"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        code = manifest["code"]
        pair = manifest["pair"]
        config = manifest["resolved_config"]
        code_id = run_dir.name.split("-", 1)[1]
        code_name = code["name"]
        is_control_study = run_dir.parent == COLOR_CONTROLS
        first_support = set(pair["first_support"])
        complement_support = set(pair["complement_support"])
        stabilizer_support = sorted(first_support | complement_support)
        run_support_metrics: dict[tuple[str, str, str], dict] = {}
        source_files.extend(
            str(path.relative_to(ROOT)) for path in (manifest_path, summary_path, trace_path)
        )

        if is_control_study:
            region = "boundary" if "-boundary-" in code_id else "interior"
            condition = "damping 0.5" if config.get("damping", 0.0) else ("clip 10" if config["clip"] == 10.0 else "base")
            display_name = (
                f"Color d=11 · {region} w{len(stabilizer_support)} · "
                f"split {config['selection_index']} · {condition}"
            )
        else:
            region = None
            condition = None
            display_name = {
                "surface-toric-d3": "Surface toric d=3",
                "surface-toric-d7": "Surface toric d=7",
                "color-triangular-d3": "Color d=3",
                "color-triangular-d7": "Color d=7",
                "color-triangular-d11": "Color d=11",
                "bb-72": "[[72,12,6]] BB",
                "gross-144": "[[144,12,12]] Gross",
            }[code_name]

        code_row = {
                "codeId": code_id,
                "codeName": code_name,
                "displayName": display_name,
                "family": code["metadata"]["family"],
                "distance": code["metadata"]["distance"],
                "n": code["n"],
                "k": code["k"],
                "rankX": code["rank_x"],
                "rankZ": code["rank_z"],
                "xChecks": code["x_checks"],
                "zChecks": code["z_checks"],
                "checkWeight": len(stabilizer_support),
                "stabilizerIndex": pair["stabilizer_index"],
                "firstSupport": ", ".join(str(value) for value in pair["first_support"]),
                "complementSupport": ", ".join(str(value) for value in pair["complement_support"]),
                "matrixHash": code["matrix_hash"],
                "pairHash": pair["pair_hash"],
                "equalPosterior": pair["equal_posterior"],
                "priorLogRatio": pair["prior_log_ratio"],
                "errorRate": config["error_rate"],
                "iterations": config["iterations"],
                "window": config["window"],
                "selectionIndex": config["selection_index"],
                "clip": config["clip"],
                "damping": config.get("damping", 0.0),
                "studyRegion": region,
                "studyCondition": condition,
                "runGroup": "color-locality-controls" if is_control_study else "distance-baseline",
                "runId": manifest["run_id"],
            }
        code_rows.append(code_row)

        for decoder in ("binary", "bp4"):
            decoder_record = manifest["decoders"][decoder]
            for representative in ("first", "complement"):
                record = decoder_record["representatives"][representative]
                outcome_rows.append(
                    {
                        "codeId": code_id,
                        "codeName": code_name,
                        "decoder": decoder,
                        "representative": representative,
                        "firstSyndromeMatch": record["first_syndrome_match"],
                        "iterationsCompleted": record["iterations_completed"],
                        "termination": record["termination"],
                        "clippedEvents": record["clipped_events"],
                        "residualClass": record["outcome"]["residual_class"],
                        "syndromeMatchFinal": record["outcome"]["syndrome_match"],
                        "residualWeight": record["outcome"]["residual_weight"],
                        "exactMatch": record["outcome"]["exact_match"],
                        "graphHash": decoder_record["graph_hash"],
                        "configHash": decoder_record["config_hash"],
                    }
                )

        with summary_path.open(newline="", encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                support_row = {
                    "codeId": code_id,
                    "codeName": code_name,
                    "decoder": row["decoder"],
                    "representative": row["representative"],
                    "support": row["support"],
                    "residualClass": row["residual_class"],
                    "size": int(row["size"]),
                    "meanAbsAveraged": float(row["mean_abs_averaged_llr"]),
                    "sumAbsAveraged": float(row["sum_abs_averaged_llr"]),
                    "rmsDeviation": float(row["rms_deviation"]),
                    "maxDeviation": float(row["max_deviation"]),
                    "meanSignFlips": float(row["mean_sign_flips"]),
                    "periodTwoAmplitude": float(row["mean_period_two_amplitude"]),
                    "lagTwoResidual": float(row["mean_lag_two_residual"]),
                }
                support_metric_rows.append(support_row)
                run_support_metrics[(row["decoder"], row["representative"], row["support"])] = support_row

        with np.load(trace_path) as traces:
            code_row["binaryRepresentativeMaxDelta"] = float(
                np.max(
                    np.abs(
                        traces["binary_first_llr"]
                        - traces["binary_complement_llr"]
                    )
                )
            )
            code_row["bp4RepresentativeMaxDelta"] = float(
                np.max(
                    np.abs(
                        traces["bp4_first_log_weights"]
                        - traces["bp4_complement_log_weights"]
                    )
                )
            )
            for representative in ("first", "complement"):
                binary = traces[f"binary_{representative}_llr"]
                bp4_logs = traces[f"bp4_{representative}_log_weights"]
                contrast = traces[f"bp4_{representative}_identity_vs_stabilizer_pauli"]
                any_error = traces[f"bp4_{representative}_identity_vs_any_error_llr"]
                entropy = traces[f"bp4_{representative}_pauli_entropy"]
                probabilities = np.exp(bp4_logs)

                for iteration in range(binary.shape[0]):
                    for qubit in range(binary.shape[1]):
                        if qubit in first_support:
                            role = "first"
                        elif qubit in complement_support:
                            role = "complement"
                        else:
                            role = "outside"
                        trace_rows.append(
                            {
                                "codeId": code_id,
                                "representative": representative,
                                "iteration": iteration + 1,
                                "qubit": qubit,
                                "supportRole": role,
                                "binaryLlr": float(binary[iteration, qubit]),
                                "bp4Contrast": float(contrast[iteration, qubit]),
                                "bp4AnyErrorLlr": float(any_error[iteration, qubit]),
                                "bp4Entropy": float(entropy[iteration, qubit]),
                                "logI": float(bp4_logs[iteration, qubit, 0]),
                                "logX": float(bp4_logs[iteration, qubit, 1]),
                                "logZ": float(bp4_logs[iteration, qubit, 2]),
                                "logY": float(bp4_logs[iteration, qubit, 3]),
                                "pI": float(probabilities[iteration, qubit, 0]),
                                "pX": float(probabilities[iteration, qubit, 1]),
                                "pZ": float(probabilities[iteration, qubit, 2]),
                                "pY": float(probabilities[iteration, qubit, 3]),
                            }
                        )

                tail_slice = slice(-config["window"], None)
                for qubit in range(binary.shape[1]):
                    if qubit in first_support:
                        role = "first"
                    elif qubit in complement_support:
                        role = "complement"
                    else:
                        role = "outside"
                    binary_tail = binary[tail_slice, qubit]
                    contrast_tail = contrast[tail_slice, qubit]
                    any_error_tail = any_error[tail_slice, qubit]
                    entropy_tail = entropy[tail_slice, qubit]
                    tail_rows.append(
                        {
                            "codeId": code_id,
                            "representative": representative,
                            "qubit": qubit,
                            "supportRole": role,
                            "binaryAverage": float(binary_tail.mean()),
                            "binaryAbsAverage": float(abs(binary_tail.mean())),
                            "binaryMeanAbsolute": float(np.abs(binary_tail).mean()),
                            "binaryRmsDeviation": float(np.sqrt(np.mean((binary_tail - binary_tail.mean()) ** 2))),
                            "bp4ContrastAverage": float(contrast_tail.mean()),
                            "bp4ContrastAbsAverage": float(abs(contrast_tail.mean())),
                            "bp4ContrastMeanAbsolute": float(np.abs(contrast_tail).mean()),
                            "bp4ContrastRmsDeviation": float(np.sqrt(np.mean((contrast_tail - contrast_tail.mean()) ** 2))),
                            "bp4AnyErrorAverage": float(any_error_tail.mean()),
                            "bp4AnyErrorAbsAverage": float(abs(any_error_tail.mean())),
                            "bp4AnyErrorMeanAbsolute": float(np.abs(any_error_tail).mean()),
                            "bp4EntropyAverage": float(entropy_tail.mean()),
                        }
                    )

                for decoder, values in (("binary", binary), ("bp4", contrast)):
                    for support_name, indices in (
                        ("first", sorted(first_support)),
                        ("complement", sorted(complement_support)),
                        ("union", stabilizer_support),
                        ("all", list(range(code["n"]))),
                    ):
                        metric_row = run_support_metrics.get((decoder, representative, support_name))
                        if metric_row is not None:
                            metric_row["meanAbsoluteValue"] = float(
                                np.abs(values[tail_slice][:, indices]).mean()
                            )
                        for iteration in range(values.shape[0]):
                            aggregate_rows.append(
                                {
                                    "codeId": code_id,
                                    "representative": representative,
                                    "decoder": decoder,
                                    "support": support_name,
                                    "iteration": iteration + 1,
                                    "mean": float(values[iteration, indices].mean()),
                                    "meanAbs": float(np.abs(values[iteration, indices]).mean()),
                                    "minimum": float(values[iteration, indices].min()),
                                    "maximum": float(values[iteration, indices].max()),
                                }
                            )

    definitions = [
        {
            "label": "Mean absolute time-averaged marginal",
            "definition": "For each variable, average its LLR or BP4 local contrast over the run's configured final diagnostic window, take the absolute value, then average over the named support.",
            "formula": "mean_q(abs(mean_t(value[t,q]))) over the configured final window",
        },
        {
            "label": "Time average of absolute marginal",
            "definition": "For each variable, take the absolute value at every iteration, average over the run's configured final diagnostic window, then average over the named support. This remains large when signed oscillations cancel in the temporal mean.",
            "formula": "mean_q(mean_t(abs(value[t,q]))) over the configured final window",
        },
        {
            "label": "Period-two amplitude",
            "definition": "Half the absolute difference between the even-iteration and odd-iteration means in the run's configured final diagnostic window, averaged over the named support.",
        },
        {
            "label": "BP4 local contrast",
            "definition": "Posterior log probability of identity minus posterior log probability of the selected stabilizer's local Pauli at that qubit.",
            "formula": "log P(I) - log P(S_q)",
        },
        {
            "label": "Pauli entropy",
            "definition": "Shannon entropy in nats of the normalized BP4 I/X/Z/Y posterior at a qubit and iteration.",
            "formula": "-sum_a P(a) log P(a)",
        },
    ]

    snapshot = {
        "surface": "report",
        "title": "Half-stabilizer errors produce code- and distance-dependent BP failure signatures",
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "status": "reviewed",
        "buildStatus": "complete",
        "filters": [],
        "queries": {
            "code_metadata": {
                "rows": code_rows,
                "source": source_metadata("Validated code and adversarial-pair manifests", source_files, definitions),
            },
            "decoder_outcomes": {
                "rows": outcome_rows,
                "source": source_metadata("Decoder outcomes from run manifests", source_files, definitions),
            },
            "support_metrics": {
                "rows": support_metric_rows,
                "source": source_metadata("Tail-window support diagnostics", source_files, definitions),
            },
            "iteration_aggregates": {
                "rows": aggregate_rows,
                "source": source_metadata("Per-iteration support aggregates recomputed from NPZ traces", source_files, definitions),
            },
            "trace_points": {
                "rows": trace_rows,
                "source": source_metadata("Complete per-iteration, per-qubit binary and BP4 traces", source_files, definitions),
            },
            "tail_marginals": {
                "rows": tail_rows,
                "source": source_metadata("Per-qubit time-averaged marginals for each run's configured final diagnostic window", source_files, definitions),
            },
        },
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(snapshot, separators=(",", ":"), allow_nan=False), encoding="utf-8")
    print(
        json.dumps(
            {
                "output": str(OUTPUT),
                "bytes": OUTPUT.stat().st_size,
                "codes": len(code_rows),
                "outcomes": len(outcome_rows),
                "support_metrics": len(support_metric_rows),
                "iteration_aggregates": len(aggregate_rows),
                "trace_points": len(trace_rows),
                "tail_marginals": len(tail_rows),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
