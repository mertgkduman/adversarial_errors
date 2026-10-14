"""Evaluate whether each diagnostic ranks a degeneracy-support qubit first."""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, TextIO

import numpy as np

from adversarial_errors.batch import batched_binary_traces, batched_bp4_traces
from adversarial_errors.codes import (
    CSSCode,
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
    build_marginal_diagnostic_vector,
    evaluate_top_one_support,
    literature_marginal_scores,
)
from adversarial_errors.experiments import environment_provenance

ROOT = Path(__file__).resolve().parents[1]
WINDOWS = (6, 20)
LOW_MARGINAL_SCORES = {"abs_time_mean", "lag_two_residual"}


@dataclass(frozen=True)
class CaseSpec:
    code: CSSCode
    sector: str
    pair_path: Path
    source_campaign: str


@dataclass
class Counts:
    instances: int = 0
    deterministic_hits: int = 0
    any_tied_hits: int = 0
    all_tied_hits: int = 0
    fractional_tie_hits: float = 0.0
    tied_instances: int = 0
    tied_first_size: int = 0
    chance_hits: float = 0.0

    def add(self, result: Any) -> None:
        self.instances += 1
        self.deterministic_hits += int(result.deterministic_hit)
        self.any_tied_hits += int(result.any_tied_hit)
        self.all_tied_hits += int(result.all_tied_hit)
        self.fractional_tie_hits += result.fractional_tie_hit
        self.tied_instances += int(result.tied_first_size > 1)
        self.tied_first_size += result.tied_first_size
        self.chance_hits += result.chance_hit_rate

    def row(self) -> dict[str, float | int]:
        count = self.instances
        chance = self.chance_hits / count
        deterministic = self.deterministic_hits / count
        return {
            "instances": count,
            "deterministic_hits": self.deterministic_hits,
            "deterministic_top1_rate": deterministic,
            "fractional_tie_top1_rate": self.fractional_tie_hits / count,
            "any_tied_top1_rate": self.any_tied_hits / count,
            "all_tied_top1_rate": self.all_tied_hits / count,
            "tie_incidence": self.tied_instances / count,
            "mean_tied_first_size": self.tied_first_size / count,
            "chance_top1_rate": chance,
            "deterministic_uplift_over_chance": deterministic - chance,
            "normalized_deterministic_gain": (deterministic - chance) / (1.0 - chance) if chance < 1.0 else 0.0,
        }


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _open_csv(path: Path) -> TextIO:
    if path.suffix == ".gz":
        return gzip.open(path, "rt", newline="", encoding="utf-8")
    return path.open("r", newline="", encoding="utf-8")


def _case_specs(limit: int | None = None) -> tuple[CaseSpec, ...]:
    specs: list[CaseSpec] = []

    def add(
        code: CSSCode,
        sector: str,
        campaign: str,
        filename: str,
        *,
        directory_name: str | None = None,
    ) -> bool:
        directory = code.name if directory_name is None else directory_name
        specs.append(CaseSpec(code, sector, ROOT / "results" / campaign / directory / filename, campaign))
        return limit is not None and len(specs) >= limit

    baseline_factories = (
        lambda: surface_code(3),
        lambda: surface_code(7),
        lambda: color_code(3),
        lambda: color_code(7),
        lambda: color_code(11),
        lambda: bb_code(72),
        lambda: bb_code(144),
        lambda: four_dimensional_toric_code(2),
        lambda: x_cube_code(3),
        b1_lifted_product_code,
    )
    for factory in baseline_factories:
        if add(factory(), "x", "literature_diagnostics", "pairs.csv.gz"):
            break
    if limit is None or len(specs) < limit:
        for code in literature_candidate_suite():
            if add(code, "x", "literature_code_diagnostics", "pairs.csv.gz"):
                break
    if limit is None or len(specs) < limit:
        for code in (four_dimensional_toric_code(2), x_cube_code(3), b1_lifted_product_code()):
            if add(code, "z", "even_weight_candidates", "pairs.csv", directory_name=f"{code.name}-z"):
                break
    missing = [str(spec.pair_path) for spec in specs if not spec.pair_path.exists()]
    if missing:
        raise FileNotFoundError(f"missing exhaustive pair tables: {missing}")
    return tuple(specs)


def _load_pairs(spec: CaseSpec) -> tuple[list[dict[str, str]], list[list[dict[str, str]]]]:
    with _open_csv(spec.pair_path) as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        raise ValueError(f"{spec.code.name}/{spec.sector}: empty pair table")
    by_syndrome: dict[int, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        if row.get("proof_all") != "True" or row.get("equal_posterior") != "True":
            raise AssertionError(f"{spec.code.name}/{spec.sector}: invalid pair proof")
        by_syndrome[int(row["unique_syndrome_index"])].append(row)
    indices = sorted(by_syndrome)
    if indices != list(range(len(indices))):
        raise AssertionError(f"{spec.code.name}/{spec.sector}: non-contiguous syndrome indices")
    return rows, [by_syndrome[index] for index in indices]


def _syndrome_for_row(spec: CaseSpec, row: dict[str, str]) -> tuple[np.ndarray, np.ndarray]:
    support = np.fromstring(row["first_support"], sep=" ", dtype=np.int64)
    if spec.sector == "x":
        binary = np.mod(spec.code.hz[:, support].sum(axis=1), 2).astype(np.uint8)
        full = np.concatenate([np.zeros(spec.code.hx.shape[0], dtype=np.uint8), binary])
    else:
        binary = np.mod(spec.code.hx[:, support].sum(axis=1), 2).astype(np.uint8)
        full = np.concatenate([binary, np.zeros(spec.code.hz.shape[0], dtype=np.uint8)])
    return binary, full


def _literature_scores(trace: np.ndarray, messages: Any) -> dict[str, np.ndarray]:
    marginal = [literature_marginal_scores(item) for item in trace]
    scores = {name: np.stack([item[name] for item in marginal]) for name in marginal[0]}
    scores.update(
        {
            "rewinding_score": messages.rewinding_score,
            "message_sign_changes": messages.message_sign_changes,
            "hard_decision_flip_count": messages.hard_decision_flip_count.astype(np.float64),
        }
    )
    return scores


def _marginal_scores(trace: np.ndarray) -> Iterable[tuple[str, int, str, np.ndarray]]:
    for window in WINDOWS:
        vector = build_marginal_diagnostic_vector(trace, window)
        for index, name in enumerate(vector.feature_names):
            direction = "low" if name in LOW_MARGINAL_SCORES else "high"
            yield name, window, direction, vector.raw[:, index]
        for index, name in enumerate(vector.group_names):
            yield name, window, "high", vector.group_scores[:, index]
        yield "composite", window, "high", vector.composite


def _score_one(
    aggregate: dict[tuple[str, ...], Counts],
    case_key: tuple[str, str, str, int, str, str],
    score: np.ndarray,
    direction: str,
    support: np.ndarray,
) -> None:
    directed = -score if direction == "low" else score
    result = evaluate_top_one_support(directed, support)
    aggregate[case_key].add(result)


def _run_case(spec: CaseSpec, batch_size: int) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    pair_rows, by_syndrome = _load_pairs(spec)
    binary_syndromes: list[np.ndarray] = []
    full_syndromes: list[np.ndarray] = []
    for rows in by_syndrome:
        binary, full = _syndrome_for_row(spec, rows[0])
        binary_syndromes.append(binary)
        full_syndromes.append(full)

    aggregate: dict[tuple[str, ...], Counts] = defaultdict(Counts)
    opposing = spec.code.hz if spec.sector == "x" else spec.code.hx
    for start in range(0, len(by_syndrome), batch_size):
        stop = min(start + batch_size, len(by_syndrome))
        binary = batched_binary_traces(
            opposing,
            np.stack(binary_syndromes[start:stop]),
            error_rate=0.05,
            iterations=20,
            clip=50.0,
            collect_literature_diagnostics=True,
        )
        bp4 = batched_bp4_traces(
            spec.code.pauli_checks,
            np.stack(full_syndromes[start:stop]),
            error_rate=0.05,
            iterations=20,
            clip=50.0,
            collect_literature_diagnostics=True,
            diagnostic_sector=spec.sector,
        )
        assert binary.literature is not None and bp4.literature is not None
        bp4_scalar = np.stack([bp4_sector_llr(item, spec.sector) for item in bp4.trace])
        literature = {
            "binary": _literature_scores(binary.trace, binary.literature),
            "bp4": _literature_scores(bp4_scalar, bp4.literature),
        }
        traces = {"binary": binary.trace, "bp4": bp4_scalar}

        for local_index, syndrome_rows in enumerate(by_syndrome[start:stop]):
            for pair_row in syndrome_rows:
                support = np.fromstring(pair_row["stabilizer_support"], sep=" ", dtype=np.int64)
                for decoder, batch_trace in traces.items():
                    trace = batch_trace[local_index]
                    for metric, window, direction, score in _marginal_scores(trace):
                        key = (decoder, "marginal", str(window), metric, direction, spec.source_campaign)
                        _score_one(aggregate, key, score, direction, support)
                    for metric, batch_score in literature[decoder].items():
                        direction = LITERATURE_SCORE_DIRECTIONS[metric]
                        key = (decoder, "literature", "20", metric, direction, spec.source_campaign)
                        _score_one(aggregate, key, batch_score[local_index], direction, support)
        print(
            f"{spec.code.name}/{spec.sector}: replayed {stop}/{len(by_syndrome)} unique syndromes "
            f"for {len(pair_rows)} exhaustive pairs",
            flush=True,
        )

    rows: list[dict[str, Any]] = []
    for (decoder, family, window, metric, direction, source), counts in sorted(aggregate.items()):
        rows.append(
            {
                "code": spec.code.name,
                "sector": spec.sector,
                "n": spec.code.n,
                "source_campaign": source,
                "decoder": decoder,
                "metric_family": family,
                "window": window,
                "metric": metric,
                "direction": direction,
                **counts.row(),
            }
        )
    metadata = {
        "code": spec.code.name,
        "sector": spec.sector,
        "n": spec.code.n,
        "pairs": len(pair_rows),
        "unique_syndromes": len(by_syndrome),
        "source_campaign": spec.source_campaign,
        "pair_table": str(spec.pair_path.relative_to(ROOT)),
    }
    return rows, metadata


def _aggregate_overall(case_rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[tuple[str, str, str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in case_rows:
        key = (row["decoder"], row["metric_family"], row["window"], row["metric"], row["direction"])
        grouped[key].append(row)
    output: list[dict[str, Any]] = []
    for (decoder, family, window, metric, direction), rows in sorted(grouped.items()):
        total = sum(int(row["instances"]) for row in rows)
        deterministic_hits = sum(int(row["deterministic_hits"]) for row in rows)
        output.append(
            {
                "decoder": decoder,
                "metric_family": family,
                "window": window,
                "metric": metric,
                "direction": direction,
                "case_count": len(rows),
                "instances": total,
                "micro_deterministic_top1_rate": deterministic_hits / total,
                "macro_deterministic_top1_rate": float(np.mean([row["deterministic_top1_rate"] for row in rows])),
                "micro_fractional_tie_top1_rate": sum(
                    row["fractional_tie_top1_rate"] * row["instances"] for row in rows
                )
                / total,
                "macro_fractional_tie_top1_rate": float(
                    np.mean([row["fractional_tie_top1_rate"] for row in rows])
                ),
                "micro_any_tied_top1_rate": sum(row["any_tied_top1_rate"] * row["instances"] for row in rows)
                / total,
                "micro_all_tied_top1_rate": sum(row["all_tied_top1_rate"] * row["instances"] for row in rows)
                / total,
                "micro_tie_incidence": sum(row["tie_incidence"] * row["instances"] for row in rows) / total,
                "micro_chance_top1_rate": sum(row["chance_top1_rate"] * row["instances"] for row in rows) / total,
                "macro_chance_top1_rate": float(np.mean([row["chance_top1_rate"] for row in rows])),
            }
        )
    return output


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def _metric_label(row: dict[str, Any]) -> str:
    suffix = f" w{row['window']}" if row["metric_family"] == "marginal" else ""
    return f"{row['metric']}{suffix}"


def _render_results(case_rows: list[dict[str, Any]], overall: list[dict[str, Any]], population: dict[str, Any]) -> str:
    macro_winners = {
        decoder: max(
            (row for row in overall if row["decoder"] == decoder),
            key=lambda row: row["macro_deterministic_top1_rate"],
        )
        for decoder in ("binary", "bp4")
    }
    micro_winners = {
        decoder: max(
            (row for row in overall if row["decoder"] == decoder),
            key=lambda row: row["micro_deterministic_top1_rate"],
        )
        for decoder in ("binary", "bp4")
    }
    perfect_cases: dict[str, int] = {}
    for decoder in ("binary", "bp4"):
        grouped: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
        for row in case_rows:
            if row["decoder"] == decoder:
                grouped[(row["code"], row["sector"])].append(row)
        perfect_cases[decoder] = sum(
            max(item["deterministic_top1_rate"] for item in rows) >= 1.0 - 1e-12 for rows in grouped.values()
        )
    lines = [
        "# Top-1 degeneracy-support recovery",
        "",
        "This campaign asks a weaker, decoder-relevant question than complete support recovery: after applying each metric's predeclared direction, is the **first-ranked qubit** in the full stabilizer support (injected half union complement)?",
        "",
        "## Population and scoring",
        "",
        f"- {population['pairs']:,} exhaustive half-stabilizer pairs across {population['case_count']} code/sector cases and {population['code_count']} distinct codes.",
        "- Binary BP and BP4, p=0.05, 20 fixed parallel iterations, clip 50, no early stopping.",
        "- `deterministic_top1_rate` uses descending score and the smallest qubit index for an exact tie, matching the project's stable ordering.",
        "- `fractional_tie_top1_rate` gives a tied support leader weight `support leaders / all leaders`; it is the expected hit rate under random tie-breaking.",
        "- `any_tied` is optimistic and `all_tied` is conservative. Ground truth is used only to evaluate the selected position.",
        "- Macro rates weight every code/sector case equally; micro rates weight every exhaustive pair equally and are dominated by the largest code families.",
        "",
        "## Main findings",
        "",
        f"- **Binary BP macro winner:** `{_metric_label(macro_winners['binary'])}` finds a support qubit first in {macro_winners['binary']['macro_deterministic_top1_rate']:.2%} of an equally weighted code/sector population ({macro_winners['binary']['macro_fractional_tie_top1_rate']:.2%} with fractional tie credit).",
        f"- **BP4 macro winner:** `{_metric_label(macro_winners['bp4'])}` reaches {macro_winners['bp4']['macro_deterministic_top1_rate']:.2%} ({macro_winners['bp4']['macro_fractional_tie_top1_rate']:.2%} fractional-tie).",
        f"- **Pair-weighted micro winner:** `{_metric_label(micro_winners['binary'])}` for binary BP at {micro_winners['binary']['micro_deterministic_top1_rate']:.2%}, and `{_metric_label(micro_winners['bp4'])}` for BP4 at {micro_winners['bp4']['micro_deterministic_top1_rate']:.2%}.",
        f"- At least one metric is perfect on {perfect_cases['binary']}/{population['case_count']} binary cases and {perfect_cases['bp4']}/{population['case_count']} BP4 cases. The main exceptions are color d=7/d=11 and X-cube.",
        "- The weaker top-1 target changes the conclusion from complete-support recovery: sign/message/hard-decision dynamics become more reliable cross-code branch signals than RMS or the fixed composite vector.",
        "",
        "## Overall metric ranking",
        "",
    ]
    for decoder in ("binary", "bp4"):
        selected = sorted(
            (row for row in overall if row["decoder"] == decoder),
            key=lambda row: (-row["macro_deterministic_top1_rate"], -row["micro_deterministic_top1_rate"], _metric_label(row)),
        )
        lines.extend(
            [
                f"### {decoder.upper()}",
                "",
                "| Metric | Family | Direction | Macro top-1 | Micro top-1 | Fractional ties (macro) | Tie incidence | Chance (macro) |",
                "|---|---|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for row in selected:
            lines.append(
                f"| `{_metric_label(row)}` | {row['metric_family']} | {row['direction']} | "
                f"{row['macro_deterministic_top1_rate']:.2%} | {row['micro_deterministic_top1_rate']:.2%} | "
                f"{row['macro_fractional_tie_top1_rate']:.2%} | {row['micro_tie_incidence']:.2%} | "
                f"{row['macro_chance_top1_rate']:.2%} |"
            )
        lines.append("")

    lines.extend(
        [
            "## Best metric by code and decoder",
            "",
            "Ties at the maximum deterministic top-1 rate are retained.",
            "",
            "| Code/sector | Decoder | Best metric(s) | Top-1 rate | Fractional-tie rate | Chance |",
            "|---|---|---|---:|---:|---:|",
        ]
    )
    by_case: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in case_rows:
        by_case[(row["code"], row["sector"], row["decoder"])].append(row)
    for (code, sector, decoder), rows in sorted(by_case.items()):
        best = max(row["deterministic_top1_rate"] for row in rows)
        winners = [row for row in rows if abs(row["deterministic_top1_rate"] - best) <= 1e-12]
        labels = ", ".join(f"`{_metric_label(row)}`" for row in winners)
        fractional = max(row["fractional_tie_top1_rate"] for row in winners)
        lines.append(
            f"| {code}/{sector.upper()} | {decoder} | {labels} | {best:.2%} | {fractional:.2%} | "
            f"{winners[0]['chance_top1_rate']:.2%} |"
        )

    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "- Top-1 recovery is intentionally weaker than AUROC, precision at stabilizer weight, or strict full-support separation. A metric may be useful for branching even when it cannot order the entire support first.",
            "- Deterministic and fractional-tie rates should be read together. A large gap means apparent performance depends on qubit-index tie-breaking.",
            "- The chance column is the mean stabilizer-support fraction, not 50%; top-1 rates should be compared with that code-size-dependent baseline.",
            "- These are adversarial half-stabilizer errors at the campaign's fixed decoder settings. They do not directly estimate ordinary random-error decoding performance.",
            "",
            "## Artifacts",
            "",
            "- `top1_by_code.csv`: every code/sector × decoder × metric aggregate.",
            "- `top1_overall.csv`: macro and micro summaries across all cases.",
            "- `summary.json`: machine-readable population, winners, and complete aggregate rows.",
            "- `manifest.json`: source populations, definitions, decoder configuration, and provenance.",
            "",
        ]
    )
    return "\n".join(lines)


def run(output: Path, *, batch_size: int = 64, limit_cases: int | None = None) -> dict[str, Any]:
    output.mkdir(parents=True, exist_ok=True)
    specs = _case_specs(limit_cases)
    case_rows: list[dict[str, Any]] = []
    cases: list[dict[str, Any]] = []
    for spec in specs:
        rows, metadata = _run_case(spec, batch_size)
        case_rows.extend(rows)
        cases.append(metadata)

    overall = _aggregate_overall(case_rows)
    population = {
        "case_count": len(cases),
        "code_count": len({case["code"] for case in cases}),
        "pairs": sum(case["pairs"] for case in cases),
        "unique_syndromes": sum(case["unique_syndromes"] for case in cases),
    }
    by_code_path = output / "top1_by_code.csv"
    overall_path = output / "top1_overall.csv"
    _write_csv(by_code_path, case_rows)
    _write_csv(overall_path, overall)

    winners: dict[str, Any] = {}
    for decoder in ("binary", "bp4"):
        rows = [row for row in overall if row["decoder"] == decoder]
        best = max(row["macro_deterministic_top1_rate"] for row in rows)
        winners[decoder] = [row for row in rows if abs(row["macro_deterministic_top1_rate"] - best) <= 1e-12]
    summary = {"population": population, "overall": overall, "by_code": case_rows, "macro_winners": winners}
    summary_path = output / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    results_path = output / "RESULTS.md"
    results_path.write_text(_render_results(case_rows, overall, population), encoding="utf-8")
    manifest = {
        "schema_version": 1,
        "name": "top1-degeneracy-support-recovery",
        "population": population,
        "cases": cases,
        "target": "first-ranked qubit belongs to full stabilizer support (selected half union complement)",
        "tie_policy": {
            "deterministic": "descending directed score, smallest qubit index first",
            "fractional": "support members in maximum-score tie / maximum-score tie size",
            "any": "at least one maximum-score tie member is in support",
            "all": "every maximum-score tie member is in support",
            "absolute_tolerance": 1e-12,
        },
        "decoder": {
            "names": ["binary", "bp4"],
            "error_rate": 0.05,
            "iterations": 20,
            "clip": 50.0,
            "schedule": "parallel",
            "early_stopping": False,
            "bp4_scalar": "CSS sector LLR",
        },
        "metric_families": {
            "marginal": {"windows": list(WINDOWS), "low_is_support": sorted(LOW_MARGINAL_SCORES)},
            "literature": {"directions": LITERATURE_SCORE_DIRECTIONS},
        },
        "artifacts": {},
        "provenance": environment_provenance(),
    }
    manifest_path = output / "manifest.json"
    artifact_paths = [by_code_path, overall_path, summary_path, results_path]
    manifest["artifacts"] = {
        path.name: {"sha256": _sha256(path), "bytes": path.stat().st_size} for path in artifact_paths
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    complete_path = output / "_COMPLETE.json"
    all_paths = [*artifact_paths, manifest_path]
    complete_path.write_text(
        json.dumps(
            {"artifacts": {path.name: {"sha256": _sha256(path), "bytes": path.stat().st_size} for path in all_paths}},
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    return summary


def refresh_derived_artifacts(output: Path) -> dict[str, Any]:
    """Regenerate summaries from completed per-code aggregates without replay."""
    by_code_path = output / "top1_by_code.csv"
    manifest_path = output / "manifest.json"
    with by_code_path.open("r", newline="", encoding="utf-8") as handle:
        case_rows: list[dict[str, Any]] = []
        for raw in csv.DictReader(handle):
            row: dict[str, Any] = dict(raw)
            for name in ("n", "instances", "deterministic_hits"):
                row[name] = int(row[name])
            for name in (
                "deterministic_top1_rate",
                "fractional_tie_top1_rate",
                "any_tied_top1_rate",
                "all_tied_top1_rate",
                "tie_incidence",
                "mean_tied_first_size",
                "chance_top1_rate",
                "deterministic_uplift_over_chance",
                "normalized_deterministic_gain",
            ):
                row[name] = float(row[name])
            case_rows.append(row)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    population = manifest["population"]
    overall = _aggregate_overall(case_rows)
    overall_path = output / "top1_overall.csv"
    _write_csv(overall_path, overall)
    winners: dict[str, Any] = {}
    for decoder in ("binary", "bp4"):
        rows = [row for row in overall if row["decoder"] == decoder]
        best = max(row["macro_deterministic_top1_rate"] for row in rows)
        winners[decoder] = [row for row in rows if abs(row["macro_deterministic_top1_rate"] - best) <= 1e-12]
    summary = {"population": population, "overall": overall, "by_code": case_rows, "macro_winners": winners}
    summary_path = output / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    results_path = output / "RESULTS.md"
    results_path.write_text(_render_results(case_rows, overall, population), encoding="utf-8")
    artifact_paths = [by_code_path, overall_path, summary_path, results_path]
    manifest["artifacts"] = {
        path.name: {"sha256": _sha256(path), "bytes": path.stat().st_size} for path in artifact_paths
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    complete_path = output / "_COMPLETE.json"
    all_paths = [*artifact_paths, manifest_path]
    complete_path.write_text(
        json.dumps(
            {"artifacts": {path.name: {"sha256": _sha256(path), "bytes": path.stat().st_size} for path in all_paths}},
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "results" / "top1_support")
    parser.add_argument("--batch-size", type=int, default=64)
    parser.add_argument("--limit-cases", type=int, help="development-only prefix of code/sector cases")
    parser.add_argument("--summarize-only", action="store_true", help="refresh reports from top1_by_code.csv")
    arguments = parser.parse_args()
    result = (
        refresh_derived_artifacts(arguments.output)
        if arguments.summarize_only
        else run(arguments.output, batch_size=arguments.batch_size, limit_cases=arguments.limit_cases)
    )
    print(json.dumps(result["population"], indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
