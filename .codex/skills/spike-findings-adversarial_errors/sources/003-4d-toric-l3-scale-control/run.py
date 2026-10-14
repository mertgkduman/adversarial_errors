#!/usr/bin/env python3
"""Exhaustive 4D-toric L=3 half-stabilizer beam-selector scale control."""

from __future__ import annotations

import csv
import gzip
import html
import itertools
import json
import time
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Iterator

import numpy as np

from adversarial_errors.algebra import binary_syndrome
from adversarial_errors.beam import BeamSearchConfig, run_prepared_binary_beam_search_many
from adversarial_errors.codes import four_dimensional_toric_code
from adversarial_errors.graph import prepare_binary_graph


HERE = Path(__file__).resolve().parent
PAPER = "signed_llr_accumulation"
SELECTORS = (PAPER, "message_sign_changes", "rewinding_score")


def canonical_halves(support: tuple[int, ...]) -> Iterator[tuple[tuple[int, ...], tuple[int, ...]]]:
    half_weight = len(support) // 2
    full = set(support)
    for chosen in itertools.combinations(support, half_weight):
        complement = tuple(sorted(full.difference(chosen)))
        if chosen < complement:
            yield chosen, complement


def logical_success(error: np.ndarray, correction: np.ndarray | None, logical_dual: np.ndarray) -> bool:
    if correction is None:
        return False
    residual = error ^ np.asarray(correction, dtype=np.uint8)
    return bool(np.all(((logical_dual @ residual) & 1) == 0))


def log(events: list[dict[str, Any]], category: str, detail: str, **metadata: Any) -> None:
    events.append({"timestamp": datetime.now(UTC).isoformat(), "category": category, "detail": detail, **metadata})


def summarize(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    paired: dict[tuple[str, int, int], dict[str, dict[str, Any]]] = defaultdict(dict)
    for row in rows:
        paired[(row["sector"], row["stabilizer_index"], row["half_index"])][row["policy"]] = row
    groups: dict[tuple[str, str], list[tuple[dict[str, Any], dict[str, Any]]]] = defaultdict(list)
    for (sector, _, _), policies in paired.items():
        paper = policies[PAPER]
        for policy, row in policies.items():
            groups[(sector, policy)].append((paper, row))
    output: list[dict[str, Any]] = []
    for (sector, policy), pairs in sorted(groups.items()):
        rescues = sum((not p["logical_success"]) and r["logical_success"] for p, r in pairs)
        regressions = sum(p["logical_success"] and (not r["logical_success"]) for p, r in pairs)
        output.append({
            "sector": sector,
            "policy": policy,
            "pairs": len(pairs),
            "logical_failures": sum(not r["logical_success"] for _, r in pairs),
            "active_searches": sum(r["branches_evaluated"] > 0 for _, r in pairs),
            "path_differences": sum(r["terminal_fixed"] != p["terminal_fixed"] for p, r in pairs),
            "rescues_vs_signed": rescues,
            "regressions_vs_signed": regressions,
            "net_rescues_vs_signed": rescues - regressions,
            "mean_branches": float(np.mean([r["branches_evaluated"] for _, r in pairs])),
        })
    return output


def generator_summary(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    paired: dict[tuple[str, int, int], dict[str, dict[str, Any]]] = defaultdict(dict)
    for row in rows:
        paired[(row["sector"], row["stabilizer_index"], row["half_index"])][row["policy"]] = row
    output = []
    for sector in ("x", "z"):
        for stabilizer_index in range(324):
            cases = [policies for (s, g, _), policies in paired.items() if s == sector and g == stabilizer_index]
            for policy in SELECTORS:
                rescues = sum((not c[PAPER]["logical_success"]) and c[policy]["logical_success"] for c in cases)
                regressions = sum(c[PAPER]["logical_success"] and (not c[policy]["logical_success"]) for c in cases)
                output.append({
                    "sector": sector,
                    "stabilizer_index": stabilizer_index,
                    "policy": policy,
                    "pairs": len(cases),
                    "logical_failures": sum(not c[policy]["logical_success"] for c in cases),
                    "rescues_vs_signed": rescues,
                    "regressions_vs_signed": regressions,
                    "net_rescues_vs_signed": rescues - regressions,
                    "path_differences": sum(c[policy]["terminal_fixed"] != c[PAPER]["terminal_fixed"] for c in cases),
                })
    return output


def render_html(summary: list[dict[str, Any]], generators: list[dict[str, Any]]) -> str:
    def table(rows: list[dict[str, Any]], fields: tuple[str, ...]) -> str:
        head = "".join(f"<th>{html.escape(f.replace('_', ' ').title())}</th>" for f in fields)
        body = "".join("<tr>" + "".join(f"<td>{html.escape(str(row[f]))}</td>" for f in fields) + "</tr>" for row in rows)
        return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"
    aggregate = table(summary, ("sector", "policy", "pairs", "logical_failures", "active_searches", "path_differences", "rescues_vs_signed", "regressions_vs_signed", "net_rescues_vs_signed", "mean_branches"))
    detailed = table(generators, ("sector", "stabilizer_index", "policy", "pairs", "logical_failures", "rescues_vs_signed", "regressions_vs_signed", "net_rescues_vs_signed", "path_differences"))
    return f"""<!doctype html><html><head><meta charset='utf-8'><title>4D toric L=3 scale control</title><style>
body{{font:14px system-ui;margin:28px;background:#101214;color:#eef2f4}}table{{border-collapse:collapse;width:100%;margin:16px 0 32px}}th,td{{padding:8px;border-bottom:1px solid #30363b;text-align:left}}th{{position:sticky;top:0;background:#171a1d}}input{{padding:9px;width:360px;background:#171a1d;color:white;border:1px solid #46515a;border-radius:8px}}.card{{padding:16px;border:1px solid #30363b;border-radius:12px;background:#171a1d}}</style></head><body>
<h1>4D toric L=3 scale control</h1><div class='card'><p>Exhaustive non-complementary halves of every weight-six stabilizer in both CSS sectors. Signed LLR remains the path-pruning score; only branch-variable selection changes.</p>{aggregate}</div><h2>Per-generator detail</h2><input id='q' placeholder='Filter sector, generator, or policy'><div id='detail'>{detailed}</div>
<script>q.oninput=e=>{{const x=e.target.value.toLowerCase();[...document.querySelectorAll('#detail tbody tr')].forEach(tr=>tr.hidden=!tr.innerText.toLowerCase().includes(x));}};</script></body></html>"""


def main() -> None:
    started = time.perf_counter()
    events: list[dict[str, Any]] = []
    rows: list[dict[str, Any]] = []
    code = four_dimensional_toric_code(3)
    config = BeamSearchConfig.paper_beam8(0.05)
    sector_specs = (
        ("x", code.hx, code.hz, code.logical_z),
        ("z", code.hz, code.hx, code.logical_x),
    )
    try:
        for sector, stabilizers, checks, logical_dual in sector_specs:
            graph = prepare_binary_graph(checks)
            log(events, "sector_start", "Started sector", sector=sector, stabilizers=len(stabilizers))
            sector_started = time.perf_counter()
            for stabilizer_index, row in enumerate(stabilizers):
                support = tuple(int(v) for v in np.flatnonzero(row))
                if len(support) != 6:
                    raise AssertionError(f"expected weight-six stabilizer, got {len(support)}")
                for half_index, (half, complement) in enumerate(canonical_halves(support)):
                    error = np.zeros(code.n, dtype=np.uint8); error[list(half)] = 1
                    other = np.zeros(code.n, dtype=np.uint8); other[list(complement)] = 1
                    syndrome = binary_syndrome(checks, error)
                    if not np.array_equal(syndrome, binary_syndrome(checks, other)):
                        raise AssertionError("half/complement syndromes differ")
                    _, results, timings = run_prepared_binary_beam_search_many(graph, syndrome, selectors=SELECTORS, config=config)
                    for policy, result in results.items():
                        rows.append({
                            "code_id": code.name,
                            "n": code.n,
                            "k": code.k,
                            "sector": sector,
                            "stabilizer_index": stabilizer_index,
                            "half_index": half_index,
                            "stabilizer_support": json.dumps(support, separators=(",", ":")),
                            "half_support": json.dumps(half, separators=(",", ":")),
                            "complement_support": json.dumps(complement, separators=(",", ":")),
                            "syndrome_weight": int(syndrome.sum()),
                            "policy": policy,
                            "logical_success": logical_success(error, result.correction, logical_dual),
                            "syndrome_success": result.syndrome_success,
                            "rounds_completed": result.rounds_completed,
                            "branches_evaluated": result.branches_evaluated,
                            "selected_event_count": result.selected_event_count,
                            "terminal_fixed": json.dumps(result.terminal_fixed, separators=(",", ":")),
                            "correction_weight": None if result.correction is None else int(result.correction.sum()),
                            "runtime_seconds": timings[policy],
                        })
                if (stabilizer_index + 1) % 25 == 0:
                    log(events, "progress", "Completed generator block", sector=sector, stabilizers_completed=stabilizer_index + 1, rows=len(rows))
                    print(f"{sector}: {stabilizer_index + 1}/324 generators", flush=True)
            log(events, "sector_complete", "Completed sector", sector=sector, elapsed_seconds=time.perf_counter() - sector_started)
    except Exception as exc:
        log(events, "error", "Scale-control run failed", error=repr(exc), rows=len(rows))
        (HERE / "events.json").write_text(json.dumps(events, indent=2) + "\n")
        raise

    summary = summarize(rows)
    generators = generator_summary(rows)
    with gzip.open(HERE / "runs.csv.gz", "wt", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    with (HERE / "summary.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(summary[0])); writer.writeheader(); writer.writerows(summary)
    with (HERE / "generator_summary.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(generators[0])); writer.writeheader(); writer.writerows(generators)
    manifest = {
        "code": code.validation_record(),
        "selectors": list(SELECTORS),
        "sectors": 2,
        "stabilizers_per_sector": 324,
        "canonical_halves_per_stabilizer": 10,
        "paired_errors": len(rows) // len(SELECTORS),
        "run_rows": len(rows),
        "beam": {"initial_iterations": 30, "iterations_per_round": 20, "beam_width": 8, "max_rounds": 10, "path_pruning": PAPER, "error_rate": 0.05},
        "elapsed_seconds": time.perf_counter() - started,
    }
    log(events, "complete", "Completed L=3 scale control", paired_errors=manifest["paired_errors"], run_rows=len(rows), elapsed_seconds=manifest["elapsed_seconds"])
    (HERE / "summary.json").write_text(json.dumps({"manifest": manifest, "rows": summary}, indent=2) + "\n")
    (HERE / "events.json").write_text(json.dumps(events, indent=2) + "\n")
    (HERE / "index.html").write_text(render_html(summary, generators))
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
