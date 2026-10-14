#!/usr/bin/env python3
"""Verify the transfer-gate output against archive invariants and known anchors."""

from __future__ import annotations

import csv
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader((HERE / "transfer_gate.csv").open()))
summary = json.loads((HERE / "summary.json").read_text())
by_code = {row["codeId"]: row for row in rows}

assert len(rows) == 19
assert len(by_code) == 19
assert sum(
    summary[field]
    for field in (
        "positiveTransferCodes",
        "negativeTransferCodes",
        "rootLimitedCodes",
        "latentPathSensitiveCodes",
        "noObservedTransferCodes",
        "paperLeaderCodes",
    )
) == 19
for row in rows:
    pairs = int(row["pairedTrials"])
    assert int(row["paperActiveTrials"]) <= pairs
    assert int(row["leaderActiveTrials"]) <= pairs
    assert int(row["leaderRescues"]) + int(row["leaderRegressions"]) <= pairs
    if row["leaderPolicy"] != "signed_llr_accumulation":
        assert row["diagnosticAurocGap"] != ""
        assert row["diagnosticStrictRecoveryGap"] != ""

toric = by_code["toric-4d-l2"]
assert (toric["leaderRescues"], toric["leaderRegressions"], toric["gate"]) == (
    "31",
    "20",
    "observed-positive-transfer",
)
assert by_code["x-cube-l3"]["gate"] == "root-limited"
assert by_code["color-triangular-d3"]["gate"] == "latent-path-sensitive"
assert by_code["gb-254"]["gate"] == "no-observed-transfer"
print("transfer gate verified: 19 codes, all invariants and anchors pass")
