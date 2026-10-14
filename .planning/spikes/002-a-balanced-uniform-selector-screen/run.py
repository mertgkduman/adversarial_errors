#!/usr/bin/env python3
"""Balanced low-weight beam-selector comparison for alternative-leader codes."""

from __future__ import annotations

import csv
import gzip
import hashlib
import html
import itertools
import json
import time
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Iterable

import numpy as np

from adversarial_errors.algebra import binary_syndrome
from adversarial_errors.beam import BeamSearchConfig, run_prepared_binary_beam_search_many
from adversarial_errors.codes import (
    bb_code,
    color_code,
    four_dimensional_toric_code,
    generalized_bicycle_code,
    lp_tanner_code,
)
from adversarial_errors.diagnostics import LITERATURE_SCORE_DIRECTIONS
from adversarial_errors.graph import prepare_binary_graph
from scripts.run_general_beam_performance import _logical_success


HERE = Path(__file__).resolve().parent
PAPER = "signed_llr_accumulation"
SELECTORS = tuple(LITERATURE_SCORE_DIRECTIONS)
SEED = 20261014
SPECS = (
    ("bb-108", lambda: bb_code(108), range(3, 8), 24),
    ("color-triangular-d3", lambda: color_code(3), range(1, 3), None),
    ("coprime-bb-126", lambda: generalized_bicycle_code("coprime-bb-126"), range(3, 8), 24),
    ("gb-254", lambda: generalized_bicycle_code("gb-254"), range(4, 11), 20),
    ("lp-tanner-1054", lp_tanner_code, range(4, 15), 12),
    ("t1-126", lambda: generalized_bicycle_code("t1"), range(3, 9), 24),
    ("toric-4d-l2", lambda: four_dimensional_toric_code(2), range(2, 6), 32),
)


def seed_for(code_id: str, weight: int) -> int:
    digest = hashlib.sha256(f"{SEED}:{code_id}:{weight}".encode()).digest()
    return int.from_bytes(digest[:8], "little")


def supports(n: int, weight: int, count: int | None, code_id: str) -> Iterable[tuple[int, ...]]:
    total = int(np.math.comb(n, weight)) if hasattr(np, "math") else None
    if count is None:
        yield from itertools.combinations(range(n), weight)
        return
    rng = np.random.default_rng(seed_for(code_id, weight))
    seen: set[tuple[int, ...]] = set()
    while len(seen) < count:
        support = tuple(sorted(int(value) for value in rng.choice(n, weight, replace=False)))
        if support not in seen:
            seen.add(support)
            yield support


def log(events: list[dict], category: str, detail: str, **metadata: Any) -> None:
    events.append({"timestamp": datetime.now(UTC).isoformat(), "category": category, "detail": detail, **metadata})


def summarize(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_error: dict[tuple[str, int, int], dict[str, dict[str, Any]]] = defaultdict(dict)
    for row in rows:
        by_error[(row["code_id"], row["weight"], row["sample_index"])][row["policy"]] = row
    groups: dict[tuple[str, int, str], list[tuple[dict[str, Any], dict[str, Any]]]] = defaultdict(list)
    for (code_id, weight, _), policies in by_error.items():
        paper = policies[PAPER]
        for policy, row in policies.items():
            groups[(code_id, weight, policy)].append((paper, row))
    output = []
    for (code_id, weight, policy), pairs in sorted(groups.items()):
        rescues = sum((not paper["logical_success"]) and row["logical_success"] for paper, row in pairs)
        regressions = sum(paper["logical_success"] and (not row["logical_success"]) for paper, row in pairs)
        output.append(
            {
                "code_id": code_id,
                "weight": weight,
                "policy": policy,
                "errors": len(pairs),
                "logical_failures": sum(not row["logical_success"] for _, row in pairs),
                "syndrome_failures": sum(not row["syndrome_success"] for _, row in pairs),
                "active_searches": sum(row["branches_evaluated"] > 0 for _, row in pairs),
                "path_differences": sum(row["terminal_fixed"] != paper["terminal_fixed"] for paper, row in pairs),
                "branch_count_differences": sum(row["branches_evaluated"] != paper["branches_evaluated"] for paper, row in pairs),
                "rescues_vs_paper": rescues,
                "regressions_vs_paper": regressions,
                "net_rescues_vs_paper": rescues - regressions,
                "mean_branches": float(np.mean([row["branches_evaluated"] for _, row in pairs])),
            }
        )
    return output


def render_html(summary: list[dict[str, Any]]) -> str:
    body = []
    for row in summary:
        body.append(
            "<tr>" + "".join(
                f"<td>{html.escape(str(row[field]))}</td>"
                for field in (
                    "code_id", "weight", "policy", "errors", "logical_failures", "active_searches",
                    "path_differences", "rescues_vs_paper", "regressions_vs_paper", "net_rescues_vs_paper", "mean_branches",
                )
            ) + "</tr>"
        )
    data = html.escape(json.dumps(summary, separators=(",", ":")))
    return f"""<!doctype html><html><head><meta charset='utf-8'><title>Low-weight selector screen</title><style>
body{{font:14px system-ui;margin:28px;background:#101214;color:#eef2f4}}table{{border-collapse:collapse;width:100%}}th,td{{padding:8px;border-bottom:1px solid #30363b;text-align:left}}th{{position:sticky;top:0;background:#171a1d}}input{{padding:9px;width:360px;background:#171a1d;color:white;border:1px solid #46515a;border-radius:8px}}</style></head><body>
<h1>Balanced low-weight beam-selector screen</h1><p>Challenge-set evidence; rows are balanced by physical weight and are not IID logical-error-rate estimates.</p><input id='q' placeholder='Filter code, weight, policy'><table id='t'><thead><tr><th>Code</th><th>Weight</th><th>Policy</th><th>Errors</th><th>Logical failures</th><th>Active</th><th>Path Δ</th><th>Rescues</th><th>Regressions</th><th>Net</th><th>Mean branches</th></tr></thead><tbody>{''.join(body)}</tbody></table>
<script>const rows=JSON.parse('{data}');q.oninput=e=>{{const x=e.target.value.toLowerCase();[...document.querySelectorAll('#t tbody tr')].forEach((tr,i)=>tr.hidden=!JSON.stringify(rows[i]).toLowerCase().includes(x));}};</script></body></html>"""


def main() -> None:
    started = time.perf_counter()
    events: list[dict] = []
    rows: list[dict[str, Any]] = []
    config = BeamSearchConfig.paper_beam8(0.05)
    for code_id, factory, weight_range, count in SPECS:
        code = factory()
        graph = prepare_binary_graph(code.hz)
        log(events, "code_start", "Started code", code=code_id, n=code.n, weights=list(weight_range))
        sample_index = 0
        code_started = time.perf_counter()
        for weight in weight_range:
            for support in supports(code.n, weight, count, code_id):
                error = np.zeros(code.n, dtype=np.uint8)
                error[list(support)] = 1
                syndrome = binary_syndrome(code.hz, error)
                _, results, timings = run_prepared_binary_beam_search_many(
                    graph, syndrome, selectors=SELECTORS, config=config
                )
                for policy, result in results.items():
                    rows.append(
                        {
                            "code_id": code_id,
                            "n": code.n,
                            "k": code.k,
                            "weight": weight,
                            "sample_index": sample_index,
                            "support": json.dumps(support, separators=(",", ":")),
                            "syndrome_weight": int(syndrome.sum()),
                            "policy": policy,
                            "logical_success": _logical_success(code, error, result.correction),
                            "syndrome_success": result.syndrome_success,
                            "rounds_completed": result.rounds_completed,
                            "branches_evaluated": result.branches_evaluated,
                            "selected_event_count": result.selected_event_count,
                            "terminal_fixed": json.dumps(result.terminal_fixed, separators=(",", ":")),
                            "correction_weight": None if result.correction is None else int(result.correction.sum()),
                            "runtime_seconds": timings[policy],
                        }
                    )
                sample_index += 1
        log(events, "code_complete", "Completed code", code=code_id, errors=sample_index, elapsed_seconds=time.perf_counter() - code_started)
        print(f"{code_id}: {sample_index} paired errors complete", flush=True)

    summary = summarize(rows)
    with gzip.open(HERE / "runs.csv.gz", "wt", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)
    with (HERE / "summary.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(summary[0]))
        writer.writeheader(); writer.writerows(summary)
    manifest = {
        "codes": len(SPECS), "selectors": list(SELECTORS), "paired_errors": len(rows) // len(SELECTORS),
        "run_rows": len(rows), "beam": {"initial_iterations": 30, "iterations_per_round": 20, "beam_width": 8, "max_rounds": 10, "path_pruning": PAPER},
        "sampling": "balanced uniform supports by weight; exhaustive only for color d=3",
        "elapsed_seconds": time.perf_counter() - started,
    }
    log(events, "complete", "Completed low-weight screen", **manifest)
    (HERE / "summary.json").write_text(json.dumps({"manifest": manifest, "rows": summary}, indent=2) + "\n")
    (HERE / "events.json").write_text(json.dumps(events, indent=2) + "\n")
    (HERE / "index.html").write_text(render_html(summary))
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
