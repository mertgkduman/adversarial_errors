"""Convert experiment artifacts into reviewed rows for the HTML report."""

from __future__ import annotations

import csv
import gzip
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "results" / "baseline"
DISTANCE7 = ROOT / "results" / "distance7"
DISTANCE11 = ROOT / "results" / "distance11"
COLOR_CONTROLS = ROOT / "results" / "color_locality_controls"
AFFINE_ENSEMBLE = ROOT / "results" / "affine_ensemble"
LITERATURE = ROOT / "results" / "literature_diagnostics"
LITERATURE_NEW = ROOT / "results" / "literature_code_diagnostics"
TOP1_SUPPORT = ROOT / "results" / "top1_support" / "top1_by_code.csv"
OUTPUT = ROOT / "results" / "html-report-snapshot.json"

LITERATURE_LABELS = {
    "surface-toric-d3": "Surface toric d=3",
    "surface-toric-d7": "Surface toric d=7",
    "color-triangular-d3": "Color 6.6.6 d=3",
    "color-triangular-d7": "Color 6.6.6 d=7",
    "color-triangular-d11": "Color 6.6.6 d=11",
    "bb-72": "BB [[72,12,6]]",
    "gross-144": "Gross [[144,12,12]]",
    "toric-4d-l2": "4D toric L=2",
    "x-cube-l3": "X-cube L=3",
    "b1-lifted-product-882": "B1 lifted product [[882,24]]",
    "bb-90": "BB [[90,8,10]]",
    "bb-108": "BB [[108,8,10]]",
    "bb-288": "BB [[288,12,18]]",
    "cyclic-hgp-450": "Cyclic HGP [[450,32,8]]",
    "t1-126": "T1 [[126,12,d<11]]",
    "lp-tanner-1054": "LP Tanner [[1054,140,20]]",
    "coprime-bb-126": "Coprime BB [[126,12,10]]",
    "coprime-bb-154": "Coprime BB [[154,6,16]]",
    "gb-254": "GB [[254,28,d=14–20]]",
}


def source_metadata(label: str, files: list[str], definitions: list[dict]) -> dict:
    return {
        "label": label,
        "files": files,
        "filters": [
            "Baseline, distance, and affine-ensemble campaigns use 20 fixed iterations with six-iteration tails; the color locality/control campaign uses 60 iterations with 20-iteration tails. All runs use p=0.05 in the X-error sector.",
            "Distance/affine pages use one deterministic pair; literature-diagnostic pages exhaust every non-complementary half of every eligible X generator.",
            "SHYPS is intentionally excluded from the new literature-code campaign at the user's request.",
        ],
        "evidenceFlow": [
            {
                "title": "Experiment execution",
                "detail": "The adversarial-errors CLI generated validated manifests, traces, and tabular summaries for 26 distance/locality/affine runs plus two exhaustive literature-diagnostic campaigns spanning 19 code instances.",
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
    affine_dirs = sorted(AFFINE_ENSEMBLE.glob("[0-9][0-9]-*"))
    if len(affine_dirs) != 7:
        raise RuntimeError(f"expected 7 affine ensemble runs, found {len(affine_dirs)}")
    affine_by_code_id = {path.name.split("-", 1)[1]: path for path in affine_dirs}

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
        affine_dir = affine_by_code_id.get(code_id)
        affine_manifest = None
        affine_arrays: dict[str, np.ndarray] = {}
        if affine_dir is not None:
            affine_manifest_path = affine_dir / "manifest.json"
            affine_summary_path = affine_dir / "summary.csv"
            affine_trace_path = affine_dir / "traces.npz"
            affine_manifest = json.loads(affine_manifest_path.read_text(encoding="utf-8"))
            if affine_manifest["pair"]["pair_hash"] != pair["pair_hash"]:
                raise RuntimeError(f"affine pair mismatch for {code_id}")
            source_files.extend(
                str(path.relative_to(ROOT))
                for path in (affine_manifest_path, affine_summary_path, affine_trace_path)
            )
            with np.load(affine_trace_path) as retained:
                affine_arrays = {name: retained[name].copy() for name in retained.files}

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
                "affineAvailable": affine_manifest is not None,
            }
        if affine_manifest is not None:
            affine_record = affine_manifest["decoders"]["affine_binary"]
            code_row.update(
                affineRunId=affine_manifest["run_id"],
                affineEnsembleSize=affine_record["ensemble_size"],
                affineRowsPerMember=affine_record["rows_per_member"],
                affineMemberQubits=[
                    [index for row in member["splitter_rows"] for index, bit in enumerate(row) if bit]
                    for member in affine_record["members"]
                ],
                affineSyndromeConditioning=affine_record["syndrome_conditioning"],
            )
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

        if affine_manifest is not None:
            decoder_record = affine_manifest["decoders"]["affine_binary"]
            graph_hash = ",".join(member["graph_hash"] for member in decoder_record["members"])
            for representative in ("first", "complement"):
                record = decoder_record["representatives"][representative]
                outcome_rows.append(
                    {
                        "codeId": code_id,
                        "codeName": code_name,
                        "decoder": "affine_binary",
                        "representative": representative,
                        "firstSyndromeMatch": record["first_syndrome_match"],
                        "iterationsCompleted": record["iterations_completed"],
                        "termination": record["termination"],
                        "clippedEvents": record["clipped_events"],
                        "residualClass": record["outcome"]["residual_class"],
                        "syndromeMatchFinal": record["outcome"]["syndrome_match"],
                        "residualWeight": record["outcome"]["residual_weight"],
                        "exactMatch": record["outcome"]["exact_match"],
                        "graphHash": graph_hash,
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

        if affine_manifest is not None:
            with (affine_dir / "summary.csv").open(newline="", encoding="utf-8") as handle:
                for row in csv.DictReader(handle):
                    support_row = {
                        "codeId": code_id,
                        "codeName": code_name,
                        "decoder": "affine_binary",
                        "representative": row["representative"],
                        "support": row["support"],
                        "residualClass": row["residual_class"],
                        "size": int(row["size"]),
                        "meanAbsAveraged": float(row["mean_abs_averaged_llr"]),
                        "sumAbsAveraged": float(row["sum_abs_averaged_llr"]),
                        "meanAbsoluteValue": float(row["mean_averaged_abs_llr"]),
                        "rmsDeviation": float(row["rms_deviation"]),
                        "maxDeviation": float(row["max_deviation"]),
                        "meanSignFlips": float(row["mean_sign_flips"]),
                        "periodTwoAmplitude": float(row["mean_period_two_amplitude"]),
                        "lagTwoResidual": float(row["mean_lag_two_residual"]),
                    }
                    support_metric_rows.append(support_row)
                    run_support_metrics[("affine_binary", row["representative"], row["support"])] = support_row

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
            code_row["affineRepresentativeMaxDelta"] = (
                float(
                    np.max(
                        np.abs(
                            affine_arrays["affine_binary_first_llr"]
                            - affine_arrays["affine_binary_complement_llr"]
                        )
                    )
                )
                if affine_arrays
                else None
            )
            for representative in ("first", "complement"):
                binary = traces[f"binary_{representative}_llr"]
                bp4_logs = traces[f"bp4_{representative}_log_weights"]
                contrast = traces[f"bp4_{representative}_identity_vs_stabilizer_pauli"]
                any_error = traces[f"bp4_{representative}_identity_vs_any_error_llr"]
                entropy = traces[f"bp4_{representative}_pauli_entropy"]
                probabilities = np.exp(bp4_logs)
                affine_llr = affine_arrays.get(f"affine_binary_{representative}_llr")
                affine_probability = affine_arrays.get(f"affine_binary_{representative}_probability")
                affine_member_0 = affine_arrays.get(f"affine_binary_{representative}_member_0_llr")
                affine_member_1 = affine_arrays.get(f"affine_binary_{representative}_member_1_llr")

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
                                "affineBinaryLlr": None if affine_llr is None else float(affine_llr[iteration, qubit]),
                                "affineBinaryProbability": None if affine_probability is None else float(affine_probability[iteration, qubit]),
                                "affineMember0Llr": None if affine_member_0 is None else float(affine_member_0[iteration, qubit]),
                                "affineMember1Llr": None if affine_member_1 is None else float(affine_member_1[iteration, qubit]),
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
                    affine_tail = None if affine_llr is None else affine_llr[tail_slice, qubit]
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
                            "affineBinaryAverage": None if affine_tail is None else float(affine_tail.mean()),
                            "affineBinaryAbsAverage": None if affine_tail is None else float(abs(affine_tail.mean())),
                            "affineBinaryMeanAbsolute": None if affine_tail is None else float(np.abs(affine_tail).mean()),
                            "affineBinaryRmsDeviation": None if affine_tail is None else float(np.sqrt(np.mean((affine_tail - affine_tail.mean()) ** 2))),
                        }
                    )

                decoder_values = [("binary", binary), ("bp4", contrast)]
                if affine_llr is not None:
                    decoder_values.append(("affine_binary", affine_llr))
                for decoder, values in decoder_values:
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

    literature_campaigns = (LITERATURE, LITERATURE_NEW)
    literature_manifests = []
    for campaign in literature_campaigns:
        manifest_path = campaign / "manifest.json"
        if not manifest_path.exists():
            raise RuntimeError(f"literature diagnostics campaign is incomplete: {campaign}")
        literature_manifests.append((campaign, json.loads(manifest_path.read_text(encoding="utf-8"))))
    literature_code_rows: list[dict] = []
    literature_summary_rows: list[dict] = []
    literature_pair_rows: list[dict] = []
    literature_score_rows: list[dict] = []
    literature_trace_rows: list[dict] = []
    literature_tail_rows: list[dict] = []
    recovery_grid_rows: list[dict] = []
    literature_source_files = [
        str((campaign / "manifest.json").relative_to(ROOT)) for campaign, _ in literature_manifests
    ]
    metric_aliases = {
        "signed_llr_accumulation": "signedAccumulation",
        "probability_variation_tail20": "probabilityVariation",
        "uncertainty_instability_tail20": "uncertaintyInstability",
        "rewinding_score": "rewindingScore",
        "message_sign_changes": "messageSignChanges",
        "hard_decision_flip_count": "hardDecisionFlips",
    }
    for literature_root, literature_manifest in literature_manifests:
      for case in literature_manifest["cases"]:
        name = case["code"]["name"]
        case_dir = literature_root / name
        summary_path = case_dir / "summary.json"
        pairs_path = case_dir / "pairs.csv.gz"
        metrics_path = case_dir / "metrics.csv.gz"
        representative_path = case_dir / "representative.npz"
        literature_source_files.extend(str(path.relative_to(ROOT)) for path in (summary_path, pairs_path, metrics_path, representative_path))
        literature_code_rows.append(
            {
                "codeId": name,
                "displayName": LITERATURE_LABELS[name],
                "n": case["code"]["n"],
                "k": case["code"]["k"],
                "xChecks": case["code"]["x_checks"],
                "zChecks": case["code"]["z_checks"],
                "checkWeights": ", ".join(map(str, case["code"]["x_check_weights"])),
                "eligibleStabilizers": case["eligible_stabilizers"],
                "pairs": case["pairs"],
                "uniqueSyndromes": case["unique_syndromes"],
                "matrixHash": case["code"]["matrix_hash"],
            }
        )
        for key, values in case["metric_summaries"].items():
            decoder, metric = key.split("/", 1)
            literature_summary_rows.append(
                {
                    "codeId": name,
                    "displayName": LITERATURE_LABELS[name],
                    "decoder": decoder,
                    "metric": metric,
                    "expectedDirection": values["expected_direction"],
                    "instances": values["instances"],
                    "meanRawAuroc": values["mean_raw_auroc"],
                    "meanDirectedAuroc": values["mean_directed_auroc"],
                    "medianDirectedAuroc": values["median_directed_auroc"],
                    "q10DirectedAuroc": values["q10_directed_auroc"],
                    "q90DirectedAuroc": values["q90_directed_auroc"],
                    "meanRetentionAuroc": values["mean_retention_auroc"],
                    "directionAgreementRate": values["direction_agreement_rate"],
                    "meanPrecisionAtWeight": values["mean_precision_at_weight"],
                    "strictRecoveryRate": values["strict_recovery_rate"],
                    "medianSeparationMargin": values["median_separation_margin"],
                }
            )
        with gzip.open(pairs_path, "rt", encoding="utf-8") as handle:
            first_pair = next(csv.DictReader(handle))
        support = {int(value) for value in first_pair["stabilizer_support"].split()}
        first = {int(value) for value in first_pair["first_support"].split()}
        with np.load(representative_path) as representative:
            binary_trace = representative["binary_trace"]
            bp4_trace = representative["bp4_sector_trace"]
            tail_window = min(6, binary_trace.shape[0])
            for qubit in range(case["code"]["n"]):
                role = "first" if qubit in first else "complement" if qubit in support else "outside"
                row = {"codeId": name, "qubit": qubit, "supportRole": role}
                for decoder in ("binary", "bp4"):
                    for metric, alias in metric_aliases.items():
                        row[f"{decoder}{alias[0].upper()}{alias[1:]}"] = float(representative[f"{decoder}_{metric}"][qubit])
                literature_score_rows.append(row)
                binary_tail = binary_trace[-tail_window:, qubit]
                bp4_tail = bp4_trace[-tail_window:, qubit]
                literature_tail_rows.append(
                    {
                        "codeId": name,
                        "qubit": qubit,
                        "supportRole": role,
                        "window": tail_window,
                        "binaryAverage": float(binary_tail.mean()),
                        "binaryAbsAverage": float(abs(binary_tail.mean())),
                        "binaryMeanAbsolute": float(np.abs(binary_tail).mean()),
                        "binaryRmsDeviation": float(np.sqrt(np.mean((binary_tail - binary_tail.mean()) ** 2))),
                        "bp4Average": float(bp4_tail.mean()),
                        "bp4AbsAverage": float(abs(bp4_tail.mean())),
                        "bp4MeanAbsolute": float(np.abs(bp4_tail).mean()),
                        "bp4RmsDeviation": float(np.sqrt(np.mean((bp4_tail - bp4_tail.mean()) ** 2))),
                    }
                )
                for iteration in range(binary_trace.shape[0]):
                    literature_trace_rows.append(
                        {
                            "codeId": name,
                            "iteration": iteration + 1,
                            "qubit": qubit,
                            "supportRole": role,
                            "binaryLlr": float(binary_trace[iteration, qubit]),
                            "bp4SectorLlr": float(bp4_trace[iteration, qubit]),
                        }
                    )
        pivot: dict[tuple[int, str], dict] = {}
        with gzip.open(metrics_path, "rt", encoding="utf-8") as handle:
            for metric_row in csv.DictReader(handle):
                key = (int(metric_row["pair_index"]), metric_row["decoder"])
                row = pivot.setdefault(
                    key,
                    {
                        "codeId": name,
                        "pairIndex": key[0],
                        "decoder": key[1],
                        "stabilizerIndex": int(metric_row["stabilizer_index"]),
                        "splitIndex": int(metric_row["split_index"]),
                        "checkWeight": int(metric_row["check_weight"]),
                    },
                )
                alias = metric_aliases[metric_row["metric"]]
                row[f"{alias}Auroc"] = float(metric_row["directed_auroc"])
                row[f"{alias}Precision"] = float(metric_row["precision_at_weight"])
            literature_pair_rows.extend(pivot.values())

    strict_by_key = {
        (row["codeId"], row["decoder"], row["metric"]): row
        for row in literature_summary_rows
    }
    top1_by_key: dict[tuple[str, str, str], dict] = {}
    with TOP1_SUPPORT.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            if (
                row["sector"] != "x"
                or row["metric_family"] != "literature"
                or row["window"] != "20"
            ):
                continue
            key = (row["code"], row["decoder"], row["metric"])
            if key in top1_by_key:
                raise RuntimeError(f"duplicate top-one grid row: {key}")
            top1_by_key[key] = row
    if strict_by_key.keys() != top1_by_key.keys():
        missing_top1 = sorted(strict_by_key.keys() - top1_by_key.keys())
        missing_strict = sorted(top1_by_key.keys() - strict_by_key.keys())
        raise RuntimeError(
            f"recovery-grid population mismatch; missing top-one={missing_top1}, "
            f"missing strict={missing_strict}"
        )
    for key, strict_row in strict_by_key.items():
        top1_row = top1_by_key[key]
        if int(strict_row["instances"]) != int(top1_row["instances"]):
            raise RuntimeError(f"recovery-grid denominator mismatch for {key}")
        recovery_grid_rows.append(
            {
                "codeId": strict_row["codeId"],
                "displayName": strict_row["displayName"],
                "decoder": strict_row["decoder"],
                "metric": strict_row["metric"],
                "instances": strict_row["instances"],
                "strictFullSupportRecoveryRate": strict_row["strictRecoveryRate"],
                "deterministicTop1RecoveryRate": float(top1_row["deterministic_top1_rate"]),
                "top1TieIncidence": float(top1_row["tie_incidence"]),
                "top1TieBreak": "descending directed score, then smallest qubit index",
            }
        )
    literature_source_files.append(str(TOP1_SUPPORT.relative_to(ROOT)))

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
        {
            "label": "Affine binary ensemble marginal",
            "definition": "Two distinct H matrices each append one validated weight-one splitter row with odd overlap on the selected stabilizer. BP runs on both using the injected representative's added syndrome bit; P(error=1) is averaged per qubit and iteration, then converted back to an LLR.",
            "formula": "LLR_ens = log((1 - mean_m P_m(error=1)) / mean_m P_m(error=1))",
        },
        {
            "label": "Literature diagnostic ranking",
            "definition": "Directed AUROC ranks the known full stabilizer support against all outside qubits. Signed accumulation is negated because low values are the published ambiguity signal; the other five scores rank high values first. Retention AUROC ignores direction and measures max(AUROC, 1-AUROC).",
        },
        {
            "label": "Strict full-support recovery rate",
            "definition": "Fraction of exhaustive half-stabilizer instances for which every directed score on the known full stabilizer support is strictly greater than every outside-qubit score, with a 1e-12 tolerance.",
            "formula": "mean_instance( min(score[support]) > max(score[outside]) + 1e-12 )",
            "componentIds": [
                "recovery-grid-full-binary",
                "recovery-grid-full-bp4",
            ],
        },
        {
            "label": "Deterministic leading-qubit recovery rate",
            "definition": "Fraction of exhaustive half-stabilizer instances for which the first qubit in the stable directed-score ordering belongs to the known full stabilizer support. Exact score ties are resolved by the smallest qubit index.",
            "formula": "mean_instance( first(argsort(-directed_score, qubit_index)) in support )",
            "componentIds": [
                "recovery-grid-top1-binary",
                "recovery-grid-top1-bp4",
            ],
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
            "literature_code_metadata": {
                "rows": literature_code_rows,
                "source": source_metadata("Validated exhaustive literature-diagnostic populations", literature_source_files, definitions),
            },
            "literature_metric_summary": {
                "rows": literature_summary_rows,
                "source": source_metadata("Cross-code exhaustive diagnostic ranking summaries", literature_source_files, definitions),
            },
            "literature_pair_results": {
                "rows": literature_pair_rows,
                "source": source_metadata("Complete per-pair directed AUROC and precision results", literature_source_files, definitions),
            },
            "literature_representative_scores": {
                "rows": literature_score_rows,
                "source": source_metadata("Per-qubit scores for the first exhaustive pair of each code", literature_source_files, definitions),
            },
            "literature_representative_traces": {
                "rows": literature_trace_rows,
                "source": source_metadata("Complete representative binary-BP and BP4 X-sector traces", literature_source_files, definitions),
            },
            "literature_time_averaged_marginals": {
                "rows": literature_tail_rows,
                "source": source_metadata("Representative six-iteration time-averaged marginals", literature_source_files, definitions),
            },
            "diagnostic_recovery_grid": {
                "rows": recovery_grid_rows,
                "source": source_metadata(
                    "Code-by-diagnostic strict full-support and deterministic leading-qubit recovery rates",
                    literature_source_files,
                    definitions,
                ),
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
                "literature_metric_summary": len(literature_summary_rows),
                "literature_pair_results": len(literature_pair_rows),
                "literature_representative_scores": len(literature_score_rows),
                "literature_representative_traces": len(literature_trace_rows),
                "literature_time_averaged_marginals": len(literature_tail_rows),
                "diagnostic_recovery_grid": len(recovery_grid_rows),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
