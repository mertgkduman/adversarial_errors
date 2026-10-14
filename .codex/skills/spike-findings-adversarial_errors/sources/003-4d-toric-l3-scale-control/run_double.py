#!/usr/bin/env python3
"""Paired two-stabilizer challenge extension for the L=3 scale control."""

from __future__ import annotations

import csv
import gzip
import hashlib
import html
import itertools
import json
import math
import time
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np

from adversarial_errors.algebra import binary_syndrome
from adversarial_errors.beam import BeamSearchConfig, run_prepared_binary_beam_search_many
from adversarial_errors.codes import four_dimensional_toric_code
from adversarial_errors.graph import prepare_binary_graph


HERE = Path(__file__).resolve().parent
PAPER = "signed_llr_accumulation"
SELECTORS = (PAPER, "message_sign_changes", "rewinding_score")
SEED = 2026101403
CASES_PER_SECTOR = 1024


def halves(support: tuple[int, ...]) -> list[tuple[int, ...]]:
    full = set(support)
    return [chosen for chosen in itertools.combinations(support, 3) if chosen < tuple(sorted(full.difference(chosen)))]


def seed_for(sector: str) -> int:
    return int.from_bytes(hashlib.sha256(f"{SEED}:{sector}".encode()).digest()[:8], "little")


def sample_cases(stabilizers: np.ndarray, sector: str) -> list[tuple[int, int, int, int]]:
    supports = [tuple(int(v) for v in np.flatnonzero(row)) for row in stabilizers]
    rng = np.random.default_rng(seed_for(sector))
    output: set[tuple[int, int, int, int]] = set()
    while len(output) < CASES_PER_SECTOR:
        left, right = sorted(int(v) for v in rng.choice(len(supports), 2, replace=False))
        if set(supports[left]).intersection(supports[right]):
            continue
        output.add((left, int(rng.integers(10)), right, int(rng.integers(10))))
    return sorted(output)


def logical_success(error: np.ndarray, correction: np.ndarray | None, logical_dual: np.ndarray) -> bool:
    if correction is None:
        return False
    return bool(np.all(((logical_dual @ (error ^ np.asarray(correction, dtype=np.uint8))) & 1) == 0))


def summarize(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    paired: dict[tuple[str, int], dict[str, dict[str, Any]]] = defaultdict(dict)
    for row in rows:
        paired[(row["sector"], row["case_index"])][row["policy"]] = row
    output = []
    for sector in ("x", "z"):
        cases = [p for (s, _), p in paired.items() if s == sector]
        for policy in SELECTORS:
            rescues = sum((not p[PAPER]["logical_success"]) and p[policy]["logical_success"] for p in cases)
            regressions = sum(p[PAPER]["logical_success"] and (not p[policy]["logical_success"]) for p in cases)
            discordant = rescues + regressions
            # Exact two-sided sign-test p-value under equal rescue/regression probability.
            if discordant:
                tail = sum(math.comb(discordant, k) for k in range(min(rescues, regressions) + 1)) / 2**discordant
                p_value = min(1.0, 2.0 * tail)
            else:
                p_value = 1.0
            output.append({
                "sector": sector,
                "policy": policy,
                "cases": len(cases),
                "logical_failures": sum(not p[policy]["logical_success"] for p in cases),
                "active_searches": sum(p[policy]["branches_evaluated"] > 0 for p in cases),
                "path_differences": sum(p[policy]["terminal_fixed"] != p[PAPER]["terminal_fixed"] for p in cases),
                "rescues_vs_signed": rescues,
                "regressions_vs_signed": regressions,
                "net_rescues_vs_signed": rescues - regressions,
                "discordant_outcomes": discordant,
                "exact_p_value": p_value,
                "mean_branches": float(np.mean([p[policy]["branches_evaluated"] for p in cases])),
            })
    return output


def render_html(summary: list[dict[str, Any]]) -> str:
    fields = ("sector", "policy", "cases", "logical_failures", "active_searches", "path_differences", "rescues_vs_signed", "regressions_vs_signed", "net_rescues_vs_signed", "discordant_outcomes", "exact_p_value", "mean_branches")
    head = "".join(f"<th>{html.escape(f.replace('_', ' ').title())}</th>" for f in fields)
    body = "".join("<tr>" + "".join(f"<td>{html.escape(str(row[f]))}</td>" for f in fields) + "</tr>" for row in summary)
    return f"""<!doctype html><html><head><meta charset='utf-8'><title>4D toric L=3 double-half challenge</title><style>body{{font:14px system-ui;margin:28px;background:#101214;color:#eef2f4}}table{{border-collapse:collapse;width:100%}}th,td{{padding:9px;border-bottom:1px solid #30363b;text-align:left}}th{{background:#171a1d}}.note{{padding:16px;border:1px solid #30363b;border-radius:12px;background:#171a1d}}</style></head><body><h1>4D toric L=3 double-half challenge</h1><div class='note'>Each weight-six error is the union of canonical halves of two disjoint weight-six stabilizers. All four half/complement combinations have equal weight and syndrome. Exact p-values are paired sign tests on rescue/regression counts.</div><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></body></html>"""


def main() -> None:
    started = time.perf_counter()
    code = four_dimensional_toric_code(3)
    events: list[dict[str, Any]] = []
    rows: list[dict[str, Any]] = []
    config = BeamSearchConfig.paper_beam8(0.05)
    specs = (("x", code.hx, code.hz, code.logical_z), ("z", code.hz, code.hx, code.logical_x))
    try:
        for sector, stabilizers, checks, logical_dual in specs:
            graph = prepare_binary_graph(checks)
            supports = [tuple(int(v) for v in np.flatnonzero(row)) for row in stabilizers]
            cases = sample_cases(stabilizers, sector)
            events.append({"timestamp": datetime.now(UTC).isoformat(), "category": "sector_start", "sector": sector, "cases": len(cases)})
            for case_index, (left, left_half_index, right, right_half_index) in enumerate(cases):
                left_halves = halves(supports[left]); right_halves = halves(supports[right])
                left_half = left_halves[left_half_index]; right_half = right_halves[right_half_index]
                left_comp = tuple(sorted(set(supports[left]).difference(left_half)))
                right_comp = tuple(sorted(set(supports[right]).difference(right_half)))
                variants = ((left_half, right_half), (left_comp, right_half), (left_half, right_comp), (left_comp, right_comp))
                syndromes = []
                for a, b in variants:
                    candidate = np.zeros(code.n, dtype=np.uint8); candidate[list(a) + list(b)] = 1
                    syndromes.append(binary_syndrome(checks, candidate))
                if any(not np.array_equal(syndromes[0], syndrome) for syndrome in syndromes[1:]):
                    raise AssertionError("four-fold degeneracy syndrome check failed")
                error = np.zeros(code.n, dtype=np.uint8); error[list(left_half) + list(right_half)] = 1
                _, results, timings = run_prepared_binary_beam_search_many(graph, syndromes[0], selectors=SELECTORS, config=config)
                for policy, result in results.items():
                    rows.append({
                        "code_id": code.name, "n": code.n, "k": code.k, "sector": sector, "case_index": case_index,
                        "left_stabilizer": left, "left_half_index": left_half_index, "right_stabilizer": right, "right_half_index": right_half_index,
                        "support": json.dumps(tuple(int(v) for v in np.flatnonzero(error)), separators=(",", ":")),
                        "syndrome_weight": int(syndromes[0].sum()), "policy": policy,
                        "logical_success": logical_success(error, result.correction, logical_dual), "syndrome_success": result.syndrome_success,
                        "rounds_completed": result.rounds_completed, "branches_evaluated": result.branches_evaluated,
                        "selected_event_count": result.selected_event_count, "terminal_fixed": json.dumps(result.terminal_fixed, separators=(",", ":")),
                        "correction_weight": None if result.correction is None else int(result.correction.sum()), "runtime_seconds": timings[policy],
                    })
                if (case_index + 1) % 128 == 0:
                    events.append({"timestamp": datetime.now(UTC).isoformat(), "category": "progress", "sector": sector, "cases_completed": case_index + 1})
                    print(f"{sector}: {case_index + 1}/{CASES_PER_SECTOR} double halves", flush=True)
            events.append({"timestamp": datetime.now(UTC).isoformat(), "category": "sector_complete", "sector": sector})
    except Exception as exc:
        events.append({"timestamp": datetime.now(UTC).isoformat(), "category": "error", "error": repr(exc), "rows": len(rows)})
        (HERE / "double_events.json").write_text(json.dumps(events, indent=2) + "\n")
        raise
    summary = summarize(rows)
    with gzip.open(HERE / "double_runs.csv.gz", "wt", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    with (HERE / "double_summary.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(summary[0])); writer.writeheader(); writer.writerows(summary)
    manifest = {"seed": SEED, "cases_per_sector": CASES_PER_SECTOR, "paired_errors": len(rows) // len(SELECTORS), "run_rows": len(rows), "selectors": list(SELECTORS), "error_weight": 6, "sampling": "uniform deterministic pairs of disjoint stabilizers and canonical halves", "elapsed_seconds": time.perf_counter() - started}
    events.append({"timestamp": datetime.now(UTC).isoformat(), "category": "complete", **manifest})
    (HERE / "double_summary.json").write_text(json.dumps({"manifest": manifest, "rows": summary}, indent=2) + "\n")
    (HERE / "double_events.json").write_text(json.dumps(events, indent=2) + "\n")
    (HERE / "double.html").write_text(render_html(summary))
    print(json.dumps({"manifest": manifest, "rows": summary}, indent=2))


if __name__ == "__main__":
    main()
