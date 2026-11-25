"""Collect independent IID cases across a fixed grid of physical rates.

All four decoders receive identical errors at each grid point. Tuned policies
are fixed from the nearest preceding study training rate, before these draws.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import math
import os
from pathlib import Path
import tempfile

import numpy as np

from adversarial_errors.degeneracy import PosteriorOracle
from run_degeneracy_channel import (
    GRID, ROOT, error_id, evaluate, key_from_bits, load_code, logical_labels,
    predictions, prepared_decoder, rand_stream, sample_iid, survey_identity,
    syndromes,
)


def atomic_json(path, data):
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False) as handle:
        tmp = Path(handle.name)
        json.dump(data, handle, indent=2, sort_keys=True, allow_nan=False)
        handle.write("\n")
    os.replace(tmp, path)


def population_node(code, name, channel, level, index, args, oracle, policy_names):
    p = float(level if channel == "x_bsc" else 1.5 * level)
    rng, seed = rand_stream(args.seed, name, channel, f"{index}:{level:.12g}", "dense-evaluation")
    errors = sample_iid(rng, code.n, p, channel, args.shots)
    observed = syndromes(code, errors)
    logical = logical_labels(code, errors)
    outcomes = {}
    grid = {v.label: v for v in GRID}
    for family, pauli in (("bp", False), ("qbp", True)):
        computed = {}
        for method, policy in ((family, "spa"), (family + "_tuned", policy_names[family])):
            if policy not in computed:
                graph = prepared_decoder(code, channel, p, grid[policy], pauli)
                prediction, work = predictions(graph, code, channel, p, observed,
                                               args.iterations, args.workers, pauli)
                computed[policy] = evaluate(code, errors, observed, prediction, work)[0]
            outcomes[method] = computed[policy]
    gap_rows = []
    cache = {}
    # Cache weight facts independently of rate, including large-code repeated
    # error patterns. A class-level cache is valid only for complete cosets.
    for error, syndrome, label in zip(errors, observed, logical, strict=True):
        key = (syndrome.tobytes(), label.tobytes()) if oracle.exact else error.tobytes()
        if key not in cache:
            cache[key] = oracle.analyze(error, p)
        gap_rows.append(cache[key])
    step = math.log((1-p)/(p if channel == "x_bsc" else p/3))
    rows = []
    for i, (error, s, label, facts) in enumerate(zip(errors, observed, logical, gap_rows, strict=True)):
        row = {
            "code": name, "channel": channel, "physical_p": p, "marginal_p": float(level),
            "node": index, "cohort": "iid", "sample": i,
            "syndrome": key_from_bits(s), "logical_label": key_from_bits(label),
            "error": error_id(error), "error_weight": int(np.count_nonzero(error)),
            "gap": (facts["second_weight"]-facts["best_weight"])*step,
            "weight_gap_lower": facts["weight_gap_lower"],
            "weight_gap_upper": facts["weight_gap_upper"],
            "gap_exact": facts["gap_exact"],
            "best_weight": facts["best_weight"], "second_weight": facts["second_weight"],
            "best_error": error_id(np.array(facts["best_error"])),
            "second_error": error_id(np.array(facts["second_error"])),
        }
        for method in ("bp", "bp_tuned", "qbp", "qbp_tuned"):
            row[method] = outcomes[method][i]
        rows.append(row)
    return rows, seed


def advanced_node(code, name, channel, level, index, args, oracle):
    from adversarial_errors.degeneracy_paths import AscedPaths, BeamPaths, PriorTiltPaths
    from adversarial_errors.degeneracy_posterior_paths import _combine, _outcome

    p = float(level if channel == "x_bsc" else 1.5*level)
    rng, seed = rand_stream(args.seed, name, channel, f"{index}:{level:.12g}", "dense-advanced-evaluation")
    errors = sample_iid(rng, code.n, p, channel, args.advanced_shots)
    observed = syndromes(code, errors)
    labels = logical_labels(code, errors)
    sectors = ("x",) if channel == "x_bsc" else ("x", "z")
    rate = p if channel == "x_bsc" else 2*p/3
    controllers = {kind: {s: cls(code, rate, sector=s) for s in sectors}
                   for kind, cls in (("beam", BeamPaths), ("priortilt", PriorTiltPaths))}
    a = None
    unavailable = None
    if code.n <= 250:
        row = [1-p, p/3, p/3, p/3] if channel == "depolarizing" else [1-p-2e-12, p, 1e-12, 1e-12]
        try:
            a = AscedPaths(code, p, priors=np.tile(row, (code.n, 1)))
        except ValueError as exc:
            unavailable = str(exc)
    else:
        unavailable = "scalar aSCED bounded to 250 qubits"
    rows = []
    for i, (error, syndrome, label) in enumerate(zip(errors, observed, labels, strict=True)):
        facts = oracle.analyze(error, p)
        row = {"code": name, "channel": channel, "physical_p": p, "marginal_p": float(level),
               "node": index, "cohort": "advanced_iid", "sample": i,
               "syndrome": key_from_bits(syndrome), "logical_label": key_from_bits(label),
               "error": error_id(error), "gap": facts["gap"], "gap_exact": facts["gap_exact"],
               "weight_gap_lower": facts["weight_gap_lower"], "weight_gap_upper": facts["weight_gap_upper"]}
        for method, sector_controllers in controllers.items():
            parts = []
            for sector, controller in sector_controllers.items():
                obs = syndrome[len(code.hx):] if sector == "x" else syndrome[:len(code.hx)]
                result = controller.run(obs, shot_id=i)
                parts.append((sector, result["correction"] if result["valid"] else None))
            row[method] = _outcome(code, syndrome, error, _combine(parts, code.n))
        row["asced"] = "unavailable" if a is None else _outcome(code, syndrome, error, a.run(syndrome, shot_id=i)["correction"])
        rows.append(row)
    return rows, seed, unavailable


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--survey", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--reference", type=Path, default=ROOT/"results/degeneracy-channel/runs")
    parser.add_argument("--codes", nargs="+", required=True)
    parser.add_argument("--channels", nargs="+", choices=("x_bsc", "depolarizing"), default=("x_bsc", "depolarizing"))
    parser.add_argument("--nodes", type=int, default=81)
    parser.add_argument("--pmin", type=float, default=.015)
    parser.add_argument("--pmax", type=float, default=.115)
    parser.add_argument("--shots", type=int, default=384)
    parser.add_argument("--seed", type=int, default=261124)
    parser.add_argument("--iterations", type=int, default=30)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--advanced-shots", type=int, default=0)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    if args.nodes < 2 or args.shots < 1 or not 0 < args.pmin < args.pmax < .5:
        parser.error("grid needs at least two nodes, positive samples, and 0 < pmin < pmax < .5")
    if args.iterations < 1 or args.workers < 1 or args.advanced_shots < 0:
        parser.error("iterations and workers must be positive")
    levels = np.linspace(args.pmin, args.pmax, args.nodes)
    source_files = sorted((ROOT/"src/adversarial_errors").rglob("*.py"))
    sources = [Path(__file__).resolve(), ROOT/"scripts/run_degeneracy_channel.py", *source_files]
    identity = {"survey": survey_identity(args.survey),
                "study_source_sha256": {str(x.relative_to(ROOT)): hashlib.sha256(x.read_bytes()).hexdigest() for x in sources},
                "nodes": args.nodes, "pmin": args.pmin, "pmax": args.pmax, "shots": args.shots,
                "seed": args.seed, "iterations": args.iterations, "advanced_shots": args.advanced_shots,
                "codes": args.codes, "channels": list(args.channels),
                "sampling": "equal number of independent IID errors at each equally weighted fixed-rate node",
                "training_selection": "nearest prior marginal rate among 0.02, 0.06, 0.10; smaller rate wins ties",
                "numpy": np.__version__}
    args.output.mkdir(parents=True, exist_ok=True)
    run_file = args.output / "run.json"
    if run_file.exists():
        if not args.resume or json.loads(run_file.read_text()) != identity:
            raise ValueError("existing run requires --resume with matching source and arguments")
    else:
        atomic_json(run_file, identity)
    for name in args.codes:
        code, artifact = load_code(name, args.survey)
        code_record = json.loads(json.dumps({**code.validation_record(), **artifact}))
        directory = args.output/name
        directory.mkdir(exist_ok=True)
        code_file = directory/"code.json"
        if code_file.exists() and json.loads(code_file.read_text()) != code_record:
            raise ValueError(f"code identity changed for {name}")
        if not code_file.exists():
            atomic_json(code_file, code_record)
        for channel in args.channels:
            oracle = PosteriorOracle(code, channel)
            destination = directory/channel
            destination.mkdir(exist_ok=True)
            frozen = {}
            for point in (.02, .06, .10):
                reference = args.reference/name/name/channel/f"{point:.12g}"/"manifest.json"
                data = json.loads(reference.read_text())
                frozen[point] = {
                    "bp": data["tuning"]["bp"]["selected"],
                    "qbp": data["tuning"]["qbp"]["selected"],
                    "sha256": hashlib.sha256(reference.read_bytes()).hexdigest(),
                }
            for index, level in enumerate(levels):
                receipt = destination/f"{index:03}.json"
                output = destination/f"{index:03}.csv.gz"
                nearest = min(frozen, key=lambda x: (abs(x-level), x))
                if receipt.exists() and args.resume:
                    old = json.loads(receipt.read_text())
                    extra = destination/f"{index:03}.advanced.csv.gz"
                    if args.advanced_shots and (not extra.exists() or old.get("advanced_csv_sha256") is None):
                        # A node can be interrupted between its population and
                        # advanced evidence writes. Recompute it deterministically.
                        receipt.unlink()
                    elif not output.exists() or hashlib.sha256(output.read_bytes()).hexdigest() != old["csv_sha256"] or old["training_manifest_sha256"] != frozen[nearest]["sha256"] or (args.advanced_shots and hashlib.sha256(extra.read_bytes()).hexdigest() != old["advanced_csv_sha256"]):
                        raise ValueError(f"completed node failed identity check: {receipt}")
                    else:
                        continue
                rows, seed = population_node(code, name, channel, level, index, args, oracle, frozen[nearest])
                temporary = output.with_name(output.name+".tmp")
                with gzip.open(temporary, "wt", newline="") as stream:
                    writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
                    writer.writeheader()
                    writer.writerows(rows)
                os.replace(temporary, output)
                atomic_json(receipt, {"code": name, "channel": channel, "node": index,
                    "marginal_p": float(level), "physical_p": rows[0]["physical_p"],
                    "shots": len(rows), "evaluation_seed_sha256": seed,
                    "frozen_training_level": nearest, "policies": {x:frozen[nearest][x] for x in ("bp","qbp")},
                    "training_manifest_sha256": frozen[nearest]["sha256"],
                    "csv_sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
                    "certified": sum(r["gap_exact"] for r in rows)})
                print(f"{name} {channel} node={index}/{args.nodes-1} p={rows[0]['physical_p']:.7g} certified={sum(r['gap_exact'] for r in rows)}/{len(rows)}", flush=True)
                if args.advanced_shots:
                    advanced, advanced_seed, unavailable = advanced_node(code, name, channel, level, index, args, oracle)
                    extra = destination/f"{index:03}.advanced.csv.gz"
                    temporary = extra.with_name(extra.name+".tmp")
                    with gzip.open(temporary, "wt", newline="") as stream:
                        writer = csv.DictWriter(stream, fieldnames=advanced[0], lineterminator="\n")
                        writer.writeheader()
                        writer.writerows(advanced)
                    os.replace(temporary, extra)
                    info = json.loads(receipt.read_text())
                    info.update(advanced_csv_sha256=hashlib.sha256(extra.read_bytes()).hexdigest(),
                                advanced_seed_sha256=advanced_seed, advanced_shots=len(advanced),
                                asced_unavailable=unavailable)
                    atomic_json(receipt, info)


if __name__ == "__main__":
    main()
