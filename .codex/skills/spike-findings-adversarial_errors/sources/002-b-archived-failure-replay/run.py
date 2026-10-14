#!/usr/bin/env python3
"""Replay archived signed-LLR failures with every selector and full path capture."""

from __future__ import annotations

import csv
import gzip
import importlib.util
import json
import time
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np

from adversarial_errors.algebra import binary_syndrome
from adversarial_errors.beam import BeamSearchConfig, run_prepared_binary_beam_search_many
from adversarial_errors.graph import prepare_binary_graph
from scripts.run_general_beam_performance import _logical_success, _sample_error


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ARCHIVE = ROOT / "results/general_beam_performance_suppression/general_runs.csv.gz"
UNIFORM_PATH = HERE.parent / "002-a-balanced-uniform-selector-screen/run.py"
spec = importlib.util.spec_from_file_location("uniform_screen", UNIFORM_PATH)
uniform = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(uniform)
PAPER = uniform.PAPER
SELECTORS = uniform.SELECTORS
FACTORIES = {code_id: factory for code_id, factory, _, _ in uniform.SPECS}


def selected_failures() -> dict[str, list[dict[str, Any]]]:
    by_weight: dict[str, dict[int, list[dict[str, Any]]]] = defaultdict(lambda: defaultdict(list))
    with gzip.open(ARCHIVE, "rt", newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if (
                row["code_id"] in FACTORIES
                and row["policy"] == PAPER
                and row["logical_failure"] == "True"
            ):
                by_weight[row["code_id"]][int(row["error_weight"])].append(
                    {
                        "trial_seed": int(row["trial_seed"]),
                        "error_rate": float(row["error_rate"]),
                        "weight": int(row["error_weight"]),
                        "rate_index": int(row["rate_index"]),
                        "trial": int(row["trial"]),
                    }
                )
    return {
        code_id: [record for weight in sorted(groups) for record in groups[weight][:6]]
        for code_id, groups in by_weight.items()
    }


def main() -> None:
    started = time.perf_counter()
    events: list[dict[str, Any]] = []
    replay = selected_failures()
    uniform.log(events, "extraction", "Selected archived paper failures", counts={code: len(rows) for code, rows in replay.items()})
    rows: list[dict[str, Any]] = []
    for code_id in sorted(FACTORIES):
        code = FACTORIES[code_id]()
        graph = prepare_binary_graph(code.hz)
        code_started = time.perf_counter()
        for sample_index, record in enumerate(replay[code_id]):
            error = _sample_error(code, record["error_rate"], record["trial_seed"])
            assert int(error.sum()) == record["weight"]
            support = tuple(int(value) for value in np.flatnonzero(error))
            syndrome = binary_syndrome(code.hz, error)
            _, results, timings = run_prepared_binary_beam_search_many(
                graph,
                syndrome,
                selectors=SELECTORS,
                config=BeamSearchConfig.paper_beam8(record["error_rate"]),
            )
            for policy, result in results.items():
                rows.append(
                    {
                        "code_id": code_id,
                        "n": code.n,
                        "k": code.k,
                        "weight": record["weight"],
                        "sample_index": sample_index,
                        "source_rate_index": record["rate_index"],
                        "source_trial": record["trial"],
                        "source_trial_seed": record["trial_seed"],
                        "source_error_rate": record["error_rate"],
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
        uniform.log(events, "code_complete", "Replayed code failures", code=code_id, errors=len(replay[code_id]), elapsed_seconds=time.perf_counter() - code_started)
        print(f"{code_id}: replayed {len(replay[code_id])} archived failures", flush=True)

    summary = uniform.summarize(rows)
    with gzip.open(HERE / "runs.csv.gz", "wt", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    with (HERE / "summary.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(summary[0])); writer.writeheader(); writer.writerows(summary)
    manifest = {
        "codes": len(FACTORIES), "selectors": list(SELECTORS), "paired_errors": len(rows) // len(SELECTORS),
        "run_rows": len(rows), "maximum_failures_per_weight": 6,
        "sampling": "failure-conditioned deterministic replay from suppression archive",
        "elapsed_seconds": time.perf_counter() - started,
    }
    uniform.log(events, "complete", "Completed archived failure replay", **manifest)
    (HERE / "summary.json").write_text(json.dumps({"manifest": manifest, "rows": summary}, indent=2) + "\n")
    (HERE / "events.json").write_text(json.dumps(events, indent=2) + "\n")
    (HERE / "index.html").write_text(uniform.render_html(summary))
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
