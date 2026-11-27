"""Exactly normalize BB72 continuation outcomes and matched holdout controls."""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from functools import lru_cache
import json
from pathlib import Path

import numpy as np

from adversarial_errors.affine_posterior import HistogramKernel, exact_counts, iid_mass
from compare_native_beam import Adapter, NATIVE
from run_degeneracy_channel import ROOT, key_from_bits
from study_beam_convergence import RecordedBeam, config_for, load_study_code, measure
from summarize_beam_convergence import read_rows, unpack

COLLECTION = ROOT / "results/beam-continuation"


def select_cases(collection, controls):
    """Include every discordant holdout shot plus deterministic matched controls."""
    selections = []
    modes = ("native_2", "canonical_opposite_root")
    for native_path in sorted((collection / "native-quota").glob("holdout-bb72-*-iid.jsonl.gz")):
        rate = float(native_path.name.split("-")[2])
        canonical_path = collection / "convergence/holdout" / f"bb72-{rate:.2f}-iid.rows.jsonl.gz"
        canonical = {r["case"]: r for r in read_rows(canonical_path)}
        native = list(read_rows(native_path))
        for mode in modes:
            source = "native_1" if mode == "native_2" else "canonical_1"
            changed = [r for r in native if r[mode]["correct"] != r[source]["correct"]]
            reserved = {r["syndrome"] for r in changed}
            for r in native:
                c = canonical[r["case"]]
                if (r["error"], r["syndrome"]) != (c["error"], c["syndrome"]):
                    raise AssertionError("native and canonical holdout keys diverged")
            for case in changed:
                comparison = canonical[case["case"]]
                x = case[source]
                reference_depth = x.get("first_depth", comparison["depth"])
                reference_weight = x.get("weight", comparison["weight"])
                tag = "rescue" if case[mode]["correct"] else "regression"
                selections.append((rate, mode, tag, case["case"], case, comparison))
                pool = []
                for r in native:
                    c = canonical[r["case"]]
                    first = r[source]
                    if (r["syndrome"] in reserved or r[mode]["correct"] != first["correct"]
                            or r[mode]["updates"] <= first["updates"]
                            or first.get("first_depth", c["depth"]) != reference_depth):
                        continue
                    rank = (first["correct"] != x["correct"],
                            abs(first.get("weight", c["weight"]) - reference_weight),
                            abs(c["weight"] - comparison["weight"]) if c["weight"] is not None
                            and comparison["weight"] is not None else 0,
                            r["case"])
                    pool.append((rank, r, c))
                matched = 0
                for _, r, c in sorted(pool, key=lambda item: item[0]):
                    if matched == controls:
                        break
                    if r["syndrome"] in reserved:
                        continue
                    selections.append((rate, mode, "matched_no_change", case["case"], r, c))
                    reserved.add(r["syndrome"])
                    matched += 1
    return selections


def leading_gap(hist):
    """Weight difference between the two best distinct physical representatives."""
    levels = [w for w, n in enumerate(hist) if n]
    if not levels:
        raise ValueError("there are no representatives in the selected class")
    best = levels[0]
    second = best if hist[best] > 1 else levels[1] if len(levels) > 1 else None
    return dict(minimum_weight=best, minimum_multiplicity=hist[best],
                second_weight=second, weight_gap=None if second is None else second-best)


class ExactRun:
    def __init__(self, args):
        self.code, _ = load_study_code("bb72", args.survey)
        self.kernel = HistogramKernel(args.histogram, 1)
        self.full = np.vstack((self.code.hz, self.code.logical_z))
        self.libraries = args.libraries
        self.counts = lru_cache(maxsize=256)(self._counts)

    def _counts(self, syndrome, logical=None, pins=()):
        target = unpack(syndrome, len(self.code.hz))
        if logical is not None:
            return exact_counts(self.kernel, self.full, np.r_[target, unpack(logical, self.code.k)], pins=pins)[0]
        return exact_counts(self.kernel, self.code.hz, target, pins=pins)[0]

    def corrections(self, rate, mode, r, saved, syndrome):
        if mode == "native_2":
            with Adapter(self.libraries / "observed.so", self.code.hz, rate) as adapter:
                base, facts, _ = adapter.decode(syndrome, NATIVE["native_1"])
                other, evidence, trace = adapter.decode(syndrome, NATIVE[mode], record=True)
            if (facts["updates"], evidence["updates"]) != (r["native_1"]["updates"], r[mode]["updates"]):
                raise AssertionError("native replay work changed")
            return base, other, facts["first_depth"], (), None, trace
        controller = RecordedBeam(self.code.hz, rate, config_for(self.code.hz))
        controller.reset(syndrome, record=True)
        first, work, policies, _, _ = measure(controller)
        if first is None or len(first.fixed) != saved["depth"] or work != saved["prefix"]:
            raise AssertionError("canonical first hit changed")
        search = policies["root-16"]
        select = search.proposal is not None and search.proposal.candidate.sum() < first.candidate.sum()
        taken = search.proposal if select else first
        if r[mode]["updates"] != work + search.extra:
            raise AssertionError("canonical extra work changed")
        trace = {
            stage: dict(fixed=seg.fixed, unmasked=seg.unmasked,
                        llr_by_sweep=np.round(seg.history, 10).tolist())
            for stage, seg in (("first", first), ("returned", taken))
        }
        return first.candidate, taken.candidate, len(first.fixed), first.fixed, taken.fixed, trace

    def run(self, item):
        rate, mode, purpose, match, r, saved = item
        key = r["syndrome"]
        code = self.code
        syndrome = unpack(key, len(code.hz))
        error = unpack(r["error"], code.n)
        if not np.array_equal((code.hz @ error) & 1, syndrome):
            raise AssertionError("saved syndrome does not match injection")
        a, b, depth, pins_a, pins_b, trace = self.corrections(rate, mode, r, saved, syndrome)
        p = Fraction(str(rate))
        histogram = self.counts(key)
        normalizer = iid_mass(histogram, p)
        class_data = {}

        def describe(e, pins):
            if not np.array_equal((code.hz @ e) & 1, syndrome):
                raise AssertionError("selected BB72 correction failed syndrome validation")
            logical = key_from_bits((code.logical_z @ e) & 1)
            if logical not in class_data:
                counts = self.counts(key, logical)
                class_data[logical] = dict(**leading_gap(counts), histogram=counts,
                                           posterior=float(iid_mass(counts, p) / normalizer))
            n = int(e.sum())
            physical = p**n*(1-p)**(code.n-n)
            data = dict(logical=logical, weight=n, physical_posterior=float(physical/normalizer),
                        correction=key_from_bits(e), pins=pins)
            if pins and purpose == "rescue" and r["case"] == match and rate == .06 and mode == "canonical_opposite_root":
                branch = iid_mass(self.counts(key, pins=pins), p)
                conditional = iid_mass(self.counts(key, logical, pins), p)
                data["given_pins"] = dict(retained_mass=float(branch/normalizer),
                                          physical_posterior=float(physical/branch),
                                          class_posterior=float(conditional/branch))
            return data

        first, returned, injected = describe(a, pins_a), describe(b, pins_b), describe(error, ())
        base = r["native_1" if mode == "native_2" else "canonical_1"]
        if first["weight"] != (r["native_1"]["weight"] if mode == "native_2" else saved["weight"]):
            raise AssertionError("first candidate weight changed")
        if (first["logical"] == injected["logical"]) != base["correct"] or (
                returned["logical"] == injected["logical"]) != r[mode]["correct"]:
            raise AssertionError("exact replay logical outcomes changed")
        return dict(code=code.name, rate=rate, mode=mode, selection=purpose, match=match,
                    case=r["case"], syndrome=key, first_depth=depth, syndrome_histogram=histogram,
                    first=first, selected=returned, injected=injected,
                    class_data=class_data, extra_updates=r[mode]["updates"]-base["updates"],
                    trace=trace)


def completed_prefix(temp, complete, keys, fields):
    """Validate the deterministic prefix and recover an interrupted final write."""
    path = complete if complete.exists() else temp
    if not path.exists():
        return 0
    total = 0
    with path.open("rb" if path == complete else "r+b") as stream:
        while line := stream.readline():
            if not line.endswith(b'\n') and path == temp:
                stream.truncate(stream.tell()-len(line))
                break
            row = json.loads(line)
            key = tuple(row[f] for f in fields)
            if total >= len(keys) or key != keys[total]:
                raise ValueError("checkpoint does not match this selection")
            total += 1
    if path == complete and total != len(keys):
        raise ValueError("published output does not cover this selection")
    return total


def initialize(args):
    global instance
    instance = ExactRun(args)


def compute(item):
    return instance.run(item)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--collection", type=Path, default=COLLECTION)
    ap.add_argument("--survey", type=Path, default=ROOT / ".git/degeneracy-runtime/survey")
    ap.add_argument("--libraries", type=Path, required=True)
    ap.add_argument("--histogram", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--controls", type=int, default=1)
    ap.add_argument("--workers", type=int, default=2)
    args = ap.parse_args()
    cases = select_cases(args.collection, args.controls)
    if not cases:
        raise ValueError("no BB72 holdout outcomes located")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    temp = args.output.with_suffix(".jsonl.tmp")
    keys = [(rate, mode, purpose, match, r["case"]) for rate,mode,purpose,match,r,_ in cases]
    completed = completed_prefix(temp, args.output, keys, ("rate","mode","selection","match","case"))
    if args.output.exists():
        return
    with ProcessPoolExecutor(max_workers=args.workers, initializer=initialize, initargs=(args,)) as pool, temp.open("a") as stream:
        for r in pool.map(compute, cases[completed:]):
            print(json.dumps(r, separators=(",", ":"), allow_nan=False), file=stream, flush=True)
            print(r["mode"], r["rate"], r["selection"], r["case"], flush=True)
    temp.replace(args.output)


if __name__ == "__main__":
    main()
