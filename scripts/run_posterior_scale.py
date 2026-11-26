"""Scale paired physical-representative and class mass calculations for Beam."""
from __future__ import annotations

import argparse
from fractions import Fraction
import gzip
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

import numpy as np

from adversarial_errors.affine_posterior import HistogramKernel, exact_counts, iid_mass
from adversarial_errors.degeneracy_paths import BeamPaths
from run_degeneracy_channel import ROOT, key_from_bits, load_code, logical_labels, survey_identity, syndromes


def replay_cases(code, code_id, limit, archive):
    records = archive/f"{code_id}-x_bsc"/"cases.jsonl.gz"
    manifest = json.loads(records.with_name("manifest.json").read_text())
    if sha256(records.read_bytes()).hexdigest() != manifest["cases_sha256"]:
        raise ValueError(f"changed source archive {records}")
    seen = set()
    with gzip.open(records,"rt") as handle:
        for case in map(json.loads,handle):
            beam = case["controllers"]["beam"]
            if not beam["valid"]:
                continue
            branch = next((e for e in beam["events"] if e["path_id"] == beam["selected_path_id"] and e["fixed"]),None)
            if branch is None:
                continue
            chosen = np.asarray(beam["correction"],dtype=np.uint8)
            target = np.asarray(case["syndrome"],dtype=np.uint8)
            centers = np.asarray([chosen,case["first"],case["second"]],dtype=np.uint8)
            pins = tuple(tuple(e) for e in branch["fixed"])
            if (np.any(centers > 1) or not np.all(syndromes(code,centers) == target)
                    or any(int(chosen[i]) != bit for i,bit in pins)
                    or not np.array_equal(chosen,branch["candidate"])):
                raise ValueError("replayed Beam candidate or path violates the original constraints")
            key = key_from_bits(target)
            if key in seen:
                continue
            seen.add(key)
            yield dict(case=case["index"],syndrome=key,target=target[len(code.hx):],chosen=chosen,
                       centers=centers,pins=pins,reference_p=case["p"],source_sha256=manifest["cases_sha256"],
                       selection="first archived ties with a selected nonroot Beam path")
            if len(seen) == limit:
                return


def seeded_iid_cases(code, limit, p=.06, seed=261126):
    beam = BeamPaths(code,p)
    rng = np.random.default_rng(seed)
    seen = set()
    n = code.n
    for shot,error in enumerate((rng.random((2048,n)) < p).astype(np.uint8)):
        target = syndromes(code,error[None,:])[0]
        key = key_from_bits(target)
        if key in seen:
            continue
        observed = target[len(code.hx):]
        evaluated = beam.run(observed,shot_id=shot)
        if not evaluated["valid"]:
            continue
        branch = next((e for e in evaluated["events"]
                       if e["path_id"] == evaluated["selected_path_id"] and e["fixed"]),None)
        if branch is None:
            continue
        chosen = evaluated["correction"]
        pins = tuple(tuple(pair) for pair in branch["fixed"])
        if not np.array_equal(syndromes(code,chosen[None,:])[0],target) or any(chosen[i] != b for i,b in pins):
            raise ValueError("canonical Beam output did not satisfy its syndrome and branch")
        seen.add(key)
        yield dict(case=shot,syndrome=key,target=observed,chosen=chosen,centers=np.asarray([chosen,error]),
                   pins=pins,reference_p=p,selection="first seeded IID syndromes solved by a nonroot Beam path",
                   case_seed=seed)
        if len(seen) == limit:
            return


def independent_asced_cases(code, code_id, limit):
    source = ROOT/"results/degeneracy-resolution/splitter-targets"/code_id/"cases.jsonl.gz"
    digest = sha256(source.read_bytes()).hexdigest()
    found = 0
    with gzip.open(source,"rt") as handle:
        for row in map(json.loads,handle):
            decoded = row["controllers"]["asced"]
            if not decoded["valid"]:
                continue
            chosen = np.asarray(decoded["correction"],dtype=np.uint8)
            target = np.asarray(row["syndrome"],dtype=np.uint8)
            if np.any(chosen > 1) or target[:len(code.hx)].any():
                continue
            event = next(e for e in decoded["events"] if e["path_id"] == decoded["selected_origin"])
            parities = []
            for constraint in event["constraints"]:
                support,bit = constraint["support"],constraint["bit"]
                if constraint["role"] == "x":
                    admitted = bit == 0
                else:
                    admitted = int(chosen[support].sum()) % 2 == bit
                    parities.append((support,bit))
                if not admitted:
                    break
            else:
                if not np.array_equal(syndromes(code,chosen[None,:])[0],target):
                    raise ValueError("archived selected correction has an invalid original syndrome")
                yield dict(case=row["index"],syndrome=key_from_bits(target),target=target[len(code.hx):],
                           chosen=chosen,centers=np.asarray([chosen,row["pair"]["first"],row["pair"]["second"]]),
                           pins=(),parities=parities,reference_p=row["p"],source_sha256=digest,
                           selection="first archived splitter-targeted aSCED paths admitting the returned X correction")
                found += 1
                if found == limit:
                    return


def systems(code, case):
    logical = (code.logical_z @ case["chosen"]) & 1
    branch_check,branch_target = code.hz,case["target"]
    if case.get("parities"):
        matrix = np.zeros((len(case["parities"]),code.n),dtype=np.uint8)
        for row,(support,_) in enumerate(case["parities"]):
            matrix[row,support] = 1
        branch_check = np.vstack((branch_check,matrix))
        branch_target = np.concatenate((branch_target,[v for _,v in case["parities"]]))
    return (
        ("syndrome",code.hz,case["target"],()),
        ("class",np.vstack((code.hz,code.logical_z)),np.concatenate((case["target"],logical)),()),
        ("branch",branch_check,branch_target,case["pins"]),
        ("class_branch",np.vstack((branch_check,code.logical_z)),np.concatenate((branch_target,logical)),case["pins"]),
    )


def posterior(joint, physical):
    s,c,e,ce = (joint[name] for name in ("syndrome","class","branch","class_branch"))
    if not 0 < physical <= ce <= c <= s or not ce <= e <= s or s-c-e+ce < 0:
        raise ValueError("inconsistent joint posterior masses")
    return dict(physical_before=physical/s,physical_after=physical/e,class_before=c/s,class_after=ce/e,
                branch_mass=e/s,branch_mass_in_class=ce/c,conditional_class_change=ce/e-c/s)


def exact_trial(kernel, code, case, rates, max_bits):
    stats,counts = {},{}
    for name,check,target,pins in systems(code,case):
        start = perf_counter()
        counts[name],spec = exact_counts(kernel,check,target,pins=pins,max_bits=max_bits)
        stats[name] = {**spec,"seconds":perf_counter()-start}
    results = {}
    weight = int(case["chosen"].sum())
    for rate in rates:
        p = Fraction(rate)
        physical = p**weight*(1-p)**(code.n-weight)
        joint = {name:iid_mass(hist,p) for name,hist in counts.items()}
        ratios = posterior(joint,physical)
        results[rate] = {"joint":{name:str(value) for name,value in joint.items()},
                         "physical_error_mass":str(physical),
                         "ratios":{name:float(value) for name,value in ratios.items()}}
    return {"exact":results,"histograms":counts,"work":stats}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--survey",type=Path,required=True)
    parser.add_argument("--library",type=Path,required=True)
    parser.add_argument("--code",required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--cases",type=int,default=3)
    parser.add_argument("--rates",nargs="+",default=[".02",".06"])
    parser.add_argument("--threads",type=int,default=1)
    parser.add_argument("--max-bits",type=int,default=32)
    parser.add_argument("--approximate",action="store_true")
    parser.add_argument("--draws",type=int,default=131072,help="draws per replicate")
    parser.add_argument("--replicates",type=int,default=4)
    parser.add_argument("--weight-cutoff",type=int,choices=range(8))
    parser.add_argument("--refine",action="store_true",help="integrate stabilizer shells and sample conditional charts")
    parser.add_argument("--relaxation-checks",type=int,default=18,help="budget for exact relaxed-check bounds")
    parser.add_argument("--archive",type=Path,default=ROOT/"results/degeneracy-resolution/trajectories")
    parser.add_argument("--seeded-iid",action="store_true")
    parser.add_argument("--asced",action="store_true",help="read qualified aSCED virtual parities and evaluate exactly")
    args = parser.parse_args()
    if (min(args.cases,args.threads,args.draws) < 1 or args.replicates < 2 or not 0 <= args.max_bits <= 36
            or not 1 <= args.relaxation_checks <= 36):
        parser.error("invalid work dimensions")
    if args.asced and (args.approximate or args.seeded_iid):
        parser.error("aSCED uses its separate exact archival cohort")
    kernel_id = survey_identity(args.survey)
    code,source = load_code(args.code,args.survey)
    kernel = HistogramKernel(args.library.resolve(),args.threads)
    if args.asced:
        cases = list(independent_asced_cases(code,args.code,args.cases))
    elif args.seeded_iid:
        cases = list(seeded_iid_cases(code,args.cases))
    else:
        cases = list(replay_cases(code,args.code,args.cases,args.archive))
    if len(cases) < args.cases:
        raise ValueError("insufficient distinct selected Beam branches")
    args.output.parent.mkdir(parents=True,exist_ok=True)
    tmp = args.output.with_suffix(".tmp")
    with tmp.open("w") as out:
        receipt = dict(code=args.code,n=code.n,k=code.k,rank_z=code.rank_z,rank_x=code.rank_x,
                       kernel=kernel_id,code_source=source,code_hash=code.matrix_hash,
                       library_sha256=sha256(args.library.read_bytes()).hexdigest(),
                       threads=args.threads,mode="importance" if args.approximate else "exact",
                       decoder="asced" if args.asced else "beam",rates=args.rates,max_bits=args.max_bits)
        out.write(json.dumps({"manifest":receipt})+"\n")
        for case in cases:
            if args.approximate:
                from estimate_posterior_scale import estimate_trial
                measurement = estimate_trial(kernel,code,case,args.rates,args.draws,args.replicates,
                                             cutoff=args.weight_cutoff,refine=args.refine,check_budget=args.relaxation_checks)
            else:
                measurement = exact_trial(kernel,code,case,args.rates,args.max_bits)
            entry = {key:value for key,value in case.items() if key not in {"target","chosen","centers"}}
            entry.update(correction=key_from_bits(case["chosen"]),weight=int(case["chosen"].sum()),
                         logical_class=key_from_bits(logical_labels(code,case["chosen"][None,:])[0]),**measurement)
            out.write(json.dumps(entry,allow_nan=False)+"\n")
            out.flush()
            print(args.code,case["case"],case["syndrome"],len(case["pins"]),flush=True)
    tmp.replace(args.output)


if __name__ == "__main__":
    main()
