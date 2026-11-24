"""Pool physical witnesses without changing the frozen held-out estimates."""

from __future__ import annotations

import argparse
from collections import Counter
import csv
from dataclasses import dataclass, field
import gzip
import io
import math
from pathlib import Path


@dataclass
class ClassEvidence:
    lower: int = 0
    upper: int | None = None
    best_lower: int = 0
    second_lower: int = 0
    leaders: dict[str, int] = field(default_factory=dict)
    counts: dict[float, Counter] = field(default_factory=dict)

    def add(self, row):
        lo, hi = int(row["weight_gap_lower"]), int(row["weight_gap_upper"])
        if row["reference_weight"]:
            hi = min(hi, int(row["reference_weight"]))
        self.lower = max(self.lower, lo)
        self.upper = hi if self.upper is None else min(self.upper, hi)
        layer = int(row["complete_weight_layer"]) if row["complete_weight_layer"] else -1
        for name in ("best", "second"):
            weight = int(row[f"{name}_weight"])
            weight_lower = weight if row["gap_exact"] == "True" or weight <= layer else layer+1
            bound = f"{name}_lower"
            setattr(self, bound, max(getattr(self, bound), weight_lower))
        for field in ("best", "second"):
            self.leaders[row[f"{field}_error"]] = int(row[f"{field}_weight"])
        if len(self.leaders) > 2:
            self.leaders = dict(sorted(self.leaders.items(), key=lambda item: (item[1], item[0]))[:2])
        counts = self.counts.setdefault(float(row["physical_p"]), Counter())
        counts["iid" if row["cohort"] == "iid" else "challenge"] += 1
        if row["gap_exact"] == "True":
            counts["certified_inputs"] += 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs", nargs="+", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--milp", action="append", default=[], type=Path, help="Optional optimal MILP audit CSV")
    parser.add_argument("--cutoff", type=float, help="Add certified membership for this inclusive log-odds cutoff")
    args = parser.parse_args()
    if args.cutoff is not None and not math.isfinite(args.cutoff):
        parser.error("cutoff must be finite")
    groups = {}
    for run in args.runs:
        for path in run.rglob("syndromes.csv.gz"):
            with gzip.open(path, "rt", newline="") as handle:
                for row in csv.DictReader(handle):
                    key = tuple(row[k] for k in ("code", "channel", "syndrome", "logical_label"))
                    groups.setdefault(key, ClassEvidence()).add(row)
    for path in args.milp:
        with path.open(newline="") as handle:
            for row in csv.DictReader(handle):
                if row["exact_both"] != "True":
                    continue
                key = tuple(row[k] for k in ("code", "channel", "syndrome", "logical_label"))
                evidence = groups[key]
                first, second = int(row["first_weight"]), int(row["second_weight_milp"])
                if not evidence.lower <= second-first <= evidence.upper:
                    raise ValueError("optimal MILP gap disagrees with a certified prior interval")
                evidence.best_lower, evidence.second_lower = first, second
                evidence.lower = evidence.upper = second-first
                evidence.leaders[row["first_witness"]] = first
                evidence.leaders[row["second_witness"]] = second
                evidence.leaders = dict(sorted(evidence.leaders.items(), key=lambda item: (item[1], item[0]))[:2])
    table = []
    for (code, channel, syndrome, logical), group in groups.items():
        entries = sorted(group.leaders.items(), key=lambda item: (item[1], item[0]))
        weight1, weight2 = (item[1] for item in entries[:2])
        lower = max(group.lower, group.second_lower-weight1)
        upper = min(group.upper, weight2-group.best_lower)
        if upper < lower:
            raise ValueError("incompatible certified bounds in one logical class")
        witness_gap = weight2-weight1
        for p, counts in group.counts.items():
            step = math.log((1-p)/(p if channel == "x_bsc" else p/3))
            row = dict(code=code, channel=channel, p=p, syndrome=syndrome,
                              logical_label=logical, weight_gap_lower=lower,
                              weight_gap_upper=upper, gap_exact=lower == upper,
                              log_gap_lower=lower*step, log_gap_upper=upper*step,
                              pooled_witness_gap=witness_gap*step, best_witness=entries[0][0],
                              second_witness=entries[1][0], best_witness_weight=weight1,
                              second_witness_weight=weight2, iid=counts["iid"], challenge=counts["challenge"],
                              certified_inputs=counts["certified_inputs"])
            if args.cutoff is not None:
                row["cutoff_membership"] = ("inside" if upper*step <= args.cutoff else
                                            "outside" if lower*step > args.cutoff else "unresolved")
            table.append(row)
    table.sort(key=lambda r: (r["code"], r["channel"], r["p"], r["log_gap_lower"], r["log_gap_upper"],
                              r["pooled_witness_gap"], r["syndrome"], r["logical_label"]))
    with args.output.open("wb") as destination:
        with gzip.GzipFile(filename="", fileobj=destination, mode="wb", mtime=0) as compressed:
            with io.TextIOWrapper(compressed, encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(table[0]), lineterminator="\n")
                writer.writeheader()
                writer.writerows(table)
    print(f"{len(table):,} syndrome-class-rate records ({len(groups):,} unique channel-class identities)")


if __name__ == "__main__":
    main()
