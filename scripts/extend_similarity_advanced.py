"""Decode an outcome-independent subset of the dense IID population."""

from __future__ import annotations

import argparse
import csv
import gzip
from hashlib import sha256
import json
import os
from pathlib import Path
import tempfile

import numpy as np

from adversarial_errors.degeneracy_paths import BeamPaths, PriorTiltPaths
from adversarial_errors.degeneracy_posterior_paths import _combine, _outcome
from run_degeneracy_channel import load_code, survey_identity, syndromes
from trace_exact_degeneracy import CompiledAscedPaths


def atomic_json(path, value):
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False) as handle:
        temporary = Path(handle.name)
        json.dump(value, handle, indent=2, sort_keys=True)
        handle.write("\n")
    os.replace(temporary, path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True, help="One completed dense population shard")
    parser.add_argument("--survey", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--shots", type=int, default=4)
    parser.add_argument("--large-shots", type=int, default=2)
    parser.add_argument("--seed", type=int, default=26112408)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    if args.shots < 1 or args.large_shots < 1:
        parser.error("sample counts must be positive")

    source_identity = json.loads((args.source / "run.json").read_text())
    if len(source_identity["codes"]) != 1 or len(source_identity["channels"]) != 1:
        raise ValueError("source must contain exactly one code and one channel")
    name = source_identity["codes"][0]
    channel = source_identity["channels"][0]
    kernel = survey_identity(args.survey)
    if kernel != source_identity["survey"]:
        raise ValueError("survey kernel identity differs from source population")
    code, artifact = load_code(name, args.survey)
    original_code = json.loads((args.source/name/"code.json").read_text())
    resolved_code = json.loads(json.dumps({**code.validation_record(), **artifact}))
    if resolved_code != original_code:
        raise ValueError("source code identity mismatch")

    output = args.output/name/channel
    output.mkdir(parents=True, exist_ok=True)
    source_digest = sha256((args.source/"run.json").read_bytes()).hexdigest()
    selected_count = args.shots if code.n <= 250 else args.large_shots
    this_source = Path(__file__).resolve()
    trace_source = Path(__file__).with_name("trace_exact_degeneracy.py").resolve()
    identity = {"code":name, "channel":channel, "source_run_sha256":source_digest,
                "survey":kernel, "seed":args.seed, "shots_per_node":selected_count,
                "selection":"uniform without replacement, per-node deterministic seed, independent of outcomes and gap",
                "producer_sha256":sha256(this_source.read_bytes()).hexdigest(),
                "asced_adapter_sha256":sha256(trace_source.read_bytes()).hexdigest(),
                "limitations":"canonical controlled width-2 beam; four-path qualified aSCED; canonical PriorTilt",
                "nodes":source_identity["nodes"]}
    ident_file = args.output/"run.json"
    if ident_file.exists():
        if not args.resume or json.loads(ident_file.read_text()) != identity:
            raise ValueError("existing run requires matching identity and --resume")
    else:
        atomic_json(ident_file, identity)

    input_dir = args.source/name/channel
    policy_sectors = ("x",) if channel == "x_bsc" else ("x", "z")
    for index in range(source_identity["nodes"]):
        receipt = input_dir/f"{index:03}.json"
        source_file = input_dir/f"{index:03}.csv.gz"
        if not receipt.is_file() or not source_file.is_file():
            raise ValueError(f"missing source node {index}")
        src = json.loads(receipt.read_text())
        source_hash = sha256(source_file.read_bytes()).hexdigest()
        if source_hash != src["csv_sha256"]:
            raise ValueError(f"source node hash mismatch {index}")
        finished = output/f"{index:03}.json"
        archive = output/f"{index:03}.csv.gz"
        if finished.exists() and args.resume:
            evidence = json.loads(finished.read_text())
            if evidence["source_sha256"] != source_hash or sha256(archive.read_bytes()).hexdigest() != evidence["csv_sha256"]:
                raise ValueError(f"resume evidence mismatch {index}")
            continue
        with gzip.open(source_file, "rt", newline="") as stream:
            rows = list(csv.DictReader(stream))
        seed_material = f"{args.seed}/{name}/{channel}/{index}/{source_hash}".encode()
        selection_hash = sha256(seed_material).hexdigest()
        rng = np.random.default_rng(int(selection_hash[:32], 16))
        selected = rng.choice(len(rows), size=min(selected_count, len(rows)), replace=False)
        p = float(src["physical_p"])
        sector_p = p if channel == "x_bsc" else 2*p/3
        controllers = {method:{sector:cls(code, sector_p, sector=sector) for sector in policy_sectors}
                       for method, cls in (("beam", BeamPaths), ("priortilt", PriorTiltPaths))}
        prior = [1-p, p/3, p/3, p/3] if channel == "depolarizing" else [1-p-2e-12, p, 1e-12, 1e-12]
        unavailable = None
        try:
            asced = CompiledAscedPaths(code, p, priors=np.tile(prior, (code.n, 1)))
        except (ValueError, MemoryError) as error:
            asced = None
            unavailable = str(error)
        caches = {method:{sector:{} for sector in policy_sectors} for method in controllers}
        results = []
        for row_id in selected:
            row = dict(rows[int(row_id)])
            physical = np.fromiter((int(x) for x in row["error"]), dtype=np.uint8)
            syndrome = syndromes(code, physical[None, :])[0]
            row["cohort"] = "advanced_iid"
            row["source_sample"] = row["sample"]
            row["source_node_sha256"] = source_hash
            for method, sectors in controllers.items():
                parts = []
                for sector, decoder in sectors.items():
                    target = syndrome[len(code.hx):] if sector == "x" else syndrome[:len(code.hx)]
                    key = target.tobytes()
                    # PriorTilt randomness is shot indexed and must not be cached
                    # across distinct source shots.
                    if method == "priortilt":
                        key = (key, int(row["sample"]))
                    if key not in caches[method][sector]:
                        caches[method][sector][key] = decoder.run(target, shot_id=int(row["sample"]))
                    result = caches[method][sector][key]
                    parts.append((sector, result["correction"] if result["valid"] else None))
                row[method] = _outcome(code, syndrome, physical, _combine(parts, code.n))
            if asced is None:
                row["asced"] = "unavailable"
            else:
                result = asced.run(syndrome, shot_id=int(row["sample"]))
                row["asced"] = _outcome(code, syndrome, physical, result["correction"])
            results.append(row)
        temp = archive.with_name(archive.name+".tmp")
        with gzip.open(temp, "wt", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=results[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(results)
        os.replace(temp, archive)
        atomic_json(finished, {"node":index, "source_sha256":source_hash,
                    "selection_seed_sha256":selection_hash, "source_samples":len(rows), "selected":len(results),
                    "asced_unavailable":unavailable, "csv_sha256":sha256(archive.read_bytes()).hexdigest()})
        print(f"{name} {channel} node={index} selected={len(results)} asced={unavailable or 'available'}", flush=True)


if __name__ == "__main__":
    main()
