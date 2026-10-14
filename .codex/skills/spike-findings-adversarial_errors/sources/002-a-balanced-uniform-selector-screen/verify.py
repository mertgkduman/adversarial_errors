#!/usr/bin/env python3
"""Verify paired completeness and summary reconciliation for Spike 002."""

from __future__ import annotations

import csv
import gzip
import json
from collections import defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
manifest = json.loads((HERE / "summary.json").read_text())["manifest"]
summary = list(csv.DictReader((HERE / "summary.csv").open()))
with gzip.open(HERE / "runs.csv.gz", "rt", newline="") as handle:
    rows = list(csv.DictReader(handle))

selectors = set(manifest["selectors"])
grouped = defaultdict(dict)
for row in rows:
    grouped[(row["code_id"], row["weight"], row["sample_index"])][row["policy"]] = row
assert len(grouped) == manifest["paired_errors"]
assert len(rows) == manifest["run_rows"]
assert all(set(policies) == selectors for policies in grouped.values())
assert len({row["code_id"] for row in rows}) == manifest["codes"] == 7
assert all(int(row["path_differences"]) <= int(row["errors"]) for row in summary)
assert all(int(row["rescues_vs_paper"]) + int(row["regressions_vs_paper"]) <= int(row["errors"]) for row in summary)
print(f"low-weight screen verified: {len(grouped)} paired errors, {len(rows)} policy rows")
