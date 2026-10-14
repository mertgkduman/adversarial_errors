#!/usr/bin/env python3
"""Verify paired confirmation completeness and suppression constraints."""

from __future__ import annotations

import csv
import gzip
import json
from collections import defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
POLICIES = {"signed_llr_accumulation", "rewinding_score"}


def main() -> None:
    summary = json.loads((HERE / "summary.json").read_text())
    assert len(summary["bb108"]["rates"]) == 3
    assert len(summary["toric_l2_control"]["rates"]) == 9
    assert len(summary["toric_l3"]["rates"]) == 3
    assert summary["design"]["pilot_reused"] is False
    for index, rate in enumerate(summary["toric_l3"]["rates"]):
        with gzip.open(HERE / f"toric_l3_rate_{index}.csv.gz", "rt", newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        grouped: dict[str, set[str]] = defaultdict(set)
        for row in rows:
            grouped[row["trial"]].add(row["policy"])
        assert len(grouped) == rate["trials"]
        assert all(policies == POLICIES for policies in grouped.values())
        assert min(item["logical_failures"] for item in rate["policy"]) >= 50
        assert max(item["logical_to_physical_ratio"] for item in rate["policy"]) < 1.0
    assert all(max(row["paper_l_over_p"], row["leader_l_over_p"]) < 1.0 for row in summary["bb108"]["rates"])
    assert (HERE / "index.html").stat().st_size > 1500
    print("paired confirmation verified: 3 BB-108 archive rates, 3 fresh L=3 rates, 9-rate positive control")


if __name__ == "__main__":
    main()
