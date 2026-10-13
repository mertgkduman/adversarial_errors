"""Exhaustively evaluate source-locked BP-dynamics diagnostics on the full code suite."""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import math
import shutil
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np

from adversarial_errors.batch import batched_binary_traces, batched_bp4_traces
from adversarial_errors.codes import (
    b1_lifted_product_code,
    bb_code,
    color_code,
    four_dimensional_toric_code,
    literature_candidate_suite,
    surface_code,
    x_cube_code,
)
from adversarial_errors.diagnostics import (
    LITERATURE_SCORE_DIRECTIONS,
    bp4_sector_llr,
    literature_marginal_scores,
    rank_support_score,
)
from adversarial_errors.experiments import environment_provenance
from adversarial_errors.pairs import eligible_stabilizers, make_adversarial_pair

ROOT = Path(__file__).resolve().parents[1]
METRIC_NAMES = tuple(LITERATURE_SCORE_DIRECTIONS)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _suite() -> tuple[Any, ...]:
    return (
        surface_code(3),
        surface_code(7),
        color_code(3),
        color_code(7),
        color_code(11),
        bb_code(72),
        bb_code(144),
        four_dimensional_toric_code(2),
        x_cube_code(3),
        b1_lifted_product_code(),
    )


def _new_literature_suite() -> tuple[Any, ...]:
    return literature_candidate_suite()


def _full_x_syndrome(code: Any, binary_syndrome: np.ndarray) -> np.ndarray:
    return np.concatenate([np.zeros(code.hx.shape[0], dtype=np.uint8), binary_syndrome])


def _scores(trace: np.ndarray, message: Any) -> dict[str, np.ndarray]:
    marginal = [literature_marginal_scores(item) for item in trace]
    scores = {name: np.stack([item[name] for item in marginal]) for name in marginal[0]}
    scores.update(
        {
            "rewinding_score": message.rewinding_score,
            "message_sign_changes": message.message_sign_changes,
            "hard_decision_flip_count": message.hard_decision_flip_count.astype(np.float64),
        }
    )
    return scores


def _summary(aggregate: dict[tuple[str, str], dict[str, Any]]) -> dict[str, Any]:
    output: dict[str, Any] = {}
    for (decoder, metric), values in sorted(aggregate.items()):
        directed = np.asarray(values["directed"], dtype=np.float64)
        raw = np.asarray(values["raw"], dtype=np.float64)
        precision = np.asarray(values["precision"], dtype=np.float64)
        margins = np.asarray(values["margins"], dtype=np.float64)
        output[f"{decoder}/{metric}"] = {
            "instances": int(directed.size),
            "expected_direction": LITERATURE_SCORE_DIRECTIONS[metric],
            "mean_raw_auroc": float(raw.mean()),
            "mean_directed_auroc": float(directed.mean()),
            "median_directed_auroc": float(np.median(directed)),
            "q10_directed_auroc": float(np.quantile(directed, 0.1)),
            "q90_directed_auroc": float(np.quantile(directed, 0.9)),
            "mean_retention_auroc": float(np.maximum(raw, 1.0 - raw).mean()),
            "direction_agreement_rate": float(np.mean(directed > 0.5)),
            "mean_precision_at_weight": float(precision.mean()),
            "strict_recovery_rate": float(values["strict"] / directed.size),
            "median_separation_margin": float(np.median(margins)),
        }
    return output


def _run_code(output: Path, code: Any, batch_size: int, limit: int | None) -> dict[str, Any]:
    case_dir = output / code.name
    complete_path = case_dir / "_COMPLETE.json"
    if complete_path.exists() and limit is None:
        return json.loads((case_dir / "summary.json").read_text())
    if case_dir.exists():
        shutil.rmtree(case_dir)
    case_dir.mkdir(parents=True)

    pair_rows: list[dict[str, Any]] = []
    syndromes: list[np.ndarray] = []
    full_syndromes: list[np.ndarray] = []
    syndrome_lookup: dict[bytes, int] = {}
    for stabilizer_index in eligible_stabilizers(code, "x"):
        weight = int(code.hx[stabilizer_index].sum())
        for split_index in range(math.comb(weight, weight // 2) // 2):
            if limit is not None and len(pair_rows) >= limit:
                break
            pair = make_adversarial_pair(
                code,
                sector="x",
                stabilizer_index=stabilizer_index,
                selection="exhaustive",
                selection_index=split_index,
                error_rate=0.05,
            )
            key = pair.syndrome.tobytes()
            if key not in syndrome_lookup:
                syndrome_lookup[key] = len(syndromes)
                syndromes.append(np.asarray(pair.syndrome))
                full_syndromes.append(_full_x_syndrome(code, pair.syndrome))
            support = tuple(sorted(pair.first_support + pair.complement_support))
            pair_rows.append(
                {
                    "pair_index": len(pair_rows),
                    "stabilizer_index": stabilizer_index,
                    "split_index": split_index,
                    "check_weight": weight,
                    "first_support": " ".join(map(str, pair.first_support)),
                    "complement_support": " ".join(map(str, pair.complement_support)),
                    "stabilizer_support": " ".join(map(str, support)),
                    "pair_hash": pair.pair_hash,
                    "unique_syndrome_index": syndrome_lookup[key],
                    "proof_all": all(pair.proof.values()),
                    "equal_posterior": pair.equal_posterior,
                }
            )
        if limit is not None and len(pair_rows) >= limit:
            break
    if not pair_rows or not all(row["proof_all"] and row["equal_posterior"] for row in pair_rows):
        raise AssertionError(f"{code.name}: invalid exhaustive pair population")

    pairs_path = case_dir / "pairs.csv.gz"
    with gzip.open(pairs_path, "wt", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(pair_rows[0]))
        writer.writeheader()
        writer.writerows(pair_rows)

    by_syndrome: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for row in pair_rows:
        by_syndrome[int(row["unique_syndrome_index"])].append(row)

    fields = [
        "pair_index", "stabilizer_index", "split_index", "check_weight", "unique_syndrome_index",
        "decoder", "metric", "expected_direction", "raw_auroc", "directed_auroc", "retention_auroc",
        "precision_at_weight", "strict_separation", "separation_margin", "support_mean", "outside_mean",
        "support_minimum", "outside_maximum",
    ]
    aggregate: dict[tuple[str, str], dict[str, Any]] = {}
    representative: dict[str, np.ndarray] = {}
    metrics_path = case_dir / "metrics.csv.gz"
    with gzip.open(metrics_path, "wt", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for start in range(0, len(syndromes), batch_size):
            stop = min(start + batch_size, len(syndromes))
            binary = batched_binary_traces(
                code.hz,
                np.stack(syndromes[start:stop]),
                error_rate=0.05,
                iterations=20,
                collect_literature_diagnostics=True,
            )
            bp4 = batched_bp4_traces(
                code.pauli_checks,
                np.stack(full_syndromes[start:stop]),
                error_rate=0.05,
                iterations=20,
                collect_literature_diagnostics=True,
                diagnostic_sector="x",
            )
            assert binary.literature is not None and bp4.literature is not None
            bp4_scalar = np.stack([bp4_sector_llr(item, "x") for item in bp4.trace])
            binary_scores = _scores(binary.trace, binary.literature)
            bp4_scores = _scores(bp4_scalar, bp4.literature)
            if start == 0:
                representative = {
                    "binary_trace": binary.trace[0],
                    "bp4_sector_trace": bp4_scalar[0],
                    "syndrome": syndromes[0],
                    **{f"binary_{name}": values[0] for name, values in binary_scores.items()},
                    **{f"bp4_{name}": values[0] for name, values in bp4_scores.items()},
                }
            for local_index in range(stop - start):
                syndrome_index = start + local_index
                for pair_row in by_syndrome[syndrome_index]:
                    support = np.fromstring(pair_row["stabilizer_support"], sep=" ", dtype=np.int64)
                    for decoder, score_map in (("binary", binary_scores), ("bp4", bp4_scores)):
                        for metric, batch_values in score_map.items():
                            raw_score = batch_values[local_index]
                            raw_ranking = rank_support_score(raw_score, support)
                            direction = LITERATURE_SCORE_DIRECTIONS[metric]
                            directed_score = -raw_score if direction == "low" else raw_score
                            ranking = rank_support_score(directed_score, support)
                            writer.writerow(
                                {
                                    **{key: pair_row[key] for key in (
                                        "pair_index", "stabilizer_index", "split_index", "check_weight",
                                        "unique_syndrome_index",
                                    )},
                                    "decoder": decoder,
                                    "metric": metric,
                                    "expected_direction": direction,
                                    "raw_auroc": raw_ranking.auroc,
                                    "directed_auroc": ranking.auroc,
                                    "retention_auroc": max(raw_ranking.auroc, 1.0 - raw_ranking.auroc),
                                    "precision_at_weight": ranking.precision_at_support_size,
                                    "strict_separation": ranking.strict_separation,
                                    "separation_margin": ranking.separation_margin,
                                    "support_mean": ranking.support_mean,
                                    "outside_mean": ranking.outside_mean,
                                    "support_minimum": ranking.support_minimum,
                                    "outside_maximum": ranking.outside_maximum,
                                }
                            )
                            stats = aggregate.setdefault(
                                (decoder, metric),
                                {"raw": [], "directed": [], "precision": [], "margins": [], "strict": 0},
                            )
                            stats["raw"].append(raw_ranking.auroc)
                            stats["directed"].append(ranking.auroc)
                            stats["precision"].append(ranking.precision_at_support_size)
                            stats["margins"].append(ranking.separation_margin)
                            stats["strict"] += int(ranking.strict_separation)
            print(f"{code.name}: {stop}/{len(syndromes)} unique syndromes", flush=True)

    representative_path = case_dir / "representative.npz"
    np.savez_compressed(representative_path, **representative)
    summary = {
        "code": code.validation_record(),
        "sector": "x",
        "eligible_stabilizers": len(eligible_stabilizers(code, "x")),
        "pairs": len(pair_rows),
        "unique_syndromes": len(syndromes),
        "decode_reuse_count": len(pair_rows) - len(syndromes),
        "metric_summaries": _summary(aggregate),
    }
    summary_path = case_dir / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    artifacts = [pairs_path, metrics_path, representative_path, summary_path]
    complete_path.write_text(
        json.dumps(
            {
                "artifacts": {
                    path.name: {"sha256": _sha256(path), "bytes": path.stat().st_size} for path in artifacts
                }
            },
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    return summary


def run(
    output: Path,
    *,
    batch_size: int = 128,
    limit: int | None = None,
    suite: str = "baseline",
) -> dict[str, Any]:
    output.mkdir(parents=True, exist_ok=True)
    codes = _suite() if suite == "baseline" else _new_literature_suite()
    cases = [_run_code(output, code, batch_size, limit) for code in codes]
    manifest = {
        "schema_version": 1,
        "name": f"literature-bp-dynamics-diagnostics-{suite}",
        "population": {
            "selection": "all non-complementary halves of every eligible X stabilizer",
            "codes": len(cases),
            "pairs": int(sum(case["pairs"] for case in cases)),
            "unique_syndromes": int(sum(case["unique_syndromes"] for case in cases)),
            "trace_retention": "complete 20-iteration binary/BP4 traces for the first pair of each code; aggregate diagnostics for every pair",
            "excluded_codes": ["SHYPS"] if suite == "new" else [],
        },
        "decoder": {
            "binary": "exact scalar-LLR definitions",
            "bp4": "CSS X-sector projection; message diagnostics are labeled adaptations",
            "error_rate": 0.05,
            "iterations": 20,
            "clip": 50.0,
            "schedule": "parallel",
            "early_stopping": False,
        },
        "diagnostics": {
            "signed_llr_accumulation": "abs(sum_t L_i(t)); low selects ambiguous support",
            "probability_variation_tail20": "mean absolute q step over final 20% of iterations",
            "uncertainty_instability_tail20": "min(q_final,1-q_final) times tail probability variation",
            "rewinding_score": "(.5 U/maxU + .3 E/maxE + .2 O/maxO) / (abs(final LLR)/maxabs + 1e-12)",
            "message_sign_changes": "per-variable mean incident-edge variable-to-check message sign-change count; MS-PI adaptation",
            "hard_decision_flip_count": "hard-decision changes including comparison to initial all-zero decision",
        },
        "literature_sources": {
            "signed_llr_accumulation": "https://arxiv.org/html/2512.07057v2",
            "probability_variation_tail20": "https://arxiv.org/html/2609.10056v1",
            "uncertainty_instability_tail20": "https://arxiv.org/html/2609.10056v1",
            "rewinding_score": "https://arxiv.org/html/2608.07783v1",
            "message_sign_changes": "https://arxiv.org/html/2501.05021",
            "hard_decision_flip_count": "https://arxiv.org/html/2507.00254v3",
        },
        "cases": cases,
        "provenance": environment_provenance(),
    }
    manifest_path = output / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "results/literature_diagnostics")
    parser.add_argument("--batch-size", type=int, default=128)
    parser.add_argument("--limit", type=int, help="development-only pair limit per code")
    parser.add_argument("--suite", choices=("baseline", "new"), default="baseline")
    args = parser.parse_args()
    manifest = run(args.output, batch_size=args.batch_size, limit=args.limit, suite=args.suite)
    print(json.dumps({"manifest": str(args.output / "manifest.json"), **manifest["population"]}, indent=2))


if __name__ == "__main__":
    main()
