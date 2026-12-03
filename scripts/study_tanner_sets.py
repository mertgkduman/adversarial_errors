"""Enumerate small CSS Tanner motifs and test their pure-Pauli inducing errors."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import asdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

import numpy as np

from adversarial_errors.algebra import pauli_syndrome
from adversarial_errors.bp import BinaryBPConfig, run_binary_bp
from adversarial_errors.bp4 import BP4Config, run_bp4
from adversarial_errors.codes import named_code
from adversarial_errors.tanner_sets import TannerSector, generator_splits

CODES = ("surface", "color", "bb72", "bb144")
DECODERS = ("binary_spa", "bp4_spa")
SCHEMA = "tanner-set-study-v1"


def sampled_panel(code, sector, graph, splits, max_size, samples, seed):
    """Take the smallest seeded hashes within each predeclared stratum."""
    half_supports = {sites for split in splits for sites in (split.first, split.second)}
    counts = Counter()
    absorbing = []
    samples_by_stratum = defaultdict(list)

    def keep(key, sites):
        digest = sha256(f"{seed}/{code.matrix_hash}/{sector}/{sites}".encode()).digest()
        # Lists are small (at most the configured number of replicas per stratum).
        retained = samples_by_stratum[key]
        item = (digest, sites)
        if len(retained) < samples or item < retained[-1]:
            retained.append(item)
            retained.sort()
            del retained[samples:]

    for sites in graph.connected_supports(max_size):
        motif = graph.profile(sites)
        a, b = len(sites), len(motif.odd_checks)
        counts[a, b, motif.absorbing, motif.elementary, motif.fully_absorbing] += 1
        if motif.absorbing:
            absorbing.append(asdict(motif))
        if sites not in half_supports and (motif.absorbing or b > 0):
            stratum = (a, b, tuple(sorted(motif.variable_degrees)))
            label = "absorbing" if motif.absorbing else "control"
            keep((label, stratum), sites)

    panel = []
    strata = sorted({key for label, key in samples_by_stratum if label == "absorbing"})
    for key in strata:
        positive = samples_by_stratum["absorbing", key]
        control = samples_by_stratum.get(("control", key), ())
        for index, (_, sites) in enumerate(positive):
            matched = index < len(control)
            pair_id = [*key, index] if matched else None
            panel.append({"family": "absorbing", "support": sites, "pair": pair_id})
            if matched:
                panel.append({"family": "matched_nonabsorbing", "support": control[index][1], "pair": pair_id})

    half_strata = defaultdict(list)
    for split in splits:
        a = len(split.first)
        b = len(graph.profile(split.first).odd_checks)
        half_strata[a, b, split.symmetric, split.both_absorbing].append(split)
    for key, population in sorted(half_strata.items()):
        ranked = sorted(population, key=lambda split: sha256(
            f"{seed}/{code.matrix_hash}/{sector}/{split.generator_index}/{split.first}".encode()
        ).digest())
        for split in ranked[:samples]:
            pair = asdict(split)
            # Keep both orientations so equal-syndrome/different-representative tests are explicit.
            union = tuple(sorted(split.first + split.second))
            for half in (split.first, split.second):
                panel.append({"family": "generator_half", "support": half, "split": pair,
                              "localization_support": union})

    catalogue = {
        "graph_hash": graph.graph.graph_hash,
        "connected_counts": [
            {"a": a, "b": b, "absorbing": absorbing_flag, "elementary": elementary,
             "fully_absorbing": fully, "count": count}
            for (a, b, absorbing_flag, elementary, fully), count in sorted(counts.items())
        ],
        "absorbing_supports": absorbing,
        "generator_splits": [asdict(split) for split in splits],
        "split_strata_counts": [
            {"a_half": a, "b_half": b, "symmetric": symmetric, "both_absorbing": both,
             "count": len(population)}
            for (a, b, symmetric, both), population in sorted(half_strata.items())
        ],
    }
    return panel, catalogue


def hard_trace(code, sector, observed, decoder, p, iterations, *, with_marginals=False):
    if decoder == "binary_spa":
        # The other CSS projection has zero syndrome and stays at the zero word.
        checks = code.hz if sector == "x" else code.hx
        m_x = len(code.hx)
        local_syndrome = observed[m_x:] if sector == "x" else observed[:m_x]
        result = run_binary_bp(checks, local_syndrome, error_rate=2 * p / 3,
                               config=BinaryBPConfig(iterations=iterations))
        symbol = 1 if sector == "x" else 2
        words = (result.trace < 0).astype(np.uint8) * symbol
        assert np.array_equal(words[-1], result.final_snapshot.hard_decision * symbol)
    else:
        result = run_bp4(code.pauli_checks, observed, error_rate=p,
                         config=BP4Config(iterations=iterations))
        words = np.argmax(result.trace, axis=2).astype(np.uint8)
        assert np.array_equal(words[-1], result.final_snapshot.hard_decision)
    observed_trace = np.concatenate(((words >> 1) @ code.hx.T,
                                     (words & 1) @ code.hz.T), axis=1) & 1
    residual_checks = observed_trace ^ observed
    matches = np.flatnonzero(~np.any(residual_checks, axis=1))
    first_match = int(matches[0] + 1) if matches.size else None
    assert first_match == result.first_syndrome_match
    trace = words, residual_checks, first_match, result.graph_hash, result.config_hash
    if with_marginals:
        return trace, result.trace
    return trace


def logical_outcome(code, error, candidate, valid):
    if not valid:
        return "syndrome_invalid"
    residual = error ^ candidate
    if np.any((code.logical_z @ (residual & 1)) & 1) or np.any((code.logical_x @ (residual >> 1)) & 1):
        return "valid_wrong_logical"
    return "stabilizer_equivalent" if np.any(residual) else "exact"


def evaluate(code, error, support, trajectory, tail):
    words, residual_checks, first_match, _, _ = trajectory
    residual_vars = (words[-tail:] ^ error) != 0
    tail_union = tuple(map(int, np.flatnonzero(np.any(residual_vars, axis=0))))
    invalid_each = np.any(residual_checks[-tail:], axis=1)
    period = next((lag for lag in range(1, tail // 3 + 1)
                   if np.array_equal(words[-tail + lag:], words[-tail:-lag])), None)
    final = logical_outcome(code, error, words[-1], not invalid_each[-1])
    first = None if first_match is None else logical_outcome(code, error, words[first_match - 1], True)
    return {
        "final": final,
        "first_valid": first,
        "first_match": first_match,
        "tail_all_invalid": bool(np.all(invalid_each)),
        "tail_hard_period": period,
        "tail_residual_qubits": tail_union,
        "persistent_checks": np.flatnonzero(np.all(residual_checks[-tail:], axis=0)).tolist(),
        "localized_never_match": first_match is None and set(tail_union).issubset(support),
    }


def sparse_words(words):
    return [[(int(i), int(row[i])) for i in np.flatnonzero(row)] for row in words]


def run_sector(code, sector, panel, graph, p, iterations, tail):
    trajectories = {}
    evidence = {}
    parents = []
    symbol = 1 if sector == "x" else 2
    checks = code.pauli_checks
    for parent in panel:
        support = parent["support"]
        localization_support = parent.get("localization_support", support)
        trials = []
        sizes = {decoder: Counter() for decoder in DECODERS}
        for size in range(1, len(support) + 1):
            for inducing in combinations(support, size):
                error = np.zeros(code.n, dtype=np.uint8)
                error[list(inducing)] = symbol
                observed = pauli_syndrome(checks, error)
                syndrome_key = np.packbits(observed, bitorder="little").tobytes().hex()
                result = {}
                for decoder in DECODERS:
                    key = (decoder, syndrome_key)
                    if key not in trajectories:
                        trace = hard_trace(code, sector, observed, decoder, p, iterations)
                        trajectories[key] = trace
                        words, residual_checks, _, graph_hash, config_hash = trace
                        evidence["/".join(key)] = {
                            "syndrome": np.flatnonzero(observed).tolist(),
                            "graph_hash": graph_hash, "config_hash": config_hash,
                            "hard_decisions": sparse_words(words),
                            "residual_checks": [np.flatnonzero(row).tolist() for row in residual_checks],
                        }
                    outcome = evaluate(code, error, localization_support, trajectories[key], tail)
                    outcome["trajectory"] = "/".join(key)
                    result[decoder] = outcome
                    if outcome["localized_never_match"]:
                        sizes[decoder][size] += 1
                trials.append({"support": inducing, "decoders": result})
        minimum = {decoder: min(counts, default=None) for decoder, counts in sizes.items()}
        parents.append({
            **parent, "localization_support": localization_support,
            "structure": asdict(graph.profile(support)), "inducing_errors": trials,
            "localized_critical_number": minimum,
            "localized_strength_at_critical": {decoder: sizes[decoder][minimum[decoder]]
                                               for decoder in DECODERS},
        })
    return {"parents": parents, "trajectories": evidence}


def literature_fixture(p, iterations, tail):
    # The published nonzero syndrome for the first template is a separate decoder input.
    # Here we always recompute the actual physical-error syndrome from the listed sites.
    code = named_code("b1")
    graph = TannerSector(code.hz)
    supports = ((0, 1, 6), (0, 351, 405), (477, 478, 483))
    union = tuple(sorted(supports[1] + supports[2]))
    error = np.zeros(code.n, dtype=np.uint8)
    error[list(union)] = 1
    assert not np.any(pauli_syndrome(code.pauli_checks, error))
    assert not np.any((code.logical_z @ error) & 1)
    assert graph.profile(supports[1]).odd_checks == graph.profile(supports[2]).odd_checks
    return {
        "schema": SCHEMA, "code": code.validation_record(), "p": p, "iterations": iterations,
        "tail": tail, "source": "https://arxiv.org/html/2501.08036v2#S3.SS1",
        "union": asdict(graph.profile(union)),
        **run_sector(code, "x", [
            {"family": "published_3_3_support", "support": supports[0]},
            {"family": "published_stabilizer_half", "support": supports[1], "localization_support": union},
            {"family": "published_stabilizer_half", "support": supports[2], "localization_support": union},
        ], graph, p, iterations, tail),
    }


def study(code_name, p, iterations, tail, max_size, samples, seed):
    code = named_code(code_name)
    cells = {}
    for sector, checks in (("x", code.hz), ("z", code.hx)):
        graph = TannerSector(checks)
        panel, catalogue = sampled_panel(
            code, sector, graph, list(generator_splits(code, sector)), max_size, samples, seed,
        )
        cells[sector] = {"catalogue": catalogue, **run_sector(code, sector, panel, graph, p, iterations, tail)}
    return {
        "schema": SCHEMA, "code": code.validation_record(),
        "settings": {"p_depolarizing": p, "p_css_sector": 2 * p / 3, "iterations": iterations,
                     "tail": tail, "max_connected_size": max_size, "replicas_per_stratum": samples,
                     "seed": seed, "damping": 0.0, "clip": 50.0, "schedule": "flooding"},
        "sectors": cells,
    }


def replay_marginals(record, code_name, sector, key):
    """Rebuild the decoder posterior and check the archived hard trajectory."""
    code = named_code(code_name)
    if code.matrix_hash != record["code"]["matrix_hash"]:
        raise ValueError("ordered matrix identity changed")
    if "sectors" in record:
        cell = record["sectors"][sector]
        settings = record["settings"]
        p, iterations = settings["p_depolarizing"], settings["iterations"]
    else:
        if sector != "x":
            raise ValueError("the B1 fixture contains the X-error sector")
        cell = record
        p, iterations = record["p"], record["iterations"]
    evidence = cell["trajectories"][key]
    decoder = key.split("/", 1)[0]
    target = np.zeros(len(code.pauli_checks), dtype=np.uint8)
    target[evidence["syndrome"]] = 1
    trace, marginals = hard_trace(code, sector, target, decoder, p, iterations, with_marginals=True)
    words, residual_checks, _, graph_hash, config_hash = trace
    decisions = [[tuple(site) for site in row] for row in evidence["hard_decisions"]]
    checks = [np.flatnonzero(row).tolist() for row in residual_checks]
    if graph_hash != evidence["graph_hash"] or config_hash != evidence["config_hash"]:
        raise ValueError("decoder graph or configuration identity changed")
    if sparse_words(words) != decisions or checks != evidence["residual_checks"]:
        raise ValueError("replayed trajectory differs from archived decisions or checks")
    quantity = "posterior_llr" if decoder == "binary_spa" else "posterior_log_probabilities_I_X_Z_Y"
    return {quantity: marginals.tolist()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--code", action="append", choices=(*CODES, "b1-fixture"))
    parser.add_argument("--output", type=Path, default=Path("results/tanner-sets"))
    parser.add_argument("--p", type=float, default=.06)
    parser.add_argument("--iterations", type=int, default=20)
    parser.add_argument("--tail", type=int, default=8)
    parser.add_argument("--max-size", type=int, default=4, choices=range(1, 5))
    parser.add_argument("--samples", type=int, default=2)
    parser.add_argument("--seed", type=int, default=17001)
    parser.add_argument("--replay", type=Path, help="read a campaign JSON and emit a verified posterior trace")
    parser.add_argument("--trajectory", help="trajectory key from the selected archive")
    parser.add_argument("--sector", choices=("x", "z"), default="x")
    args = parser.parse_args()
    if args.replay:
        codes = args.code or [args.replay.stem]
        if args.trajectory is None or len(codes) != 1:
            parser.error("--replay requires --trajectory and a single code")
        code = "b1" if codes[0] == "b1-fixture" else codes[0]
        record = json.loads(args.replay.read_text())
        print(json.dumps(replay_marginals(record, code, args.sector, args.trajectory), allow_nan=False))
        return
    if not 0 < args.p < .75 or not 3 <= args.tail <= args.iterations or args.samples < 1:
        parser.error("require 0 < p < .75, 3 <= tail <= iterations and samples >= 1")
    args.output.mkdir(parents=True, exist_ok=True)
    for code in args.code or CODES:
        if code == "b1-fixture":
            result = literature_fixture(args.p, args.iterations, args.tail)
        else:
            result = study(code, args.p, args.iterations, args.tail, args.max_size, args.samples, args.seed)
        path = args.output / f"{code}.json"
        temporary = path.with_suffix(".json.tmp")
        temporary.write_text(json.dumps(result, separators=(",", ":"), allow_nan=False) + "\n")
        temporary.replace(path)
        print(path, flush=True)


if __name__ == "__main__":
    main()
