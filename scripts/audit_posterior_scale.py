"""Reconcile exact posterior counts and compare sampled estimates to them."""
from __future__ import annotations

import argparse
import csv
from fractions import Fraction
from hashlib import sha256
import json
import math
from pathlib import Path
from statistics import median

from adversarial_errors.affine_posterior import iid_mass
from run_posterior_scale import posterior

NUMBERS = ("physical_before","physical_after","class_before","class_after")


def audit(root):
    exact, summaries, calibration, inventory = {},[],[],[]
    runs = []
    for path in sorted(root.glob("*.jsonl")):
        records = list(map(json.loads,path.read_text().splitlines()))
        ns = records.pop(0)["manifest"]
        if not records:
            raise ValueError(f"empty posterior measurement: {path}")
        runs.append((path,ns,records))
        inventory.append(dict(file=path.name,sha256=sha256(path.read_bytes()).hexdigest(),
                              code=ns["code"],mode=ns["mode"],cases=len(records)))
    for path,meta,records in runs:
        if meta["mode"] != "exact":
            continue
        for row in records:
            for name,counts in row["histograms"].items():
                if any(value < 0 for value in counts) or sum(counts) != 1 << row["work"][name]["nullity"]:
                    raise ValueError(f"exact affine histogram fails cardinality in {path}/{row['case']}")
            for rate,record in row["exact"].items():
                joint = {name:iid_mass(counts,Fraction(rate)) for name,counts in row["histograms"].items()}
                if joint != {name:Fraction(value) for name,value in record["joint"].items()}:
                    raise ValueError("integer evidence and rational normalizers disagree")
                results = posterior(joint,Fraction(record["physical_error_mass"]))
                if any(float(value) != record["ratios"][field] for field,value in results.items()):
                    raise ValueError("exact posterior ratios differ from archived evidence")
                if not row.get("parities"):
                    exact[meta["code"],row["syndrome"],str(row["pins"]),rate] = results
                summaries.append(dict(run=path.stem,code=meta["code"],n=meta["n"],k=meta["k"],case=row["case"],
                                      p=rate,method="exact",weight=row["weight"],
                                      **{k:float(results[k]) for k in NUMBERS},
                                      class_change=float(results["conditional_class_change"]),class_change_low="",
                                      class_change_high="",residual_ess_class_branch="",outside_certificate=False))
    draws = 0
    for path,meta,records in runs:
        if meta["mode"] == "exact":
            continue
        for row in records:
            rate_payload = next(iter(row["approximate"].values()))
            draws += sum(rate_payload[name]["draws_per_replicate"]*len(rate_payload[name]["replicate_ratios"])
                         for name in ("single","mixture"))
            for rate,observation in row["approximate"].items():
                bounds = observation["certified_bounds"]
                if any(not (0 <= bounds[k][0] <= bounds[k][1] <= 1+1e-12) for k in NUMBERS):
                    raise ValueError(f"malformed probability bounds in {path}")
                expected = exact.get((meta["code"],row["syndrome"],str(row["pins"]),rate))
                if expected:
                    for key in NUMBERS:
                        low,high = bounds[key]
                        if not low-1e-14 <= float(expected[key]) <= high+1e-14:
                            raise ValueError(f"exact posterior lies outside certificate in {path}/{row['case']}")
                for method in ("single","mixture"):
                    entry = observation[method]
                    moments = zip(entry["residual_hits"],entry["residual_ess"],
                                  entry["residual_max_share"],strict=True)
                    if any(hits and share > 0 and ess <= 0 for hits,ess,share in moments):
                        raise ValueError(f"inconsistent residual weight moments in {path}/{row['case']}/{method}")
                    ratios = entry["ratios"]
                    outside = any(not bounds[key][0]-1e-12 <= ratios[key] <= bounds[key][1]+1e-12 for key in NUMBERS)
                    if ratios["physical_after"] < ratios["physical_before"]-1e-13:
                        raise ValueError("conditioned physical correction is contradicted")
                    summaries.append(dict(run=path.stem,code=meta["code"],n=meta["n"],k=meta["k"],
                                          case=row["case"],p=rate,method=method,weight=row["weight"],
                                          **{k:ratios[k] for k in NUMBERS},class_change=ratios["class_change"],
                                          class_change_low=bounds["class_change"][0],class_change_high=bounds["class_change"][1],
                                          residual_ess_class_branch=entry["residual_ess"][3],outside_certificate=outside))
                    if expected:
                        for field in NUMBERS:
                            calibration.append(dict(run=path.stem,case=row["case"],rate=rate,method=method,quantity=field,
                                                    exact=float(expected[field]),estimate=ratios[field],
                                                    absolute_error=abs(ratios[field]-float(expected[field]))))
    if not summaries or not calibration:
        raise ValueError("the audit requires exact and matched sampled measurements")
    return summaries,calibration,dict(inventory=inventory,draws_reused_across_rates=draws,
                                     exact_rate_rows=sum(r["method"]=="exact" for r in summaries),
                                     calibrated_quantities=len(calibration),
                                     outside_certificates=sum(r["outside_certificate"] for r in summaries))


def table(path,records):
    with path.open("w",newline="") as file:
        writer = csv.DictWriter(file,fieldnames=list(records[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path)
    args = parser.parse_args()
    summaries,calibration,receipt = audit(args.root)
    table(args.root/"comparisons.csv",summaries)
    table(args.root/"bb72-calibration.csv",calibration)
    (args.root/"verification.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print(receipt["exact_rate_rows"],receipt["calibrated_quantities"],receipt["draws_reused_across_rates"])
    for run in sorted({r["run"] for r in calibration}):
        for rate in (".02",".06",".10"):
            for method in ("single","mixture"):
                errors = [r["absolute_error"] for r in calibration
                          if r["run"] == run and r["rate"] == rate and r["method"] == method]
                if errors:
                    print(run,rate,method,"median_pp",100*median(errors),"max_pp",100*max(errors))


if __name__ == "__main__":
    main()
