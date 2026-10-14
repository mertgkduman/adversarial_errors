#!/usr/bin/env python3
"""Verify completeness and paired invariants for Spike 003."""

from __future__ import annotations

import csv
import gzip
import json
from collections import Counter, defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
SELECTORS = {"signed_llr_accumulation", "message_sign_changes", "rewinding_score"}


def main() -> None:
    summary = json.loads((HERE / "summary.json").read_text())
    with gzip.open(HERE / "runs.csv.gz", "rt", newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    assert summary["manifest"]["paired_errors"] == 6480
    assert len(rows) == 19440
    grouped: dict[tuple[str, str, str], set[str]] = defaultdict(set)
    counts = Counter()
    for row in rows:
        key = (row["sector"], row["stabilizer_index"], row["half_index"])
        grouped[key].add(row["policy"])
        counts[(row["sector"], row["stabilizer_index"])] += row["policy"] == "signed_llr_accumulation"
        assert len(json.loads(row["stabilizer_support"])) == 6
        assert len(json.loads(row["half_support"])) == 3
        assert len(json.loads(row["complement_support"])) == 3
        assert row["syndrome_success"].lower() in {"true", "1"}
    assert len(grouped) == 6480
    assert all(policies == SELECTORS for policies in grouped.values())
    assert len(counts) == 648
    assert all(count == 10 for count in counts.values())
    assert (HERE / "index.html").stat().st_size > 1000
    double_summary = json.loads((HERE / "double_summary.json").read_text())
    with gzip.open(HERE / "double_runs.csv.gz", "rt", newline="", encoding="utf-8") as handle:
        double_rows = list(csv.DictReader(handle))
    assert double_summary["manifest"]["paired_errors"] == 2048
    assert len(double_rows) == 6144
    double_grouped: dict[tuple[str, str], set[str]] = defaultdict(set)
    for row in double_rows:
        double_grouped[(row["sector"], row["case_index"])].add(row["policy"])
        assert len(json.loads(row["support"])) == 6
        assert row["syndrome_success"].lower() in {"true", "1"}
    assert len(double_grouped) == 2048
    assert all(policies == SELECTORS for policies in double_grouped.values())
    assert (HERE / "double.html").stat().st_size > 1000
    print("4D toric L=3 scale control verified: 6,480 pure halves plus 2,048 double-half challenges")


if __name__ == "__main__":
    main()
