"""Index weighted-gap evidence and query arbitrary posterior similarity intervals."""

from __future__ import annotations

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter
import csv
import gzip
from hashlib import sha256
import json
import math
from pathlib import Path
import sqlite3


METHODS = ("bp", "bp_tuned", "qbp", "qbp_tuned", "beam", "asced", "priortilt")
OUTCOMES = ("exact_representative", "stabilizer_equivalent", "syndrome_failure", "logical_failure")
SCHEMA = """
CREATE TABLE cell (
    population TEXT NOT NULL, code TEXT NOT NULL, channel TEXT NOT NULL, decoder TEXT NOT NULL,
    p REAL NOT NULL, lo REAL NOT NULL, hi REAL NOT NULL, estimate REAL NOT NULL,
    n INTEGER NOT NULL, syndrome_failure INTEGER NOT NULL, logical_failure INTEGER NOT NULL
);
CREATE INDEX dimensions ON cell (population,code,channel,decoder,p);
CREATE TABLE input (population TEXT NOT NULL, path TEXT NOT NULL, sha256 TEXT NOT NULL, rows INTEGER NOT NULL);
"""


def open_cases(path):
    opener = gzip.open if path.suffix == ".gz" else open
    return opener(path, "rt", encoding="utf-8", newline="")


def cells_from_file(path, population):
    cells = Counter()
    with open_cases(path) as source:
        reader = csv.DictReader(source)
        if reader.fieldnames is None:
            raise ValueError(f"missing CSV schema in {path}")
        channels = {"x_bsc", "depolarizing", "x_product"}
        rows = 0
        for row in reader:
            if row.get("cohort", "iid") not in {"iid", "population", "iid_mixture", "advanced_iid", "near_tie"}:
                continue
            rows += 1
            p = float(row["physical_p"])
            channel = row["channel"]
            if channel not in channels or not 0 < p < (.75 if channel == "depolarizing" else .5):
                raise ValueError(f"invalid physical channel in {path}")
            if row.get("log_gap_lower") not in (None, ""):
                lo = float(row["log_gap_lower"])
                hi = float(row["log_gap_upper"])
            else:
                quantum = math.log((1-p)/(p/3 if channel == "depolarizing" else p))
                lo = int(row["weight_gap_lower"])*quantum
                hi = int(row["weight_gap_upper"])*quantum
            estimate = float(row["gap"])
            if not 0 <= lo <= hi or not math.isfinite(hi) or not math.isfinite(estimate) or estimate < 0:
                raise ValueError(f"invalid gap evidence in {path}")
            for method in METHODS:
                value = row.get(method)
                if value in (None, "", "unavailable"):
                    continue
                if value not in OUTCOMES:
                    raise ValueError(f"unexpected {method} outcome in {path}: {value}")
                cells[(population, row["code"], channel, method, p, lo, hi, estimate, value)] += 1
    grouped = {}
    for (*key, outcome), n in cells.items():
        counts = grouped.setdefault(tuple(key), [0, 0, 0])
        counts[0] += n
        counts[1] += n*(outcome == "syndrome_failure")
        counts[2] += n*(outcome == "logical_failure")
    return ((*key, *counts) for key, counts in grouped.items()), rows


def build_index(path, populations):
    if path.exists():
        raise ValueError(f"destination already exists: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".building")
    if temporary.exists():
        raise ValueError(f"index build is already present: {temporary}")
    try:
        with sqlite3.connect(temporary) as db:
            db.executescript(SCHEMA)
            count = 0
            for population, files in populations.items():
                for source in sorted(files):
                    cells, rows = cells_from_file(source, population)
                    db.executemany("INSERT INTO cell VALUES (?,?,?,?,?,?,?,?,?,?,?)", cells)
                    digest = sha256(source.read_bytes()).hexdigest()
                    db.execute("INSERT INTO input VALUES (?,?,?,?)", (population, str(source), digest, rows))
                    count += rows
            if not count:
                raise ValueError("no eligible population rows were found")
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    return count


def weighted_count(rows):
    counts = [0, 0, 0]
    for row in rows:
        for i, item in enumerate(row):
            counts[i] += item
    return tuple(counts)


def counts_record(counts):
    total, syndrome, logical = counts
    return {"shots": total, "failures": syndrome+logical, "syndrome_failures": syndrome,
            "logical_failures": logical, "failure_rate": (syndrome+logical)/total if total else None}


def identify_rate(definite, optional):
    n, fs, fl = definite
    o, os, ol = optional
    f, of = fs+fl, os+ol
    successes = o-of
    if not n+o:
        return [None, None]
    lower = f/(n+successes) if n+successes else 1.
    upper = (f+of)/(n+of) if n+of else 0.
    return [lower, upper]


def homogeneous_weight_windows(rows, channel, axis, low, high, include_right):
    """Resolve interval membership on each physical rate's weight-gap lattice."""
    maximum = {}
    quantum = {}
    for p, _, upper, witness, *_ in rows:
        if p not in quantum:
            quantum[p] = math.log((1-p)/(p/3 if channel == "depolarizing" else p))
        maximum[p] = max(maximum.get(p,0), round(max(upper,witness)/quantum[p]))
    windows = {}
    for p, largest in maximum.items():
        step = quantum[p]
        if axis == "similarity" and high == 0.:
            windows[p] = step, 1, 0
            continue
        scores = ([w*step for w in range(largest+1)] if axis == "log_gap"
                  else [math.exp(-w*step) for w in range(largest,-1,-1)])
        first = bisect_left(scores,low)
        last = (bisect_right if include_right else bisect_left)(scores,high)-1
        weight_low, weight_high = (first,last) if axis == "log_gap" else (largest-last,largest-first)
        windows[p] = step, weight_low, weight_high
    return windows


def query(db, *, code, channel, decoder, population, axis, low, high, physical_p=None, closed=False):
    """Count exact memberships and bound uncertain memberships without interpolation."""
    if not math.isfinite(low) or not math.isfinite(high) or not 0 <= low <= high:
        raise ValueError("interval must be finite, nonnegative and ordered")
    if axis == "similarity" and high > 1:
        raise ValueError("posterior similarity is in [0,1]")
    if axis not in {"similarity", "log_gap"}:
        raise ValueError("unknown gap axis")
    if low == high:
        closed = True
    rows = db.execute(
        """SELECT p,lo,hi,estimate,n,syndrome_failure,logical_failure FROM cell
           WHERE population=? AND code=? AND channel=? AND decoder=?
           AND (? IS NULL OR abs(p-?) <= 1e-12)""",
        (population, code, channel, decoder, physical_p, physical_p),
    ).fetchall()
    if not rows:
        raise ValueError("this population has no outcomes for the requested selection")
    include_right = closed or (axis == "similarity" and high == 1.)

    def before_high(value):
        return value <= high if include_right else value < high

    windows = homogeneous_weight_windows(rows, channel, axis, low, high, include_right) if channel != "x_product" else {}
    certain, optional, estimated, exact, total = [], [], [], [], []
    realized = set()
    for p, lower, upper, witness, n, syndrome, logical in rows:
        evidence_exact = lower == upper
        counts = n, syndrome, logical
        total.append(counts)
        exact_score = lower
        if p in windows:
            step, minimum, maximum = windows[p]
            if minimum > maximum:
                continue
            lower, upper, witness = (round(value/step) for value in (lower,upper,witness))
            inside = minimum <= lower and upper <= maximum
            intersects = minimum <= upper and lower <= maximum
            estimate_inside = minimum <= witness <= maximum
        else:
            if axis == "similarity":
                lower, upper, witness = math.exp(-upper), math.exp(-lower), math.exp(-witness)
            if axis == "similarity" and high == 0.:
                continue
            inside = lower >= low and before_high(upper)
            intersects = upper >= low and before_high(lower)
            estimate_inside = witness >= low and before_high(witness)
        if estimate_inside:
            estimated.append(counts)
        if inside:
            certain.append(counts)
            if evidence_exact:
                exact.append(counts)
                realized.add(exact_score)
        elif intersects:
            optional.append(counts)
    certain, optional, estimated, exact, total = map(weighted_count, (certain, optional, estimated, exact, total))
    lower_rate, upper_rate = identify_rate(certain, optional)
    all_failures = total[1] + total[2]
    matched_failures = certain[1] + certain[2]
    possible_failures = matched_failures + optional[1] + optional[2]
    failure_share = ([matched_failures/all_failures, possible_failures/all_failures]
                     if all_failures else [None,None])
    return {
        "code": code, "channel": channel, "decoder": decoder, "population": population, "physical_p": physical_p,
        "physical_rate_nodes": len({r[0] for r in rows}), "axis": axis, "interval": [low, high],
        "right_endpoint_included": include_right,
        "all_sampled": counts_record(total), "definitely_inside": counts_record(certain),
        "unresolved_membership": counts_record(optional), "exact_gap_inside": counts_record(exact),
        "distinct_exact_scores_inside": len(realized), "candidate_estimate_inside": counts_record(estimated),
        "gap_identification_failure_rate": [lower_rate, upper_rate],
        "gap_identification_fraction_of_failures": failure_share,
        "possible_event_count": [certain[0], certain[0]+optional[0]],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    build = commands.add_parser("build")
    build.add_argument("--output", required=True, type=Path)
    build.add_argument("--input", default=[], nargs=2, action="append", metavar=("POPULATION", "CSV"))
    build.add_argument("--directory", default=[], nargs=3, action="append", metavar=("POPULATION", "DIR", "GLOB"))
    select = commands.add_parser("query")
    select.add_argument("index", type=Path)
    select.add_argument("--code", required=True)
    select.add_argument("--channel", choices=("x_bsc", "depolarizing", "x_product"), required=True)
    select.add_argument("--decoder", choices=METHODS, required=True)
    select.add_argument("--population", default="dense")
    select.add_argument("--p", type=float, dest="physical_p")
    select.add_argument("--axis", choices=("similarity", "log_gap"), default="similarity")
    select.add_argument("--interval", type=float, nargs=2, required=True, action="append", metavar=("LOW", "HIGH"))
    select.add_argument("--closed", action="store_true")
    args = parser.parse_args()
    if args.command == "build":
        sources = {}
        for population, path in args.input:
            sources.setdefault(population, set()).add(Path(path))
        for population, directory, pattern in args.directory:
            files = set(Path(directory).rglob(pattern))
            if not files:
                parser.error(f"no {pattern} files in {directory}")
            sources.setdefault(population, set()).update(files)
        if not sources:
            parser.error("provide at least one input file or directory")
        print(f"Indexed {build_index(args.output, sources):,} source case rows in {args.output}")
    else:
        with sqlite3.connect(args.index.resolve().as_uri()+"?mode=ro", uri=True) as db:
            results = [query(db, code=args.code, channel=args.channel, decoder=args.decoder, population=args.population,
                             axis=args.axis, low=lo, high=hi, physical_p=args.physical_p, closed=args.closed)
                       for lo, hi in args.interval]
        print(json.dumps(results[0] if len(results) == 1 else results, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
