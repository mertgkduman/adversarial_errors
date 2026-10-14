#!/usr/bin/env python3
"""Verify archived failure reconstruction and paired selector completeness."""

from __future__ import annotations

import csv
import gzip
import json
from collections import defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
manifest = json.loads((HERE / "summary.json").read_text())["manifest"]
with gzip.open(HERE / "runs.csv.gz", "rt", newline="") as handle:
    rows = list(csv.DictReader(handle))
groups = defaultdict(dict)
for row in rows:
    groups[(row["code_id"], row["sample_index"])][row["policy"]] = row
assert len(groups) == manifest["paired_errors"]
assert len(rows) == manifest["run_rows"]
assert all(set(policies) == set(manifest["selectors"]) for policies in groups.values())
for policies in groups.values():
    paper = policies["signed_llr_accumulation"]
    assert paper["logical_success"] == "False"
    assert len(json.loads(paper["support"])) == int(paper["weight"])
print(f"archived failure replay verified: {len(groups)} paired failures, {len(rows)} policy rows")
