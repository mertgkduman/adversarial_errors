"""Measure a continuous, exact near-tie challenge under declared product priors."""

from __future__ import annotations

import argparse
from dataclasses import replace
from hashlib import sha256
from itertools import combinations
import json
import math
from pathlib import Path

import numpy as np
from numba import njit

from adversarial_errors.degeneracy_paths import BeamPaths
from adversarial_errors.exact_degeneracy_cases import collect_exact_pairs
from bp_registry.canonical.compiled import _candidate_matches, _policy_sweep_into
from bp_registry.canonical.fair_legs import FairLegController
from bp_registry.canonical.prior_tilt import PriorTiltDecoder, PriorTiltSpec
from bp_registry.canonical.schedules import EdgeTable
from run_degeneracy_channel import (
    GRID, PAULI_ORDER, ROOT, csv_gzip, dump_json, error_id, key_from_bits, load_code,
    logical_labels, prepared_decoder, survey_identity, syndromes,
)
from trace_exact_degeneracy import CompiledAscedPaths


@njit(cache=True)
def vector_bp(row_ptr, variables, prior, observed, iterations, rule, damping, alpha, beta, stable, epsilon):
    count = len(prior)
    old = prior[variables].copy()
    fresh = np.empty_like(old)
    c2v = np.empty_like(old)
    beliefs = prior.copy()
    candidate = np.zeros(count, dtype=np.uint8)
    for i in range(iterations):
        _policy_sweep_into(row_ptr, variables, count, old, observed, prior,
                           2, 1., False, rule, damping, 1.-damping, alpha, beta,
                           c2v, beliefs, candidate, fresh, stable, epsilon)
        if _candidate_matches(row_ptr, variables, candidate, observed):
            return candidate, i+1
        old, fresh = fresh, old
    return candidate, iterations


def prepare_pair(code, record):
    """Find the exact closest minimum representative inside the pair support."""
    first, second = (np.asarray(record[k], dtype=np.uint8) for k in ("first", "second"))
    support = np.flatnonzero(first | second)
    outside = np.ones(code.n, dtype=bool)
    outside[support] = False
    weight = int(first.sum())
    target = syndromes(code, first[None, :])[0]
    label = logical_labels(code, first[None, :])[0]
    possibilities = []
    for subset in combinations(support.tolist(), weight):
        c = np.zeros(code.n, dtype=np.uint8)
        c[list(subset)] = 1
        possibilities.append(c)
    pool = np.stack(possibilities)
    matching = np.all(syndromes(code, pool) == target, axis=1) & np.all(logical_labels(code, pool) == label, axis=1)
    pool = pool[matching & np.any(pool != first, axis=1)]
    if not len(pool):
        raise ValueError("certified second representative is absent from its support")
    preference_cost = weight - (pool @ first)
    index = int(np.argmin(preference_cost))
    return {"first": first, "second": pool[index], "outside": outside, "dmin": int(preference_cost[index]),
            "target": target, "label": label, "weight": weight, "pool_size": len(pool)+1,
            "proof": record["proof"]}


def point_prior(pair, nominal_p, similarity):
    """Shift exact leading odds by a continuous amount with a certified ranking."""
    cost = math.log((1-nominal_p)/nominal_p)
    gap = -math.log(similarity)
    outside_penalty = cost/2
    if not 0 < gap < outside_penalty:
        raise ValueError("the requested gap must be below the certified outside-support penalty")
    prior = np.full(len(pair["first"]), cost)
    prior[pair["first"] != 0] -= gap/pair["dmin"]
    prior[pair["outside"]] += outside_penalty
    realized = float(prior @ (pair["second"].astype(float)-pair["first"]))
    if not math.isclose(realized, gap, abs_tol=2e-14):
        raise ValueError("certified posterior odds did not reconcile")
    return prior, gap


def pauli_priors(prior):
    x = 1/(1+np.exp(prior))
    floor = np.full(len(prior), 1e-12)
    return np.column_stack((1-x-2*floor, x, floor, floor))


def outcome(code, pair, correction):
    if correction is None:
        return "syndrome_failure"
    correction = np.asarray(correction, dtype=np.uint8)
    if not np.array_equal(syndromes(code, correction[None, :])[0], pair["target"]):
        return "syndrome_failure"
    if not np.array_equal(logical_labels(code, correction[None, :])[0], pair["label"]):
        return "logical_failure"
    return "exact_representative" if np.array_equal(correction, pair["first"]) else "stabilizer_equivalent"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--survey", type=Path, required=True)
    parser.add_argument("--code", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--shots", type=int, default=2048)
    parser.add_argument("--advanced", type=int, default=128)
    parser.add_argument("--cases", type=int, default=20)
    parser.add_argument("--seed", type=int, default=261127)
    args = parser.parse_args()
    if not 1 <= args.shots or not 0 <= args.advanced <= args.shots or args.cases < 2:
        parser.error("invalid experiment sizes")
    args.output.mkdir(parents=True, exist_ok=True)
    identity = survey_identity(args.survey)
    code, source = load_code(args.code, args.survey)
    nominal = .06
    cases = collect_exact_pairs(code, "x_bsc", count=args.cases, seed=args.seed)
    if len(cases) < 2:
        raise ValueError("insufficient distinct exact cases")
    pairs = [prepare_pair(code, case) for case in cases]
    tune = ROOT/"results/degeneracy-channel/runs"/args.code/args.code/"x_bsc/0.06/manifest.json"
    trained = json.loads(tune.read_text())["tuning"]
    by_label = {policy.label: policy for policy in GRID}
    policies = {"bp": GRID[0], "qbp": GRID[0]}
    policies.update({f"{family}_tuned": by_label[trained[family]["selected"]] for family in ("bp","qbp")})
    graphs = {name: prepared_decoder(code, "x_bsc", nominal, policy, name.startswith("qbp"))
              for name, policy in policies.items()}
    table = EdgeTable.from_check_matrix(code.hz)
    beam_settings = BeamPaths(code, nominal).config
    tilt_settings = PriorTiltSpec(initial=10, round_len=5, rounds=4)
    asced = None
    unavailable = None
    if args.advanced:
        try:
            asced = CompiledAscedPaths(code, nominal)
        except ValueError as exc:
            unavailable = str(exc)
    rng = np.random.default_rng(args.seed)
    chosen = rng.integers(len(pairs), size=args.shots)
    similarities = rng.uniform(.35, 1., size=args.shots)
    advance = set(rng.choice(args.shots, args.advanced, replace=False).tolist())
    rows = []
    for i, (index, similarity) in enumerate(zip(chosen, similarities, strict=True)):
        pair = pairs[index]
        prior, gap = point_prior(pair, nominal, float(similarity))
        probabilities = pauli_priors(prior)
        target = pair["target"]
        x_syn = target[len(code.hx):]
        row = {"code": args.code, "channel": "x_product", "physical_p": nominal, "cohort": "near_tie",
               "sample": i, "case": int(index), "syndrome": key_from_bits(target), "gap": gap,
               "weight_gap_lower": 0, "weight_gap_upper": 0, "log_gap_lower": gap, "log_gap_upper": gap,
               "gap_exact": True, "similarity": float(similarity), "mean_qubit_p": float(probabilities[:,1].mean()),
               "beam": "", "asced": "", "priortilt": ""}
        for name, graph in graphs.items():
            policy = policies[name].resolved(pauli=name.startswith("qbp"))
            if name.startswith("qbp"):
                llrs = np.log(probabilities[:, :1])-np.log(probabilities[:, 1:])
                result = replace(graph, prior_llrs=llrs).run(target, max_iterations=30)
                correction = PAULI_ORDER[result.candidate]
            else:
                stable, epsilon = policy.stabilization_args
                correction, _ = vector_bp(graph[0].row_ptr, graph[0].variables, prior, x_syn, 30,
                                          int(policy.check_rule=="min_sum"), policy.damping,
                                          policy.alpha, policy.beta, int(stable), epsilon)
            row[name] = outcome(code, pair, correction)
        if i in advance:
            controller = FairLegController(code.hz, x_syn, error_rate=nominal, config=beam_settings, prior_llrs=prior)
            beam = controller.run_beam(controller.initial_bp())
            row["beam"] = outcome(code, pair, beam.candidate)
            tilt = PriorTiltDecoder(table, prior, tilt_settings, args.seed).decode(x_syn, shot=i)
            row["priortilt"] = outcome(code, pair, tilt.candidate)
            if asced is not None:
                result = asced.run(target, shot_id=i, priors=probabilities)
                row["asced"] = outcome(code, pair, result["correction"])
        rows.append(row)
    output = args.output/"near-ties.csv.gz"
    csv_gzip(output, rows)
    dump_json(args.output/"cases.json", [
        {**pair, "outside": np.flatnonzero(pair["outside"]).tolist()} for pair in pairs])
    dump_json(args.output/"manifest.json", {
        **identity, "code": code.validation_record(), "source": source, "nominal_p": nominal,
        "physical_channel": "X-only independent product priors conditional on the chosen certified class",
        "sampling": "uniform certified-case index and continuous uniform similarity in [0.35, 1)",
        "priors": "nominal LLR minus gap/dmin on first representative; nominal plus half nominal outside pair support",
        "shots": args.shots, "advanced_subsample": args.advanced, "cases": len(cases), "seed": args.seed,
        "asced_unavailable": unavailable, "sha256": sha256(output.read_bytes()).hexdigest(),
        "policies": {name: policy.label for name, policy in policies.items()},
    })
    print(f"{args.code}: {len(cases)} exact cosets, {len(rows)} continuous similarity shots, {args.advanced} advanced trials")


if __name__ == "__main__":
    main()
