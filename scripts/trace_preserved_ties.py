"""Replay exact physical ties under heterogeneous outside-support priors."""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import replace
import gzip
from hashlib import sha256
import json
import math
from pathlib import Path

import numpy as np
from bp_registry.canonical.fair_legs import FairLegController
from bp_registry.canonical.prior_tilt import PriorTiltDecoder, PriorTiltSpec
from bp_registry.canonical.schedules import EdgeTable

from adversarial_errors.degeneracy_paths import BeamPaths, PriorTiltPaths
from adversarial_errors.exact_degeneracy_cases import collect_exact_pairs
from run_degeneracy_channel import GRID, load_code, logical_labels, prepared_decoder, survey_identity, syndromes
from run_exact_near_ties import outcome, pauli_priors
from trace_exact_degeneracy import CompiledAscedPaths, convert
from trace_near_tie_examples import METHODS, event_scores, pair_scores, trace_bp, trace_qbp


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--survey", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True, help="near-tie manifest directory")
    parser.add_argument("--code", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--cases", type=int, default=24)
    parser.add_argument("--seed", type=int, default=261129)
    args = parser.parse_args()
    if args.cases < 2:
        parser.error("at least two cases are required")
    kernel = survey_identity(args.survey)
    code, source = load_code(args.code, args.survey)
    fixed = json.loads((args.reference/"manifest.json").read_text())["policies"]
    by_name = {policy.label: policy for policy in GRID}
    policies = {method: by_name[fixed[method]] for method in METHODS[:4]}
    p = .06
    llr = math.log((1-p)/p)
    graphs = {method: prepared_decoder(code, "x_bsc", p, policy, method.startswith("qbp"))
              for method, policy in policies.items()}
    asced = CompiledAscedPaths(code, p)
    beam_config = BeamPaths(code, p).config
    tilt_spec = PriorTiltSpec(initial=10, round_len=5, rounds=4)
    tilt_table = EdgeTable.from_check_matrix(code.hz)
    rng = np.random.default_rng(args.seed)
    count = Counter()
    distinct_syndromes = set()
    args.output.mkdir(parents=True, exist_ok=True)
    output = args.output/"cases.jsonl.gz"
    with gzip.open(output, "wt", encoding="utf-8") as handle:
        for sample, pair in enumerate(collect_exact_pairs(code, count=args.cases, seed=args.seed)):
            first, second = pair["first"], pair["second"]
            target = syndromes(code, first[None,:])[0]
            if target.tobytes() in distinct_syndromes:
                continue
            distinct_syndromes.add(target.tobytes())
            x_syn = target[len(code.hx):]
            pair.update(target=target, label=logical_labels(code,first[None,:])[0])
            outside = (first | second) == 0
            prior = np.full(code.n, llr)
            prior[outside] += rng.uniform(.04,1.6, int(outside.sum()))
            probabilities = pauli_priors(prior)
            archive = {"case":sample, "code":args.code, "first":first, "second":second, "syndrome":target,
                       "prior_llrs":prior, "proof":pair["proof"], "physical_pair_first":.5, "methods":{}}
            for method in METHODS:
                if method in METHODS[:4]:
                    quaternary = method.startswith("qbp")
                    if quaternary:
                        graph = replace(graphs[method], prior_llrs=np.log(probabilities[:,:1])-np.log(probabilities[:,1:]))
                        trace = trace_qbp(graph, target)
                    else:
                        trace = trace_bp(graphs[method][0], x_syn, prior, policies[method].resolved(pauli=False))
                    correction = trace[-1][1]
                    key = "factorized_pair_first"
                    records = [{"iteration":i+1, "candidate":candidate, "beliefs":beliefs,
                                **pair_scores(beliefs, pair, quaternary)}
                               for i,(beliefs,candidate) in enumerate(trace)]
                else:
                    if method == "beam":
                        controller = FairLegController(code.hz,x_syn,error_rate=p,config=beam_config,prior_llrs=prior)
                        run = controller.run_beam(controller.initial_bp())
                        correction = run.candidate
                        events = [{"fixed":list(unit.segment.fixed), "path_id":unit.unit_id, "parent_id":unit.parent_id,
                                   "candidate":unit.segment.candidate, "valid":unit.segment.converged}
                                  for unit in run.units if unit.segment is not None]
                    elif method == "asced":
                        run = asced.run(target, shot_id=sample, priors=probabilities)
                        correction, events = run["correction"], run["events"]
                    else:
                        controller = PriorTiltPaths(code,p,spec=tilt_spec,seed=args.seed)
                        controller.decoder = PriorTiltDecoder(tilt_table,prior,tilt_spec,args.seed)
                        run = controller.run(x_syn,shot_id=sample)
                        correction, events = run["correction"], run["events"]
                    key = "pair_first_conditional_probability"
                    records = [{**event, **event_scores(event, method, pair, prior)} for event in events]
                separated = any(record[key] is not None and abs(record[key]-.5) > 5e-8 for record in records)
                count[method] += separated
                archive["methods"][method] = {"outcome":outcome(code,pair,correction), "correction": correction,
                                              "records":records,"record_probability":key,"split":separated}
            handle.write(json.dumps(archive, default=convert, allow_nan=False)+"\n")
    receipt = {"code":args.code,"cases":len(distinct_syndromes),"split_counts":dict(count),
               "seed":args.seed,"basis_p":p,"policies":fixed,"kernel":kernel,"source":source,
               "cases_sha256":sha256(output.read_bytes()).hexdigest(),
               "proof":"The two certified equal-weight leaders have unchanged cost. Positive penalties on all "
                       "outside coordinates cannot make another representative more probable."}
    (args.output/"manifest.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print(args.code,len(distinct_syndromes),dict(count),flush=True)


if __name__ == "__main__":
    main()
