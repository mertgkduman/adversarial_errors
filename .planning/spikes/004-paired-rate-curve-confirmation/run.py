#!/usr/bin/env python3
"""Paired IID confirmation curves for challenge-screen beam selectors."""

from __future__ import annotations

import csv
import gzip
import hashlib
import html
import json
import math
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np

from adversarial_errors.algebra import binary_syndrome
from adversarial_errors.beam import BeamSearchConfig, run_prepared_binary_beam_search_many
from adversarial_errors.codes import four_dimensional_toric_code
from adversarial_errors.graph import prepare_binary_graph


ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
PAPER = "signed_llr_accumulation"
L3_LEADER = "rewinding_score"
L3_SELECTORS = (PAPER, L3_LEADER)
L3_RATES = (0.03, 0.028, 0.026)
FAILURE_TARGET = 50
MAX_TRIALS = 500_000
SEED = 202610140404


def truth(value: Any) -> bool:
    return str(value).lower() in {"true", "1"}


def exact_two_sided(rescues: int, regressions: int) -> float:
    n = rescues + regressions
    if n == 0:
        return 1.0
    m = min(rescues, regressions)
    return min(1.0, 2.0 * sum(math.comb(n, k) for k in range(m + 1)) / 2**n)


def wilson(failures: int, trials: int) -> tuple[float, float]:
    z = 1.959963984540054
    p = failures / trials
    denom = 1 + z * z / trials
    center = (p + z * z / (2 * trials)) / denom
    radius = z * math.sqrt(p * (1 - p) / trials + z * z / (4 * trials * trials)) / denom
    return max(0.0, center - radius), min(1.0, center + radius)


def trial_seed(rate_index: int, trial: int) -> int:
    payload = f"{SEED}:toric-4d-l3:{rate_index}:{trial}".encode()
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], "little")


def logical_success(code: Any, error: np.ndarray, correction: np.ndarray | None) -> bool:
    if correction is None:
        return False
    return bool(np.all(((code.logical_z @ (error ^ np.asarray(correction, dtype=np.uint8))) & 1) == 0))


def archive_bb108() -> dict[str, Any]:
    path = ROOT / "results/general_beam_performance_suppression/shards/bb-108.csv.gz"
    with gzip.open(path, "rt", newline="", encoding="utf-8") as handle:
        source = [row for row in csv.DictReader(handle) if row["policy"] in {PAPER, "message_sign_changes"}]
    rates = []
    for rate in sorted({float(row["error_rate"]) for row in source}, reverse=True):
        rows = [row for row in source if float(row["error_rate"]) == rate]
        by_trial: dict[int, dict[str, dict[str, Any]]] = {}
        for row in rows:
            by_trial.setdefault(int(row["trial"]), {})[row["policy"]] = row
        rescues = regressions = 0
        failures = {PAPER: 0, "message_sign_changes": 0}
        for pair in by_trial.values():
            pf = truth(pair[PAPER]["logical_failure"]); lf = truth(pair["message_sign_changes"]["logical_failure"])
            failures[PAPER] += pf; failures["message_sign_changes"] += lf
            rescues += pf and not lf; regressions += (not pf) and lf
        trials = len(by_trial)
        rates.append({
            "error_rate": rate, "trials": trials, "paper_failures": failures[PAPER], "leader_failures": failures["message_sign_changes"],
            "paper_ler": failures[PAPER] / trials, "leader_ler": failures["message_sign_changes"] / trials,
            "paper_l_over_p": failures[PAPER] / trials / rate, "leader_l_over_p": failures["message_sign_changes"] / trials / rate,
            "leader_rescues": rescues, "leader_regressions": regressions, "net_leader_rescues": rescues - regressions,
            "discordant": rescues + regressions, "paired_exact_p": exact_two_sided(rescues, regressions),
        })
    rescues = sum(row["leader_rescues"] for row in rates); regressions = sum(row["leader_regressions"] for row in rates)
    return {"code": "bb-108", "leader": "message_sign_changes", "source": str(path.relative_to(ROOT)), "rates": rates,
            "pooled": {"rescues": rescues, "regressions": regressions, "net": rescues - regressions, "discordant": rescues + regressions, "paired_exact_p": exact_two_sided(rescues, regressions)}}


def l2_control() -> dict[str, Any]:
    path = ROOT / "results/toric4d_policy_consistency/manifest.json"
    source = json.loads(path.read_text())
    return {"code": "toric-4d-l2", "leader": "message_sign_changes", "source": str(path.relative_to(ROOT)),
            "rates": source["paired_summaries"], "pooled": source["pooled"]}


def serialize(result: Any, runtime: float) -> dict[str, Any]:
    return {"correction": None if result.correction is None else result.correction.copy(), "syndrome_success": result.syndrome_success,
            "rounds_completed": result.rounds_completed, "branches_evaluated": result.branches_evaluated,
            "selected_event_count": result.selected_event_count, "terminal_fixed": json.dumps(result.terminal_fixed, separators=(",", ":")), "runtime_seconds": runtime}


def summarize_l3_rate(rows: list[dict[str, Any]], rate_index: int, error_rate: float, trials: int, cache_size: int, cache_hits: int) -> dict[str, Any]:
    by_trial: dict[int, dict[str, dict[str, Any]]] = {}
    for row in rows:
        by_trial.setdefault(int(row["trial"]), {})[row["policy"]] = row
    failures = {policy: 0 for policy in L3_SELECTORS}; rescues = regressions = active = path_diff = 0
    for pair in by_trial.values():
        pf = bool(pair[PAPER]["logical_failure"]); lf = bool(pair[L3_LEADER]["logical_failure"])
        failures[PAPER] += pf; failures[L3_LEADER] += lf
        rescues += pf and not lf; regressions += (not pf) and lf
        active += pair[PAPER]["branches_evaluated"] > 0
        path_diff += pair[PAPER]["terminal_fixed"] != pair[L3_LEADER]["terminal_fixed"]
    policy = []
    for name in L3_SELECTORS:
        low, high = wilson(failures[name], trials)
        policy.append({"policy": name, "logical_failures": failures[name], "logical_error_rate": failures[name] / trials,
                       "ci95_low": low, "ci95_high": high, "logical_to_physical_ratio": failures[name] / trials / error_rate})
    return {"rate_index": rate_index, "error_rate": error_rate, "trials": trials, "failure_target": FAILURE_TARGET,
            "policy": policy, "leader_rescues": rescues, "leader_regressions": regressions, "net_leader_rescues": rescues - regressions,
            "discordant": rescues + regressions, "paired_exact_p": exact_two_sided(rescues, regressions), "active_searches": active,
            "terminal_path_differences": path_diff, "unique_syndromes": cache_size, "cache_hits": cache_hits}


def run_l3(events: list[dict[str, Any]]) -> dict[str, Any]:
    code = four_dimensional_toric_code(3); graph = prepare_binary_graph(code.hz)
    summaries = []
    for rate_index, error_rate in enumerate(L3_RATES):
        checkpoint = HERE / f"toric_l3_rate_{rate_index}.json"
        row_path = HERE / f"toric_l3_rate_{rate_index}.csv.gz"
        if checkpoint.exists() and row_path.exists():
            summaries.append(json.loads(checkpoint.read_text()))
            events.append({"timestamp": datetime.now(UTC).isoformat(), "category": "rate_resume", "rate_index": rate_index, "error_rate": error_rate})
            continue
        started = time.perf_counter(); config = BeamSearchConfig.paper_beam8(error_rate)
        rows: list[dict[str, Any]] = []; cache: dict[bytes, dict[str, dict[str, Any]]] = {}; cache_hits = 0
        failures = {policy: 0 for policy in L3_SELECTORS}; trial = 0
        events.append({"timestamp": datetime.now(UTC).isoformat(), "category": "rate_start", "rate_index": rate_index, "error_rate": error_rate})
        try:
            while trial < MAX_TRIALS and min(failures.values()) < FAILURE_TARGET:
                tseed = trial_seed(rate_index, trial); error = (np.random.default_rng(tseed).random(code.n) < error_rate).astype(np.uint8)
                syndrome = binary_syndrome(code.hz, error); key = syndrome.tobytes(); cached = cache.get(key)
                cache_hit = cached is not None
                if cached is None:
                    _, results, timings = run_prepared_binary_beam_search_many(graph, syndrome, selectors=L3_SELECTORS, config=config)
                    cached = {policy: serialize(results[policy], timings[policy]) for policy in L3_SELECTORS}; cache[key] = cached
                else:
                    cache_hits += 1
                for policy in L3_SELECTORS:
                    result = cached[policy]; success = logical_success(code, error, result["correction"]); failures[policy] += not success
                    rows.append({"rate_index": rate_index, "error_rate": error_rate, "trial": trial, "trial_seed": tseed,
                                 "error_weight": int(error.sum()), "syndrome_weight": int(syndrome.sum()), "policy": policy,
                                 "logical_success": success, "logical_failure": not success, "syndrome_success": result["syndrome_success"],
                                 "rounds_completed": result["rounds_completed"], "branches_evaluated": result["branches_evaluated"],
                                 "selected_event_count": result["selected_event_count"], "terminal_fixed": result["terminal_fixed"],
                                 "runtime_seconds": result["runtime_seconds"], "syndrome_cache_hit": cache_hit})
                trial += 1
                if trial % 10_000 == 0:
                    events.append({"timestamp": datetime.now(UTC).isoformat(), "category": "progress", "rate_index": rate_index, "error_rate": error_rate, "trials": trial, "failures": dict(failures)})
                    (HERE / "events.json").write_text(json.dumps(events, indent=2) + "\n")
                    print(f"L3 p={error_rate:.3f}: {trial:,} trials, failures={failures}", flush=True)
            if min(failures.values()) < FAILURE_TARGET:
                raise RuntimeError(f"rate {error_rate} failed to reach target: {failures}")
        except Exception as exc:
            events.append({"timestamp": datetime.now(UTC).isoformat(), "category": "error", "rate_index": rate_index, "error_rate": error_rate, "error": repr(exc), "trials": trial, "failures": dict(failures)})
            (HERE / "events.json").write_text(json.dumps(events, indent=2) + "\n"); raise
        summary = summarize_l3_rate(rows, rate_index, error_rate, trial, len(cache), cache_hits)
        with gzip.open(row_path, "wt", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
        checkpoint.write_text(json.dumps(summary, indent=2) + "\n"); summaries.append(summary)
        events.append({"timestamp": datetime.now(UTC).isoformat(), "category": "rate_complete", "rate_index": rate_index, "error_rate": error_rate, "elapsed_seconds": time.perf_counter() - started, **{k: summary[k] for k in ("trials", "leader_rescues", "leader_regressions")}})
        (HERE / "events.json").write_text(json.dumps(events, indent=2) + "\n")
        print(f"L3 p={error_rate:.3f} complete: {trial:,} trials, failures={failures}, R/G={summary['leader_rescues']}/{summary['leader_regressions']}", flush=True)
    rescues = sum(r["leader_rescues"] for r in summaries); regressions = sum(r["leader_regressions"] for r in summaries)
    return {"code": code.validation_record(), "leader": L3_LEADER, "rates": summaries,
            "pooled": {"rescues": rescues, "regressions": regressions, "net": rescues - regressions, "discordant": rescues + regressions, "paired_exact_p": exact_two_sided(rescues, regressions)}}


def render_html(summary: dict[str, Any]) -> str:
    def rows(items: list[dict[str, Any]], fields: tuple[str, ...]) -> str:
        return "".join("<tr>" + "".join(f"<td>{html.escape(str(item.get(field, '')))}</td>" for field in fields) + "</tr>" for item in items)
    bb_fields = ("error_rate", "trials", "paper_failures", "leader_failures", "paper_l_over_p", "leader_l_over_p", "leader_rescues", "leader_regressions", "net_leader_rescues", "paired_exact_p")
    l3_flat = []
    for rate in summary["toric_l3"]["rates"]:
        pmap = {r["policy"]: r for r in rate["policy"]}
        l3_flat.append({"error_rate": rate["error_rate"], "trials": rate["trials"], "paper_failures": pmap[PAPER]["logical_failures"], "leader_failures": pmap[L3_LEADER]["logical_failures"], "paper_l_over_p": pmap[PAPER]["logical_to_physical_ratio"], "leader_l_over_p": pmap[L3_LEADER]["logical_to_physical_ratio"], "leader_rescues": rate["leader_rescues"], "leader_regressions": rate["leader_regressions"], "net_leader_rescues": rate["net_leader_rescues"], "paired_exact_p": rate["paired_exact_p"]})
    headings = "".join(f"<th>{f.replace('_', ' ').title()}</th>" for f in bb_fields)
    return f"""<!doctype html><html><head><meta charset='utf-8'><title>Paired selector confirmation</title><style>body{{font:14px system-ui;margin:28px;background:#101214;color:#eef2f4;max-width:1400px}}section{{padding:18px;margin:20px 0;border:1px solid #30363b;border-radius:12px;background:#171a1d}}table{{border-collapse:collapse;width:100%}}th,td{{padding:8px;border-bottom:1px solid #30363b;text-align:left}}.good{{color:#65d48a}}.bad{{color:#ff7b72}}</style></head><body><h1>Paired rate-curve confirmation</h1><p>Challenge-set improvements are hypotheses; IID paired curves are the transfer test.</p>
<section><h2>Positive control: 4D toric L=2 / message sign</h2><p class='good'>Nine descending rates, 200 failures per policy: pooled net {summary['toric_l2_control']['pooled']['net_leader_rescues']} with paired p={summary['toric_l2_control']['pooled']['paired_exact_p_value']}.</p></section>
<section><h2>BB-108 / message sign</h2><table><thead><tr>{headings}</tr></thead><tbody>{rows(summary['bb108']['rates'], bb_fields)}</tbody></table><p>Pooled: {html.escape(str(summary['bb108']['pooled']))}</p></section>
<section><h2>4D toric L=3 / rewinding</h2><table><thead><tr>{headings}</tr></thead><tbody>{rows(l3_flat, bb_fields)}</tbody></table><p>Pooled: {html.escape(str(summary['toric_l3']['pooled']))}</p></section>
<section><h2>Interpretation</h2><p>The selector is useful only when the rescue/regression imbalance persists on IID noise. Path differences and adversarial-set wins are reported as mechanism evidence, not substitutes for this endpoint.</p></section></body></html>"""


def main() -> None:
    started = time.perf_counter(); events: list[dict[str, Any]] = []
    events.append({"timestamp": datetime.now(UTC).isoformat(), "category": "start", "detail": "Started paired confirmation"})
    bb = archive_bb108(); control = l2_control(); l3 = run_l3(events)
    summary = {"design": {"paired": True, "common_failure_target": FAILURE_TARGET, "rates_descend": True, "path_pruning": PAPER,
                          "primary_endpoint": "paired rescue/regression exact sign test", "l3_rates": list(L3_RATES), "seed": SEED,
                          "pilot_seed": 2026101404, "pilot_reused": False},
               "toric_l2_control": control, "bb108": bb, "toric_l3": l3, "elapsed_seconds": time.perf_counter() - started}
    (HERE / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    (HERE / "index.html").write_text(render_html(summary))
    events.append({"timestamp": datetime.now(UTC).isoformat(), "category": "complete", "elapsed_seconds": summary["elapsed_seconds"]})
    (HERE / "events.json").write_text(json.dumps(events, indent=2) + "\n")
    print(json.dumps({"bb108": bb["pooled"], "toric_l3": l3["pooled"], "elapsed_seconds": summary["elapsed_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
