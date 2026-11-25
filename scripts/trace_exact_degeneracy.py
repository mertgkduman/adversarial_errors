"""Trace canonical decoder beliefs on certified tied physical representatives."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np

from adversarial_errors.exact_degeneracy_cases import collect_exact_pairs
from adversarial_errors.degeneracy_paths import AscedPaths, BeamPaths, PriorTiltPaths
from adversarial_errors.degeneracy_posterior_paths import _event_mask
from bp_registry.css import CssCode
from bp_registry.quaternary.asced import construct_splitter_batch, QualifiedAscedBatch
from bp_registry.quaternary.numerics import probabilities_to_llrs
from dataclasses import replace
from bp_registry.quaternary.compiled import CompiledBp4Graph
from run_degeneracy_channel import GRID, ROOT, PAULI_ORDER, load_code, prepared_decoder, syndromes, survey_identity


def pair_probability(log_scores):
    return pair_probability_from_log_odds(float(log_scores[0])-float(log_scores[1]))


def pair_probability_from_log_odds(log_odds):
    return np.exp(-np.logaddexp(0, [-log_odds, log_odds])).tolist()


def factorized_pair_log_odds(beliefs, pair, pauli):
    """Cancel shared coordinates before summing the pair's log odds."""
    first, second = pair
    indices = np.flatnonzero(first != second)
    if pauli:
        return math.fsum(beliefs[indices, first[indices]] - beliefs[indices, second[indices]])
    signs = second[indices].astype(int) - first[indices]
    return math.fsum(signs * beliefs[indices])


def belief_trace(graph, code, syndrome, pair, p, iterations, pauli):
    """Continue to a fixed cap after recording the first valid hard decision."""
    if pauli:
        old = graph.initial_v2c()
    else:
        old = np.full(graph.table.edge_count, math.log((1-p)/p))
    rows = []
    first_match = None
    candidate = None
    for iteration in range(1, iterations + 1):
        sweep = graph.sweep(old, syndrome) if pauli else graph.sweep(old, syndrome, error_rate=p)
        old = sweep.v2c if pauli else sweep.new_v2c
        candidate = PAULI_ORDER[sweep.candidate] if pauli else sweep.candidate
        valid = bool(sweep.converged) if pauli else bool(np.array_equal((code.hz @ candidate) % 2, syndrome))
        if valid and first_match is None:
            first_match = iteration
        if pauli:
            # Reconstruct normalized log marginals from identity-referenced LLRs.
            logm = np.column_stack((np.zeros(code.n), -sweep.beliefs))
            log_odds = factorized_pair_log_odds(logm[:, PAULI_ORDER], pair, True)
            logm -= np.logaddexp.reduce(logm, axis=1)[:, None]
            scores = [float(logm[np.arange(code.n), PAULI_ORDER[member]].sum()) for member in pair]
            beliefs = logm[:, PAULI_ORDER]
        else:
            llr = sweep.beliefs
            log_odds = factorized_pair_log_odds(llr, pair, False)
            log0 = -np.logaddexp(0, -llr)
            log1 = -np.logaddexp(0, llr)
            scores = [float(np.where(member == 1, log1, log0).sum()) for member in pair]
            beliefs = llr
        rows.append({"iteration": iteration, "beliefs": beliefs.tolist(), "candidate": candidate.tolist(),
                     "syndrome_match": valid, "pair_factorized_log_scores": scores,
                     "pair_factorized_probability": pair_probability_from_log_odds(log_odds),
                     "pair_factorized_log_odds": log_odds})
    return {"sweeps": rows, "first_match": first_match, "trace_after_match": True}


def event_pair(method, event, first, second):
    pair = np.stack((first, second))
    mask = _event_mask(pair, method, "pauli" if method == "asced" else "x", event)
    if method == "priortilt":
        weights = -(pair & 1) @ np.asarray(event["offsets"])
    else:
        weights = np.zeros(2)
    if not mask.any():
        probabilities = None
    elif mask.all():
        probabilities = pair_probability(weights)
    else:
        probabilities = mask.astype(float).tolist()
    return {"first_admitted": bool(mask[0]), "second_admitted": bool(mask[1]),
            "pair_conditional_probability": probabilities,
            "pair_conditional_log_odds": float(weights[0]-weights[1]) if mask.all() else None}


class CompiledAscedPaths:
    """Qualified canonical paths evaluated by the compiled BP4 sweep."""

    def __init__(self, code, p, priors=None):
        self.code = code
        self.iterations = 20
        self.priors = (np.tile([1-p, p/3, p/3, p/3], (code.n, 1)) if priors is None
                       else np.asarray(priors, dtype=float))
        css = CssCode(code.hx, code.hz, code.logical_x, code.logical_z)
        self.batch = construct_splitter_batch(css, delta=2, row_weight=2, attempt_cap=50000)
        if not isinstance(self.batch, QualifiedAscedBatch):
            raise ValueError("aSCED splitter search exhausted")
        self.graph = CompiledBp4Graph.from_working_checks(self.batch.h_ext, self.priors)

    def run(self, syndrome, shot_id=0, priors=None):
        batch = self.batch
        if priors is None:
            graph = self.graph
        else:
            probabilities = np.asarray(priors, dtype=float)
            if probabilities.shape != (self.code.n, 4):
                raise ValueError("prior shape must match the code")
            llrs = np.asarray([probabilities_to_llrs(row, profile=self.graph.profile)
                               for row in probabilities])
            graph = replace(self.graph, prior_llrs=llrs)
        split_x = sum(row.role == "x" for row in self.batch.rows)
        x_count = self.code.hx.shape[0]
        extended = []
        for path in range(4):
            bits = tuple((path >> i) & 1 for i in range(2))
            extended.append(np.concatenate((syndrome[:x_count], bits[:split_x],
                                            syndrome[x_count:], bits[split_x:])))
        result = graph.run_batch(np.asarray(extended, dtype=np.uint8),
                                 max_iterations=self.iterations, workers=1)
        events = []
        for path, candidate in enumerate(result.candidates):
            original_valid = bool(np.array_equal(syndromes(self.code, PAULI_ORDER[candidate][None, :])[0], syndrome))
            constraints = [{"role": row.role, "support": list(row.support), "bit": (path >> i) & 1}
                           for i, row in enumerate(self.batch.rows)]
            events.append({"path_id":[0,path], "constraints":constraints,
                           "candidate": PAULI_ORDER[candidate], "valid":original_valid,
                           "extended_valid": bool(result.converged[path]),
                           "iterations":int(result.iterations[path])})
        pool = [event for event in events if event["valid"]]
        chosen = min(pool, key=lambda e:(np.count_nonzero(e["candidate"]), e["path_id"])) if pool else None
        return {"correction": None if chosen is None else chosen["candidate"],
                "valid": chosen is not None, "events":events,
                "termination":"selected" if chosen is not None else "type_i_failure",
                "selected_origin": None if chosen is None else chosen["path_id"],
                "execution":"compiled canonical BP4 traversal"}

def convert(value):
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(type(value).__name__)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--survey", type=Path, required=True)
    parser.add_argument("--code", required=True)
    parser.add_argument("--channel", choices=("x_bsc", "depolarizing"), default="x_bsc")
    parser.add_argument("--p", type=float, default=.06)
    parser.add_argument("--count", type=int, default=24)
    parser.add_argument("--iterations", type=int, default=30)
    parser.add_argument("--seed", type=int, default=261124)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not 0 < args.p < .5 or args.count < 1 or args.iterations < 1:
        parser.error("invalid count, iteration cap, or error rate")
    identity = survey_identity(args.survey)
    code, source = load_code(args.code, args.survey)
    cases = collect_exact_pairs(code, "x_bsc", count=args.count, seed=args.seed)
    sector_rate = args.p if args.channel == "x_bsc" else 2*args.p/3
    tune = ROOT / "results/degeneracy-channel/runs" / args.code / args.code / args.channel / f"{sector_rate:.12g}" / "manifest.json"
    manifest = json.loads(tune.read_text()) if tune.exists() else None
    policies = {p.label: p for p in GRID}
    profiles = {"bp": GRID[0], "qbp": GRID[0]}
    for family in ("bp", "qbp"):
        profiles[family+"_tuned"] = policies[manifest["tuning"][family]["selected"]] if manifest else GRID[0]
    graphs = {name: prepared_decoder(code, args.channel, args.p, policy, name.startswith("qbp"))
              for name, policy in profiles.items()}
    graphs = {k: v if k.startswith("qbp") else v[0] for k,v in graphs.items()}
    controllers = {"beam": BeamPaths(code, sector_rate), "priortilt": PriorTiltPaths(code, sector_rate, seed=args.seed)}
    unavailable = {}
    try:
        row = np.tile([1-args.p-2e-12,args.p,1e-12,1e-12] if args.channel == "x_bsc"
                      else [1-args.p,args.p/3,args.p/3,args.p/3], (code.n,1))
        constructor = AscedPaths if code.n <= 250 else CompiledAscedPaths
        controllers["asced"] = constructor(code, args.p, priors=row)
    except ValueError as exc:
        unavailable["asced"] = str(exc)
    args.output.mkdir(parents=True, exist_ok=True)
    output = args.output / "cases.jsonl.gz"
    unique = set()
    count = 0
    with gzip.open(output, "wt", encoding="utf-8") as handle:
        for case in cases:
            error = np.asarray(case["error"], dtype=np.uint8)
            first, second = (np.asarray(case[k], dtype=np.uint8) for k in ("first","second"))
            target = syndromes(code, error[None,:])[0]
            identity_key = target.tobytes()
            if identity_key in unique:
                continue
            unique.add(identity_key)
            s = target[len(code.hx):]
            item = {"index": count, "code": args.code, "channel": args.channel, "p": args.p,
                    "syndrome": target.tolist(), "error": error.tolist(),
                    "first": first.tolist(), "second": second.tolist(),
                    "physical_pair_conditional_probability": [.5,.5],
                    "certification": {k:v for k,v in case.items() if k not in {"error","first","second","stabilizer"}},
                    "stabilizer": case["stabilizer"], "decoders": {}, "controllers": {}}
            if args.channel == "depolarizing":
                item["certification"]["depolarizing_proof"] = (
                    "X projection of every same-class Pauli representative lies in the certified binary coset; "
                    "Pauli weight is at least the X projection weight, proving both tied pure-X leaders are globally minimal.")
            for name, graph in graphs.items():
                pauli = name.startswith("qbp")
                trace = belief_trace(graph, code, target if pauli else s, (first,second),
                                     args.p if pauli else sector_rate, args.iterations, pauli)
                trace["policy"] = profiles[name].label
                if not pauli and args.channel == "depolarizing":
                    trace["score_scope"] = "X-sector factorized conditional pair probability; Z-sector factors cancel for the two pure-X candidates"
                item["decoders"][name] = trace
            for name, controller in controllers.items():
                result = controller.run(target if name == "asced" else s, shot_id=count)
                for event in result["events"]:
                    event["original_pair"] = event_pair(name, event, first, second)
                item["controllers"][name] = result
            handle.write(json.dumps(item, default=convert, allow_nan=False) + "\n")
            count += 1
    provenance = {"code":args.code, "source":source, "channel":args.channel, "p":args.p,
                  "requested_cases":args.count, "actual_unique_syndromes":count,
                  "iterations":args.iterations, "seed":args.seed, "unavailable":unavailable,
                  "binary_sector_error_rate": sector_rate,
                  "policies":{k:v.label for k,v in profiles.items()}, "tuning_source":str(tune) if manifest else None,
                  "interpretation":"pair conditional probability normalizes only two certified leading physical representatives; BP score is product of per-qubit marginals; snapshots after first match are fixed-cap continuation",
                  "cases_sha256": hashlib.sha256(output.read_bytes()).hexdigest(), **identity}
    (args.output/"manifest.json").write_text(json.dumps(provenance, indent=2)+"\n")
    print(json.dumps(provenance))


if __name__ == "__main__":
    main()
