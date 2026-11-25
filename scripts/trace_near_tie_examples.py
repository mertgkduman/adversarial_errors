"""Replay selected exact near-ties with canonical posterior traces."""
from __future__ import annotations
import argparse
import csv
from dataclasses import replace
import gzip
from hashlib import sha256
import json
import math
from pathlib import Path

import numpy as np
from bp_registry.canonical.compiled import _candidate_matches, _policy_sweep_into
from bp_registry.canonical.fair_legs import FairLegController
from bp_registry.canonical.prior_tilt import PriorTiltDecoder, PriorTiltSpec
from bp_registry.canonical.schedules import EdgeTable
from adversarial_errors.degeneracy_paths import BeamPaths, PriorTiltPaths
from run_degeneracy_channel import GRID, PAULI_ORDER, load_code, prepared_decoder, survey_identity
from run_exact_near_ties import point_prior, pauli_priors, outcome
from trace_exact_degeneracy import CompiledAscedPaths, factorized_pair_log_odds, pair_probability_from_log_odds
from adversarial_errors.degeneracy_posterior_paths import _event_mask

METHODS = ("bp","bp_tuned","qbp","qbp_tuned","beam","asced","priortilt")
SUCCESS = {"exact_representative","stabilizer_equivalent"}


def select_examples(rows, method, count, include_failures):
    successful = [row for row in rows if row[method] in SUCCESS]
    eligible = [row for row in rows if row[method] in {"syndrome_failure", "logical_failure"}]
    targets = np.linspace(.45, .98, count) if count > 1 else [.90]
    chosen = []
    seen = set()
    for target in targets:
        available = [row for row in successful if row["case"] not in seen]
        if not available and include_failures:
            available = [row for row in eligible if row["case"] not in seen]
        if available:
            row = min(available, key=lambda item: abs(float(item["similarity"])-target))
            chosen.append(row)
            seen.add(row["case"])
    return chosen, len({row["case"] for row in successful})


def trace_bp(graph, target, prior, policy):
    old=prior[graph.variables].copy()
    c2v=np.empty_like(old)
    new=np.empty_like(old)
    beliefs=prior.copy()
    candidate=np.zeros(len(prior), dtype=np.uint8)
    rows=[]
    stable, epsilon=policy.stabilization_args
    for i in range(30):
        _policy_sweep_into(graph.row_ptr,graph.variables,len(prior),old,target,prior,2,1.,False,
                           int(policy.check_rule=="min_sum"),policy.damping,1-policy.damping,
                           policy.alpha,policy.beta,c2v,beliefs,candidate,new,int(stable),epsilon)
        rows.append((beliefs.copy(),candidate.copy()))
        if _candidate_matches(graph.row_ptr,graph.variables,candidate,target):
            break
        old,new=new,old
    return rows

def trace_qbp(graph, target):
    state=graph.initial_v2c()
    rows=[]
    for i in range(30):
        sweep=graph.sweep(state,target)
        rows.append((sweep.beliefs.copy(),PAULI_ORDER[sweep.candidate]))
        state=sweep.v2c
        if sweep.converged:
            break
    return rows

def pair_scores(beliefs, pair, qbp):
    a,b=pair["first"],pair["second"]
    if qbp:
        logs=np.column_stack((np.zeros(len(a)), -beliefs))
        log_odds = factorized_pair_log_odds(logs[:, PAULI_ORDER], (a,b), True)
        logs-=np.logaddexp.reduce(logs,axis=1)[:,None]
        scores=[float(logs[np.arange(len(a)), PAULI_ORDER[x]].sum()) for x in (a,b)]
    else:
        log_odds = factorized_pair_log_odds(beliefs, (a,b), False)
        scores=[float(np.where(x, -np.logaddexp(0,beliefs),-np.logaddexp(0,-beliefs)).sum()) for x in (a,b)]
    return {"factorized_log_scores":scores, "factorized_log_odds":log_odds,
            "factorized_pair_first":pair_probability_from_log_odds(log_odds)[0]}

def event_scores(event, method, pair, prior):
    members=np.stack((pair["first"],pair["second"]))
    mask=_event_mask(members, method, "pauli" if method=="asced" else "x",event)
    llrs = prior
    if method=="priortilt":
        llrs = llrs + np.asarray(event["offsets"])
    if not mask.any():
        p=None
    elif mask.all():
        odds = math.fsum((members[1].astype(int)-members[0]) * llrs)
        p = pair_probability_from_log_odds(odds)[0]
    else:
        p=float(mask[0])
    return {"pair_members_admitted":mask.tolist(),"pair_first_conditional_probability":p}

def json_value(x):
    if isinstance(x,np.ndarray): return x.tolist()
    if isinstance(x,np.generic): return x.item()
    raise TypeError(type(x).__name__)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--survey",type=Path,required=True)
    p.add_argument("--code",required=True)
    p.add_argument("--source",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--examples",type=int,default=3)
    p.add_argument("--include-failures", action="store_true",
                   help="Fill missing distinct cases with observed failures, preserving outcome labels")
    a=p.parse_args()
    if a.examples < 1:
        p.error("--examples must be positive")
    identity=survey_identity(a.survey)
    code,_=load_code(a.code,a.survey)
    source=json.loads((a.source/"manifest.json").read_text())
    records=json.loads((a.source/"cases.json").read_text())
    pairs=[]
    for record in records:
        entry=dict(record)
        entry["first"]=np.array(entry["first"],dtype=np.uint8)
        entry["second"]=np.array(entry["second"],dtype=np.uint8)
        outside = np.zeros(code.n, dtype=bool)
        outside[np.asarray(entry["outside"], dtype=np.intp)] = True
        entry["outside"] = outside
        entry["target"]=np.array(entry["target"],dtype=np.uint8)
        entry["label"]=np.array(entry["label"],dtype=np.uint8)
        pairs.append(entry)
    source_path = a.source/"near-ties.csv.gz"
    if sha256(source_path.read_bytes()).hexdigest() != source["sha256"]:
        raise ValueError("near-tie source checksum does not match its manifest")
    with gzip.open(source_path,"rt",newline="") as handle:
        rows=list(csv.DictReader(handle))
    labels={p.label:p for p in GRID}
    policies={m:labels[source["policies"][m]] for m in METHODS[:4]}
    graphs={m:prepared_decoder(code,"x_bsc",.06,policies[m],m.startswith("qbp")) for m in METHODS[:4]}
    asced=CompiledAscedPaths(code,.06)
    table=EdgeTable.from_check_matrix(code.hz)
    settings=BeamPaths(code,.06).config
    tilt_spec=PriorTiltSpec(initial=10,round_len=5,rounds=4)
    examples=[]
    counts={}
    for method in METHODS:
        selected, successful_cases = select_examples(rows, method, a.examples, a.include_failures)
        counts[method] = {"requested": a.examples, "available_distinct_cases": successful_cases,
                          "selected": len(selected)}
        for row in selected:
            pair=pairs[int(row["case"])]
            prior,gap=point_prior(pair,.06,float(row["similarity"]))
            if not math.isclose(float((pair["second"].astype(int)-pair["first"]) @ prior),
                                gap, rel_tol=1e-9, abs_tol=1e-12):
                raise ValueError("replayed prior did not reproduce the certified gap")
            probabilities=pauli_priors(prior)
            syndrome=pair["target"]
            xs=syndrome[len(code.hx):]
            i=int(row["sample"])
            entry={"method":method,"source_sample":i,"case":int(row["case"]),
                   "source_similarity":float(row["similarity"]),"log_gap":gap,
                   "prior_llrs":prior,"first":pair["first"],"second":pair["second"],
                   "syndrome":syndrome,"source_outcome":row[method],"certification":pair["proof"],
                   "unperturbed_pair_probability":.5,
                   "initial_pair_first_probability":1/(1+math.exp(-gap))}
            if method in METHODS[:4]:
                isq=method.startswith("qbp")
                pol=policies[method].resolved(pauli=isq)
                if isq:
                    graph=replace(graphs[method],prior_llrs=np.log(probabilities[:,:1])-np.log(probabilities[:,1:]))
                    trace=trace_qbp(graph,syndrome)
                else:
                    trace=trace_bp(graphs[method][0],xs,prior,pol)
                entry["sweeps"]=[{"iteration":j+1,"beliefs":b,"candidate":c,**pair_scores(b,pair,isq)}
                                 for j,(b,c) in enumerate(trace)]
                correction=trace[-1][1]
            elif method=="beam":
                controller=FairLegController(code.hz,xs,error_rate=.06,config=settings,prior_llrs=prior)
                run=controller.run_beam(controller.initial_bp())
                correction=run.candidate
                entry["events"]=[]
                for unit in run.units:
                    if unit.segment is None: continue
                    event={"fixed":list(unit.segment.fixed),"path_id":unit.unit_id,"parent_id":unit.parent_id,
                           "candidate":unit.segment.candidate,"valid":unit.segment.converged}
                    entry["events"].append({**event,**event_scores(event,method,pair,prior)})
            elif method=="asced":
                run=asced.run(syndrome,shot_id=i,priors=probabilities)
                correction=run["correction"]
                entry["events"]=[{**event,**event_scores(event,method,pair,prior)} for event in run["events"]]
            else:
                adapter=PriorTiltPaths(code,.06,spec=tilt_spec,seed=source["seed"])
                adapter.decoder=PriorTiltDecoder(table,prior,tilt_spec,source["seed"])
                run=adapter.run(xs,shot_id=i)
                correction=run["correction"]
                entry["events"]=[{**event,**event_scores(event,method,pair,prior)} for event in run["events"]]
            actual=outcome(code,pair,correction)
            if actual != row[method]:
                raise RuntimeError(f"replay mismatch {method} sample {i}: {actual} vs {row[method]}")
            entry["replayed_outcome"]=actual
            entry["correction"] = correction
            examples.append(entry)
    a.output.mkdir(parents=True,exist_ok=True)
    output_path = a.output/"examples.jsonl.gz"
    with gzip.open(output_path,"wt") as handle:
        for entry in examples: handle.write(json.dumps(entry,default=json_value,allow_nan=False)+"\n")
    receipt = {
        "code": a.code, "source": str(a.source), "source_sha256": source["sha256"],
        "examples_sha256": sha256(output_path.read_bytes()).hexdigest(),
        "selection": "Distinct source cases near evenly spaced targets from .45 to .98, preferring same-class success",
        "include_failures": a.include_failures, "counts": counts, "survey": identity,
        "note": "Probabilities normalize the two certified leaders. The BP product of marginals is an approximation.",
    }
    (a.output/"manifest.json").write_text(json.dumps(receipt, indent=2)+"\n")
    print(a.code,counts,flush=True)

if __name__=="__main__":
    main()
