"""Verify complete controller replay shards and tabulate exact tie cohorts."""
from __future__ import annotations

import argparse
import csv
import gzip
from hashlib import sha256
import json
import math
from pathlib import Path

import numpy as np

from run_controller_mechanisms import ExactSyndrome, aggregate, exact_fibers
from run_degeneracy_channel import key_from_bits, load_code, survey_identity


def verify_run(directory, manifest, fibers):
    code, known = fibers
    outcomes, receipts = [], []
    for run in manifest["rates"]:
        path = directory/run["path"]
        digest = sha256(path.read_bytes()).hexdigest()
        if digest != run["sha256"]:
            raise ValueError(f"changed replay archive: {path}")
        p = run["p"]
        with gzip.open(path,"rt") as source:
            rows = [json.loads(line) for line in source]
        if len(rows) != int(manifest["syndromes"]) or len(rows) != len(known):
            raise ValueError(f"incomplete syndrome inventory: {path}")
        results = {name:np.zeros(4) for name in rows[0]["runs"]}
        for row,(target,support) in zip(rows,known,strict=True):
            if row["syndrome"] != key_from_bits(target) or row["p"] != p:
                raise ValueError(f"syndrome or rate mismatch: {path}")
            oracle = ExactSyndrome(code,target,support,p)
            approx = np.count_nonzero(support,axis=1)
            direct = p**approx*(1-p)**(code.n-approx)
            p_s = float(direct.sum())
            norm = direct/p_s
            p_class = np.bincount(oracle.class_indices,weights=norm,minlength=len(oracle.classes))
            masses = (float(p_class[oracle.ties].sum()),float(p_class[~oracle.ties].sum()))
            if (not math.isclose(p_s,row["physical_mass"],rel_tol=1e-12)
                    or not math.isclose(float(p_class.max()),row["map_success"],rel_tol=1e-12)
                    or not math.isclose(masses[0],row["tied_class_mass"],abs_tol=1e-12)):
                raise ValueError(f"physical reference mismatch: {path}")
            asced = row["runs"]["asced"]["events"]
            if len(asced) != 4 or not math.isclose(sum(e["original_mass_retained"] for e in asced),1.,abs_tol=1e-12):
                raise ValueError(f"invalid virtual partition: {path}")
            for name,entry in row["runs"].items():
                selected = entry["selected"]
                success = [0.,0.]
                if selected is not None:
                    match = np.flatnonzero(oracle.classes == selected["class"])
                    if len(match):
                        i = match[0]
                        success[0 if oracle.ties[i] else 1] = float(p_class[i])
                if (not math.isclose(sum(success),entry["exact_success"],abs_tol=1e-12)
                        or not math.isclose(row["map_success"]-entry["exact_success"],
                                            entry["selection_regret"]+entry["discovery_deficit"],abs_tol=1e-12)):
                    raise ValueError(f"invalid class outcome decomposition: {path}/{name}")
                results[name] += p_s*np.asarray([masses[0],masses[1],masses[0]-success[0],masses[1]-success[1]])
        summary = {row["decoder"]:row for row in aggregate(manifest["code"],p,rows)}
        for method,(tie,unique,fail_tie,fail_unique) in results.items():
            expected = summary[method]
            if (not math.isclose(fail_tie+fail_unique,expected["failure"],abs_tol=1e-12)
                    or not math.isclose(tie+unique,1.,abs_tol=1e-12)):
                raise ValueError(f"gap cohort denominator mismatch: {path}/{method}")
            outcomes.append(dict(run=directory.name,code=manifest["code"],physical_p=p,decoder=method,
                                 tied_mass=tie,unique_mass=unique,tied_failure_mass=fail_tie,
                                 unique_failure_mass=fail_unique,tied_failure_rate=fail_tie/tie if tie else None,
                                 unique_failure_rate=fail_unique/unique if unique else None))
        receipts.append(dict(run=directory.name,p=p,syndromes=len(rows),sha256=digest))
    return outcomes,receipts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path)
    parser.add_argument("--survey",type=Path,required=True)
    args = parser.parse_args()
    expected = {(f"{code}-.{rate}", p) for code in ("color","surface") for rate,p in (("02",.02),("06",.06),("10",.10))}
    expected.update(("color-gate-ablation",p) for p in (.02,.06,.10))
    kernel = survey_identity(args.survey)
    groups,receipts,cache = [],[],{}
    for path in sorted(args.root.glob("*/manifest.json")):
        manifest = json.loads(path.read_text())
        if manifest["kernel"] != kernel:
            raise ValueError(f"kernel receipt failed: {path}")
        name = manifest["code"]
        if name not in cache:
            code = load_code(name,args.survey)[0]
            cache[name] = code,exact_fibers(code)
        tab,items = verify_run(path.parent,manifest,cache[name])
        groups.extend(tab)
        receipts.extend(items)
    if {(r["run"],r["p"]) for r in receipts} != expected or len(receipts) != len(expected):
        raise ValueError("executed strata differ from declared campaign")
    with (args.root/"gap-cohorts.csv").open("w",newline="") as output:
        writer = csv.DictWriter(output,fieldnames=list(groups[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(groups)
    (args.root/"verification.json").write_text(json.dumps(dict(kernel=kernel,shards=receipts),indent=2)+"\n")
    print(f"Verified {sum(r['syndromes'] for r in receipts)} syndrome/rate records and {len(groups)} gap cohort rows.")


if __name__ == "__main__":
    main()
