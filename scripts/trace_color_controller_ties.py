"""Find additional Beam and PriorTilt splits on exact Steane ties."""
from __future__ import annotations

import argparse
from collections import Counter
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
from run_degeneracy_channel import load_code, logical_labels, syndromes, survey_identity
from run_exact_near_ties import outcome
from trace_exact_degeneracy import convert
from trace_near_tie_examples import event_scores


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--survey", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    kernel = survey_identity(args.survey)
    code, source = load_code("color", args.survey)
    table = EdgeTable.from_check_matrix(code.hz)
    spec = PriorTiltSpec(initial=10, round_len=5, rounds=4)
    seed = 261129
    rng = np.random.default_rng(28313)
    pairs = collect_exact_pairs(code,count=24,seed=seed)
    rates = (.06,.10,.18,.28,.38,.45,.49)
    counts = Counter()
    seen = set()
    args.output.mkdir(parents=True,exist_ok=True)
    archive = args.output/"cases.jsonl.gz"
    with gzip.open(archive,"wt",encoding="utf-8") as handle:
        for p in rates:
            base = math.log((1-p)/p)
            config = BeamPaths(code,p).config
            for i,pair in enumerate(pairs):
                first, second = pair["first"], pair["second"]
                target = syndromes(code,first[None,:])[0]
                pair.update(target=target,label=logical_labels(code,first[None,:])[0])
                sector = target[len(code.hx):]
                outside = (first | second) == 0
                for trial in range(30):
                    prior = np.full(code.n,base)
                    prior[outside] += rng.uniform(0,[.02,.2,1.8][trial%3],int(outside.sum()))
                    if ("beam",i) not in seen:
                        controller = FairLegController(code.hz,sector,error_rate=p,config=config,prior_llrs=prior)
                        decoded = controller.run_beam(controller.initial_bp())
                        correction = decoded.candidate
                        events = [dict(fixed=list(unit.segment.fixed), candidate=unit.segment.candidate,
                                       path_id=unit.unit_id, parent_id=unit.parent_id, valid=unit.segment.converged)
                                  for unit in decoded.units if unit.segment is not None]
                        save_split(handle,"beam",pair,prior,events,correction,code,p,i,trial,seen,counts)
                    if ("priortilt",i) not in seen:
                        controller = PriorTiltPaths(code,p,spec=spec,seed=seed)
                        controller.decoder = PriorTiltDecoder(table,prior,spec,seed)
                        decoded = controller.run(sector,shot_id=i*30+trial)
                        save_split(handle,"priortilt",pair,prior,decoded["events"],decoded["correction"],
                                   code,p,i,trial,seen,counts)
    receipt = dict(code="color", rates=rates, attempts_per_rate_and_case=30, case_seed=seed, prior_seed=28313,
                   evidence="first observed exact split per method and syndrome in ascending base-rate order",
                   split_counts=dict(counts), source=source, kernel=kernel,
                   cases_sha256=sha256(archive.read_bytes()).hexdigest())
    (args.output/"manifest.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print(dict(counts))


def save_split(handle, method, pair, prior, events, correction, code, p, i, trial, seen, counts):
    proved = [{**event, **event_scores(event,method,pair,prior)} for event in events]
    if not any(record["pair_first_conditional_probability"] is not None
               and abs(record["pair_first_conditional_probability"]-.5) > 5e-8 for record in proved):
        return
    seen.add((method,i))
    counts[method] += 1
    entry = dict(code="color", method=method, case=i, profile_attempt=trial, p=p, prior_llrs=prior,
                 first=pair["first"], second=pair["second"], syndrome=pair["target"], proof=pair["proof"],
                 initial_pair_first_probability=.5, events=proved, correction=correction,
                 outcome=outcome(code,pair,correction))
    handle.write(json.dumps(entry,default=convert,allow_nan=False)+"\n")


if __name__ == "__main__":
    main()
