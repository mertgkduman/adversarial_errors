"""Reconcile every dense, advanced, and near-tie shard against the rate index."""

from __future__ import annotations

import argparse
from collections import Counter
import csv
import gzip
from hashlib import sha256
import json
import math
from pathlib import Path
import sqlite3

from query_posterior_similarity import METHODS, query


CODES = ("color", "surface", "bb72", "gross", "bb108", "4d-toric", "a5", "hgp225", "b1", "lp-tanner")
CHANNELS = ("x_bsc", "depolarizing")


def read_json(path):
    return json.loads(path.read_text())


def read_rows(path, receipt, key="csv_sha256"):
    if sha256(path.read_bytes()).hexdigest() != receipt[key]:
        raise ValueError(f"invalid CSV digest: {path}")
    with gzip.open(path, "rt", newline="") as handle:
        return list(csv.DictReader(handle))


def accumulate(totals, key, rows, methods):
    for method in methods:
        outcomes = Counter(row[method] for row in rows if row[method] not in ("", "unavailable"))
        total = sum(outcomes.values())
        if total:
            totals[(*key, method, "n")] += total
            for outcome in ("syndrome_failure", "logical_failure"):
                totals[(*key, method, outcome)] += outcomes[outcome]


def verify(root, index=None):
    expected, seeds, advanced_seeds = Counter(), set(), set()
    near_scores = {}
    for code in CODES:
        for channel in CHANNELS:
            prefix = f"{code}-{channel}"
            source = root/"population"/prefix
            dense = source/code/channel
            advanced = root/"advanced"/prefix/code/channel
            spec = read_json(source/"run.json")
            if spec["nodes"] != 81 or spec["codes"] != [code] or spec["channels"] != [channel]:
                raise ValueError(f"unexpected grid configuration: {prefix}")
            expected_advanced = 2 if code in {"b1","lp-tanner"} else 4
            for i in range(81):
                archive = dense/f"{i:03}.csv.gz"
                receipt = read_json(dense/f"{i:03}.json")
                rows = read_rows(archive, receipt)
                p = receipt["physical_p"]
                certified = sum(row["gap_exact"] == "True" for row in rows)
                if (len(rows) != spec["shots"] or certified != receipt["certified"]
                        or {int(row["sample"]) for row in rows} != set(range(len(rows)))
                        or any((row["code"],row["channel"],float(row["physical_p"]),int(row["node"]))
                               != (code,channel,p,i) for row in rows)):
                    raise ValueError(f"population denominator or identity failed: {archive}")
                seed = receipt["evaluation_seed_sha256"]
                if seed in seeds:
                    raise ValueError("dense evaluation seed was reused")
                seeds.add(seed)
                accumulate(expected, ("dense", code, channel), rows, METHODS[:4])
                path_archive = advanced/f"{i:03}.csv.gz"
                path_receipt = read_json(advanced/f"{i:03}.json")
                path_rows = read_rows(path_archive, path_receipt)
                id_map = {row["sample"]:row for row in rows}
                if (path_receipt["source_sha256"] != receipt["csv_sha256"] or len(path_rows) != expected_advanced
                        or len({row["sample"] for row in path_rows}) != expected_advanced):
                    raise ValueError(f"advanced source or denominator differs: {path_archive}")
                for row in path_rows:
                    original = id_map[row["sample"]]
                    if any(value != row[key] for key,value in original.items() if key != "cohort"):
                        raise ValueError(f"advanced output altered a source observation: {path_archive}")
                advanced_seed = path_receipt["selection_seed_sha256"]
                if advanced_seed in advanced_seeds:
                    raise ValueError("advanced subset seed was reused")
                advanced_seeds.add(advanced_seed)
                accumulate(expected, ("advanced_iid", code, channel), path_rows, METHODS)
        near = root/"near-tie"/code
        receipt = read_json(near/"manifest.json")
        raw = read_rows(near/"near-ties.csv.gz", receipt, "sha256")
        if len(raw) != receipt["shots"] or len({r["sample"] for r in raw}) != len(raw):
            raise ValueError(f"near-tie denominator mismatch: {code}")
        scores = set()
        for row in raw:
            s = float(row["similarity"])
            gap = float(row["gap"])
            if (row["gap_exact"] != "True" or not .35 <= s < 1
                    or float(row["log_gap_lower"]) != gap or float(row["log_gap_upper"]) != gap
                    or not math.isclose(math.exp(-gap), s, abs_tol=1e-14)):
                raise ValueError(f"near-tie score or certification mismatch: {code}")
            scores.add(s)
        near_scores[code] = len(scores)
        accumulate(expected, ("near_tie",code,"x_product"), raw, METHODS)
    index = index if index is not None else root/"similarity.sqlite"
    with sqlite3.connect(index.resolve().as_uri()+"?mode=ro", uri=True) as db:
        actual = db.execute("""SELECT population,code,channel,decoder,SUM(n),SUM(syndrome_failure),SUM(logical_failure)
                               FROM cell WHERE population!='reference' GROUP BY 1,2,3,4""").fetchall()
        actual_counts = {(population, code, channel, decoder, field):count
                         for population,code,channel,decoder,*counts in actual
                         for field,count in zip(("n","syndrome_failure","logical_failure"), counts, strict=True)}
        if actual_counts != dict(expected):
            point = next(key for key in sorted(expected.keys() | actual_counts.keys())
                         if actual_counts.get(key) != expected.get(key))
            raise ValueError(f"SQLite count failed reconciliation for {point}: "
                             f"index={actual_counts.get(point)}, raw={expected.get(point)}")
        for code in CODES:
            for method in METHODS:
                result = query(db, code=code, channel="x_product", decoder=method, population="near_tie",
                               axis="similarity", low=.35, high=1)
                if not result["exact_gap_inside"]["shots"] or result["unresolved_membership"]["shots"]:
                    raise ValueError(f"near-tie evidence missing for {code}/{method}")
    with index.open("rb") as handle:
        index_digest = sha256()
        for block in iter(lambda: handle.read(1024**2), b""):
            index_digest.update(block)
    return {"index_sha256": index_digest.hexdigest(),
            "dense_rate_strata": len(seeds), "advanced_rate_strata": len(advanced_seeds),
            "rate_groups": len(actual), "exact_near_tie_scores": near_scores,
            "counts": [{"population":a,"code":b,"channel":c,"decoder":d,"field":e,"count":count}
                       for (a,b,c,d,e),count in sorted(expected.items())]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--index", type=Path)
    args = parser.parse_args()
    output = verify(args.root, args.index)
    (args.root/"verification.json").write_text(json.dumps(output, indent=2)+"\n")
    print(output["dense_rate_strata"], output["advanced_rate_strata"], output["rate_groups"])


if __name__ == "__main__":
    main()
