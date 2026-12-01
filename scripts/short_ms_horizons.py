"""Replay the frozen local min-sum settings at shorter caps on the original IID test cells."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np

from short_ms_baseline import ShortMSBaseline
from short_ms_study import DESIGN, OUT, PARAMS, RATES, batch, cell, read, spec, tier


HORIZONS = (5, 10, 15, 20)


def replay_cell(name, code, entry, p):
    cap = entry["cap"]
    start, count = DESIGN["test_start"], tier(code)["test"]
    errors, syndromes, digest = batch(code, p, "test", start=start, count=count)
    stem = cell(name, p)
    metadata = read(stem.with_suffix(".json"))
    expected = dict(code=name, matrix=code.matrix_hash, p=p, cap=cap,
                    start=start, count=count, stream_sha256=digest)
    if (any(metadata[key] != value for key, value in expected.items())
            or metadata["setting_indices"]["local"] != entry["local"]):
        raise ValueError(f"production metadata disagrees with the replay for {stem.name}")
    with np.load(stem.with_suffix(".npz"), allow_pickle=False) as data:
        archived_outcome, archived_work = data["local_outcome"], data["local_work"]

    setting = PARAMS[entry["local"]]
    engine = ShortMSBaseline(code, p / 100)
    prepared = engine.prepare(syndromes)
    earlier = None
    earlier_outcome = np.zeros(count, dtype=np.uint8)
    earlier_sweeps = 0
    earlier_cap = 0
    for limit in sorted({h for h in HORIZONS if h <= cap} | {cap}):
        result = engine.run(prepared, sweeps=limit, **setting)
        outcome = result.classify(code, errors)
        accepted = earlier_outcome != 0
        if earlier is not None:
            if (np.any(result.work < earlier.work)
                    or not np.array_equal(result.candidate[accepted], earlier.candidate[accepted])
                    or not np.array_equal(result.work[accepted], earlier.work[accepted])
                    or not np.array_equal(outcome[accepted], earlier_outcome[accepted])):
                raise ValueError(f"a longer cap changed previously accepted output or reduced work for {stem.name}")
        if limit == cap and (not np.array_equal(outcome, archived_outcome)
                             or not np.array_equal(result.work, archived_work)):
            raise ValueError(f"full-cap replay disagrees with production for {stem.name}")
        invalid, wrong, correct = np.bincount(outcome, minlength=3).tolist()
        total_sweeps = int(result.work.sum())
        new_wrong = int(np.count_nonzero(~accepted & (outcome == 1)))
        new_correct = int(np.count_nonzero(~accepted & (outcome == 2)))
        yield dict(code=name, p_percent=p, count=count, setting_index=entry["local"], **setting,
                   production_cap=cap, previous_horizon=earlier_cap, horizon=limit,
                   invalid=invalid, wrong=wrong, correct=correct,
                   newly_wrong=new_wrong, newly_correct=new_correct,
                   preserved_valid=int(accepted.sum()), total_sweeps=total_sweeps,
                   mean_sweeps=total_sweeps / count, added_sweeps=total_sweeps - earlier_sweeps,
                   added_mean_sweeps=(total_sweeps - earlier_sweeps) / count,
                   matches_production_at_cap=True if limit == cap else "")
        earlier, earlier_outcome = result, outcome
        earlier_sweeps, earlier_cap = total_sweeps, limit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUT / "horizons.csv")
    args = parser.parse_args()
    rows = []
    for name in DESIGN["codes"]:
        code, entry, _ = spec(name)
        for p in RATES:
            rows.extend(replay_cell(name, code, entry, p))
        print(f"Verified horizons for {name}", flush=True)
    with NamedTemporaryFile(mode="w", newline="", encoding="utf-8", dir=args.output.parent,
                            prefix=f".{args.output.stem}-", delete=False) as handle:
        temporary = Path(handle.name)
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(args.output)


if __name__ == "__main__":
    main()
