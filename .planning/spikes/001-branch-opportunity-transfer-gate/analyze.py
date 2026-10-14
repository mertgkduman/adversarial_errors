#!/usr/bin/env python3
"""Build a code-level diagnostic-to-beam transfer opportunity gate."""

from __future__ import annotations

import csv
import gzip
import html
import json
import time
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
SPIKE = Path(__file__).resolve().parent
RUNS = ROOT / "results/general_beam_performance_suppression/general_runs.csv.gz"
DIAGNOSTICS = ROOT / "results/literature_diagnostics"
EXTENDED_DIAGNOSTICS = ROOT / "results/literature_code_diagnostics"
PAPER = "signed_llr_accumulation"


def event(events: list[dict], category: str, detail: str, **metadata) -> None:
    events.append(
        {
            "timestamp": datetime.now(UTC).isoformat(),
            "category": category,
            "detail": detail,
            **metadata,
        }
    )


def diagnostic_record(code_id: str, leader: str) -> tuple[float | None, float | None, float | None, float | None]:
    path = DIAGNOSTICS / code_id / "summary.json"
    if not path.exists():
        path = EXTENDED_DIAGNOSTICS / code_id / "summary.json"
    if not path.exists():
        return None, None, None, None
    summaries = json.loads(path.read_text())["metric_summaries"]
    leader_row = summaries.get(f"binary/{leader}")
    paper_row = summaries.get(f"binary/{PAPER}")
    if leader_row is None or paper_row is None:
        return None, None, None, None
    return (
        leader_row["mean_directed_auroc"],
        paper_row["mean_directed_auroc"],
        leader_row["strict_recovery_rate"],
        paper_row["strict_recovery_rate"],
    )


def classify(row: dict) -> tuple[str, str]:
    if row["paperActiveTrials"] == 0 and row["leaderActiveTrials"] == 0:
        return "root-limited", "Neither selector is invoked on the archived IID population."
    if row["leaderPolicy"] == PAPER:
        return "paper-is-leader", "The diagnostic leader is already the paper selector."
    if row["netLeaderRescues"] > 0:
        return "observed-positive-transfer", "The diagnostic leader has positive paired net rescues."
    if row["netLeaderRescues"] < 0:
        return "observed-negative-transfer", "The diagnostic leader has negative paired net rescues."
    if row["branchCountDifferences"] or row["correctionWeightDifferences"]:
        return "latent-path-sensitive", "Operational paths differ, but logical outcomes tie."
    return "no-observed-transfer", "Search activates, but no retained operational or logical difference is observed."


def render_html(rows: list[dict], summary: dict) -> str:
    body = []
    for row in rows:
        body.append(
            "<tr>"
            f"<td>{html.escape(row['codeId'])}</td>"
            f"<td>{html.escape(row['leaderPolicy'])}</td>"
            f"<td>{row['diagnosticAurocGap'] if row['diagnosticAurocGap'] is not None else '—'}</td>"
            f"<td>{row['diagnosticStrictRecoveryGap'] if row['diagnosticStrictRecoveryGap'] is not None else '—'}</td>"
            f"<td>{row['pairedTrials']:,}</td><td>{row['paperActiveTrials']:,}</td><td>{row['leaderActiveTrials']:,}</td>"
            f"<td>{row['branchCountDifferences']:,}</td><td>{row['correctionWeightDifferences']:,}</td>"
            f"<td>{row['leaderRescues']}/{row['leaderRegressions']}</td>"
            f"<td><span class='pill {html.escape(row['gate'])}'>{html.escape(row['gate'])}</span><br><small>{html.escape(row['rationale'])}</small></td>"
            "</tr>"
        )
    data = html.escape(json.dumps(rows, separators=(",", ":")))
    return f"""<!doctype html><html><head><meta charset='utf-8'><title>Branch-opportunity transfer gate</title>
<style>body{{font:15px system-ui;margin:32px;background:#101214;color:#eef2f4}}h1{{max-width:950px}}.kpis{{display:flex;gap:16px;flex-wrap:wrap}}.kpi{{padding:16px 20px;border:1px solid #384047;border-radius:12px}}table{{border-collapse:collapse;width:100%;margin-top:24px}}th,td{{padding:10px;border-bottom:1px solid #30363b;text-align:left;vertical-align:top}}th{{position:sticky;top:0;background:#171a1d}}small{{color:#aeb8bf}}.pill{{display:inline-block;padding:3px 7px;border-radius:999px;background:#283039}}.observed-positive-transfer{{background:#174b3a}}.observed-negative-transfer{{background:#5a2d32}}.latent-path-sensitive{{background:#3e3b1d}}input{{background:#171a1d;color:white;border:1px solid #46515a;border-radius:8px;padding:9px;width:320px}}</style></head>
<body><h1>Diagnostic → beam branch-opportunity transfer gate</h1><p>Evidence gate from the complete suppression-regime archive. Terminal branch paths were not retained; branch-count and correction-weight differences are labeled proxies.</p>
<div class='kpis'><div class='kpi'><b>{summary['codes']}</b><br>codes</div><div class='kpi'><b>{summary['positiveTransferCodes']}</b><br>positive transfer</div><div class='kpi'><b>{summary['negativeTransferCodes']}</b><br>negative transfer</div><div class='kpi'><b>{summary['rootLimitedCodes']}</b><br>root-limited</div></div>
<p><input id='q' placeholder='Filter code, leader, or gate'></p><table id='t'><thead><tr><th>Code</th><th>Diagnostic leader</th><th>AUROC gap</th><th>Strict gap</th><th>Pairs</th><th>Paper active</th><th>Leader active</th><th>Branch Δ</th><th>Correction-weight Δ</th><th>Rescue/regress</th><th>Gate</th></tr></thead><tbody>{''.join(body)}</tbody></table>
<script>const rows=JSON.parse('{data}');document.getElementById('q').oninput=e=>{{const q=e.target.value.toLowerCase();[...document.querySelectorAll('#t tbody tr')].forEach((tr,i)=>tr.hidden=!JSON.stringify(rows[i]).toLowerCase().includes(q));}};</script></body></html>"""


def main() -> None:
    started = time.perf_counter()
    events: list[dict] = []
    event(events, "input", "Opened complete suppression-regime run archive", path=str(RUNS))
    aggregates = defaultdict(
        lambda: {
            "leader": None,
            "n": None,
            "k": None,
            "pairedTrials": 0,
            "paperActiveTrials": 0,
            "leaderActiveTrials": 0,
            "branchCountDifferences": 0,
            "correctionWeightDifferences": 0,
            "leaderRescues": 0,
            "leaderRegressions": 0,
        }
    )

    def consume(rows: dict[str, dict[str, str]]) -> None:
        if not rows:
            return
        sample = next(iter(rows.values()))
        code_id = sample["code_id"]
        leader = sample["trained_leader"]
        if PAPER not in rows or leader not in rows:
            return
        paper, lead = rows[PAPER], rows[leader]
        agg = aggregates[code_id]
        agg["leader"] = leader
        agg["n"], agg["k"] = int(sample["n"]), int(sample["k"])
        agg["pairedTrials"] += 1
        p_success = paper["logical_success"] == "True"
        l_success = lead["logical_success"] == "True"
        agg["leaderRescues"] += int(not p_success and l_success)
        agg["leaderRegressions"] += int(p_success and not l_success)
        agg["paperActiveTrials"] += int(int(paper["branches_evaluated"]) > 0)
        agg["leaderActiveTrials"] += int(int(lead["branches_evaluated"]) > 0)
        agg["branchCountDifferences"] += int(
            paper["branches_evaluated"] != lead["branches_evaluated"]
        )
        agg["correctionWeightDifferences"] += int(
            paper["correction_weight"] != lead["correction_weight"]
        )

    row_count = 0
    current_key = None
    current_rows: dict[str, dict[str, str]] = {}
    with gzip.open(RUNS, "rt", newline="", encoding="utf-8") as handle:
        for raw in csv.DictReader(handle):
            row_count += 1
            key = (raw["code_id"], int(raw["rate_index"]), int(raw["trial"]))
            if current_key is not None and key != current_key:
                consume(current_rows)
                current_rows = {}
            current_key = key
            if raw["policy"] in {PAPER, raw["trained_leader"]}:
                current_rows[raw["policy"]] = raw
    consume(current_rows)
    event(events, "scan", "Completed run archive scan", rows=row_count, codes=len(aggregates))

    output = []
    for code_id, agg in sorted(aggregates.items()):
        leader = agg["leader"]
        leader_auroc, paper_auroc, leader_strict, paper_strict = diagnostic_record(code_id, leader)
        row = {
            "codeId": code_id,
            "n": agg["n"],
            "k": agg["k"],
            "leaderPolicy": leader,
            "leaderDiagnosticAuroc": leader_auroc,
            "paperDiagnosticAuroc": paper_auroc,
            "diagnosticAurocGap": None if leader_auroc is None else round(leader_auroc - paper_auroc, 6),
            "leaderStrictRecovery": leader_strict,
            "paperStrictRecovery": paper_strict,
            "diagnosticStrictRecoveryGap": None if leader_strict is None else round(leader_strict - paper_strict, 6),
            "pairedTrials": agg["pairedTrials"],
            "paperActiveTrials": agg["paperActiveTrials"],
            "leaderActiveTrials": agg["leaderActiveTrials"],
            "branchCountDifferences": agg["branchCountDifferences"],
            "correctionWeightDifferences": agg["correctionWeightDifferences"],
            "leaderRescues": agg["leaderRescues"],
            "leaderRegressions": agg["leaderRegressions"],
            "netLeaderRescues": agg["leaderRescues"] - agg["leaderRegressions"],
        }
        row["gate"], row["rationale"] = classify(row)
        output.append(row)
        event(events, "classification", "Classified code", code=code_id, gate=row["gate"])

    counts = defaultdict(int)
    for row in output:
        counts[row["gate"]] += 1
    summary = {
        "codes": len(output),
        "runRows": row_count,
        "positiveTransferCodes": counts["observed-positive-transfer"],
        "negativeTransferCodes": counts["observed-negative-transfer"],
        "rootLimitedCodes": counts["root-limited"],
        "latentPathSensitiveCodes": counts["latent-path-sensitive"],
        "noObservedTransferCodes": counts["no-observed-transfer"],
        "paperLeaderCodes": counts["paper-is-leader"],
        "elapsedSeconds": time.perf_counter() - started,
    }
    event(events, "complete", "Wrote transfer gate", **summary)
    with (SPIKE / "transfer_gate.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(output[0]))
        writer.writeheader()
        writer.writerows(output)
    (SPIKE / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    (SPIKE / "events.json").write_text(json.dumps(events, indent=2) + "\n")
    (SPIKE / "index.html").write_text(render_html(output, summary))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
