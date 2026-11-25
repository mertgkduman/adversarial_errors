"""Trace exact tied pairs selected for the canonical aSCED virtual splitters."""
from __future__ import annotations

import argparse
import gzip
import json
from pathlib import Path
import numpy as np

from adversarial_errors.exact_degeneracy_cases import collect_exact_pairs, collect_odd_stabilizer_pauli_ties
from adversarial_errors.degeneracy_paths import AscedPaths
from trace_exact_degeneracy import CompiledAscedPaths, convert, event_pair
from run_degeneracy_channel import load_code, syndromes, survey_identity


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--survey", required=True, type=Path)
    parser.add_argument("--code", required=True)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--count", type=int, default=8)
    parser.add_argument("--seed", type=int, default=261124)
    parser.add_argument("--p", type=float, default=.06)
    parser.add_argument("--channel", choices=("x_bsc","depolarizing"),default="x_bsc")
    args = parser.parse_args()
    if args.count <= 0 or not 0 < args.p < .5:
        parser.error("positive count and 0 < p < 0.5 required")
    kernel_identity = survey_identity(args.survey)
    code, source = load_code(args.code, args.survey)
    probabilities = ([1-args.p-2e-12, args.p, 1e-12, 1e-12] if args.channel == "x_bsc"
                     else [1-args.p, args.p/3, args.p/3, args.p/3])
    priors = np.tile(probabilities, (code.n, 1))
    controller = CompiledAscedPaths(code, args.p, priors=priors)
    splitters = tuple(tuple(row.support) for row in controller.batch.rows if row.role == "z")
    if not splitters:
        raise ValueError("the qualified batch has no Z splitter to distinguish X-only pairs")
    if args.channel == "x_bsc":
        cases = collect_exact_pairs(code, count=args.count, seed=args.seed,
                                   required_odd_overlap=splitters, attempts_per_stabilizer=70)
    else:
        cases = collect_odd_stabilizer_pauli_ties(code,count=args.count,seed=args.seed,splitters=splitters)
    # Scalar differential tests use the identical qualified splitter construction.
    scalar = AscedPaths(code, args.p, priors=priors) if code.n <= 20 else None
    args.output.mkdir(parents=True, exist_ok=True)
    path = args.output / "cases.jsonl.gz"
    differential = 0
    selection_disagreements = 0
    with gzip.open(path, "wt", encoding="utf-8") as handle:
        for number, case in enumerate(cases):
            first, second = case["first"], case["second"]
            target = syndromes(code, first[None, :])[0]
            result = controller.run(target, shot_id=number)
            for event in result["events"]:
                event["original_pair"] = event_pair("asced", event, first, second)
            if sum(int(event["original_pair"]["first_admitted"]) for event in result["events"]) != 1 or sum(
                int(event["original_pair"]["second_admitted"]) for event in result["events"]
            ) != 1:
                raise ValueError("four virtual paths failed to partition either tied physical representative")
            if not any(event["original_pair"]["first_admitted"] != event["original_pair"]["second_admitted"]
                       for event in result["events"]):
                raise ValueError("selected pair was not split")
            if scalar is not None:
                reference = scalar.run(target, shot_id=number)
                for actual, expected in zip(result["events"], reference["events"], strict=True):
                    if not np.array_equal(actual["candidate"], expected["candidate"]) or actual["valid"] != expected["valid"] or actual["extended_valid"] != expected["extended_valid"]:
                        raise ValueError(f"compiled aSCED path differs from scalar reference on case {number}")
                scalar_origin = reference["selected_origin"]
                compiled_origin = result["selected_origin"]
                if scalar_origin is not None:
                    scalar_origin = list(scalar_origin)
                if compiled_origin is not None:
                    compiled_origin = list(compiled_origin)
                selection_disagreements += scalar_origin != compiled_origin
                differential += 1
            handle.write(json.dumps({"index":number, "code":args.code, "p":args.p,
                                     "cohort":"splitter_targeted_tied_challenge", "syndrome":target,
                                     "pair":case, "controllers":{"asced":result}},
                                    default=convert, allow_nan=False) + "\n")
    (args.output/"manifest.json").write_text(json.dumps(
        {"code":args.code, "p":args.p, "count":len(cases), "requested":args.count,
         "seed":args.seed, "splitters":[list(x) for x in splitters], "source":source,
         "kernel":kernel_identity, "scalar_differential_cases":differential,
         "scalar_selection_disagreements":selection_disagreements,
         "selection":"odd stabilizer overlap with a fixed Z splitter, certified tied global leaders",
         "physical_channel":args.channel, "physical_pair_probability":[.5,.5],
         "qbp_prior_floor_z_y":1e-12 if args.channel == "x_bsc" else None}, indent=2) + "\n")


if __name__ == "__main__":
    main()
