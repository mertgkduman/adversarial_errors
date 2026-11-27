"""Replay paired code-capacity shots with IonQ Beam quotas and a branch-depth gate."""

from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import csv
import ctypes as ct
from dataclasses import dataclass
from functools import lru_cache
from fractions import Fraction
import gzip
import json
from pathlib import Path

import numpy as np
from scipy.stats import binomtest

from build_native_beam_comparison import UPSTREAM
from run_degeneracy_channel import DEFAULT_CODES, ROOT, key_from_bits
from study_beam_convergence import load_study_code
from summarize_beam_convergence import chosen, read_rows, unpack

# Native stops at its convergence counter. All gates retain the native
# score, branch order, and strict prior-weight comparison.
NATIVE = {
    "native_1": (1, 0, -1),
    "native_2": (2, 0, -1),
    "native_4": (4, 0, -1),
    "native_32": (32, 0, -1),
    "native_2_cap16": (2, 0, 16),
    "native_2_after_split": (2, 1, -1),
    "native_2_depth2": (2, 2, -1),
    "native_2_depth2_cap16": (2, 2, 16),
}
CANONICAL = {
    "canonical_frontier": "second_frontier",
    "canonical_depth2_frontier": "frontier-16-deep",
    "canonical_opposite_root": "root-16-deep",
    "canonical_sibling": "sibling-4",
}
PRESETS = (3, 2, 10, 5)
FACTS = ("updates", "first_depth", "prefix", "hits", "unique", "duplicates",
         "repeated_pins", "root_skip_conflict", "cap_exhausted", "branch_calls",
         "zero_shortcut", "trace_length")


class Adapter:
    def __init__(self, library, checks, rate):
        self.lib = ct.CDLL(str(library), mode=ct.RTLD_LOCAL)
        array = np.ctypeslib.ndpointer(flags="C_CONTIGUOUS")
        self.lib.beam_create.argtypes = [ct.c_int] * 3 + [array, array, ct.c_double] + [ct.c_int] * 4
        self.lib.beam_create.restype = ct.c_void_p
        self.lib.beam_drop.argtypes = [ct.c_void_p]
        self.lib.beam_drop.restype = None
        self.lib.beam_decode.argtypes = [ct.c_void_p, array] + [ct.c_int] * 3 + [array] * 5 + [ct.c_int]
        self.lib.beam_decode.restype = None
        rows, columns = (v.astype(np.intc) for v in np.nonzero(checks))
        m, self.n = checks.shape
        self.raw = self.lib.beam_create(m, self.n, len(rows), rows, columns, rate, *PRESETS)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.lib.beam_drop(self.raw)

    def decode(self, syndrome, settings, *, record=False):
        candidate = np.empty(self.n, dtype=np.uint8)
        raw = np.empty(len(FACTS), dtype=np.int64)
        length = 60 if record else 0
        root = np.empty(self.n if record else 0, dtype=np.float64)
        terminal = np.empty_like(root)
        trace = np.empty((length, 6), dtype=np.intc)
        self.lib.beam_decode(self.raw, syndrome, *settings, candidate, raw, root, terminal, trace, length)
        facts = dict(zip(FACTS, raw.tolist(), strict=True))
        details = None
        if record and not facts["zero_shortcut"]:
            if facts["trace_length"] > length:
                raise AssertionError("branch trace was truncated")
            details = dict(sweeps=trace[:facts["trace_length"]].tolist(),
                           root_llr=serial_llrs(root), last_attempt_llr=serial_llrs(terminal))
        return candidate, facts, details


def serial_llrs(values):
    return [float(x) if np.isfinite(x) else None for x in values]


@dataclass
class Outcome:
    candidate: np.ndarray
    logical_class: str | None
    work: dict


def decode_shard(dataset, meta, args, code, shard):
    rate = meta["p"]
    check = code.hz
    edge_count = int(check.sum())
    output = args.out / f"{dataset}-{shard.stem}.jsonl.gz"
    temp = Path(f"{output}.tmp")
    audits = Counter()
    count = 0
    with Adapter(args.libraries / "observed.so", check, rate) as observed, \
         Adapter(args.libraries / "native.so", check, rate) as unmodified, \
         gzip.open(temp, "wt", compresslevel=3) as stream:

        def solve(syndrome, mode):
            candidate, work, _ = observed.decode(syndrome, NATIVE[mode])
            valid = work["first_depth"] >= 0 and np.array_equal((check @ candidate) & 1, syndrome)
            logical_class = key_from_bits((code.logical_z @ candidate) & 1) if valid else None
            return Outcome(candidate, logical_class, work)

        @lru_cache(maxsize=256)
        def evaluate(key):
            syndrome = unpack(key, len(check))
            # When quota one never finds a solution, none of the other settings
            # can diverge from its traversal. Reuse the exactly observed work.
            base = solve(syndrome, "native_1")
            policy = {}
            for mode in NATIVE:
                policy[mode] = base if mode == "native_1" or base.work["first_depth"] < 0 else solve(syndrome, mode)
                if mode in ("native_1", "native_2", "native_4", "native_32") and audits[mode] < args.audit:
                    expected, _, _ = unmodified.decode(syndrome, NATIVE[mode])
                    np.testing.assert_array_equal(policy[mode].candidate, expected)
                    audits[mode] += 1
                got = policy[mode]
                if got.work["first_depth"] != base.work["first_depth"]:
                    raise AssertionError("native policies diverged before the first hit")
                if got.work["updates"] < base.work["updates"]:
                    raise AssertionError("native extra work became negative")
                if got.work["first_depth"] >= 0 and got.work["prefix"] != base.work["prefix"]:
                    raise AssertionError("native policies report different first-hit work")
                cap = NATIVE[mode][2]
                if cap >= 0 and got.work["updates"] - base.work["updates"] > cap * edge_count:
                    raise AssertionError("edge budget exceeded")
            return policy

        interesting = Counter()
        for row in read_rows(shard.with_name(f"{shard.stem}.rows.jsonl.gz")):
            key = row["syndrome"]
            true_class = key_from_bits(np.frombuffer(bytes.fromhex(row["true_class"]), dtype=np.uint8))
            outcomes = evaluate(key)
            baseline = outcomes["native_1"]
            alt = outcomes["native_2"]
            checks = {}
            for name, hit in outcomes.items():
                checks[name] = dict(correct=hit.logical_class == true_class, valid=hit.logical_class is not None,
                                    changed=not np.array_equal(hit.candidate, baseline.candidate),
                                    weight=int(hit.candidate.sum()), **hit.work)
            canonical = {"canonical_1": dict(correct=row["correct"], updates=row["prefix"])}
            for name, mode in CANONICAL.items():
                work, candidate = chosen(mode, row)
                replace = candidate is not None and candidate[0] < row["weight"]
                canonical[name] = dict(correct=candidate[2] if replace else row["correct"], updates=row["prefix"] + work)
            output_row = dict(case=row["case"], syndrome=key, error=row["error"], true_class=true_class,
                              old_depth=row["depth"], gap=row["gap"], gap_lower=row["gap_lower"],
                              gap_upper=row["gap_upper"], edges=edge_count, **checks, **canonical)
            for issue, condition in (
                ("duplicate", alt.work["duplicates"] > 0),
                ("wrong_root_skip", alt.work["root_skip_conflict"] > 0),
                ("changed_class", alt.logical_class != baseline.logical_class),
                ("invalid_retained", alt.logical_class is None and alt.work["hits"] > 0),
            ):
                if condition and interesting[issue] == 0:
                    syndrome = unpack(key, len(check))
                    candidate, _, detail = observed.decode(syndrome, NATIVE["native_2"], record=True)
                    np.testing.assert_array_equal(candidate, alt.candidate)
                    output_row.setdefault("traces", {})[issue] = detail
                    interesting[issue] += 1
            stream.write(json.dumps(output_row, separators=(",", ":"), allow_nan=False) + "\n")
            count += 1
    if count != meta["shots"]:
        raise AssertionError("paired replay lost shots")
    temp.replace(output)
    manifest = dict(dataset=dataset, code=meta["code"], p=rate, cohort=meta["cohort"],
                    shots=count, differential=sum(audits.values()), upstream=UPSTREAM,
                    scope=dict(zip(("rounds","width","initial","branch"), PRESETS, strict=True)))
    output.with_suffix(".manifest.json").write_text(json.dumps(manifest) + "\n")
    print(dataset, meta["code"], rate, meta["cohort"], count, sum(audits.values()), flush=True)


def replay_code(args, code_id):
    code, _ = load_study_code(code_id, args.survey)
    for name in ("shards", "holdout"):
        paths = sorted((args.input / name).glob(f"{code_id}-*.json"))
        for path in paths:
            meta = json.loads(path.read_text())
            if meta["code"] == code_id:
                decode_shard(name, meta, args, code, path)


def summarize(directory):
    methods = (*NATIVE, "canonical_1", *CANONICAL)
    groups = {}
    for path in sorted(directory.glob("*.jsonl.manifest.json")):
        info = json.loads(path.read_text())
        raw = path.with_name(path.name.replace(".manifest.json", ".gz"))
        dataset, cohort, code, rate = (info[k] for k in ("dataset", "cohort", "code", "p"))
        for row in read_rows(raw):
            depth = str(row["native_1"]["first_depth"])
            keys = [
                (dataset, cohort, "all", "all", "all"),
                (dataset, cohort, code, "all", "all"),
                (dataset, cohort, code, rate, "all"),
                (dataset, cohort, "all", "all", depth),
                (dataset, cohort, code, "all", depth),
            ]
            if code not in {"color", "surface"}:
                keys.extend(((dataset, cohort, "ldpc", "all", "all"), (dataset, cohort, "ldpc", "all", depth)))
            for key in keys:
                stats = groups.setdefault(key, {m: Counter() for m in methods})
                for m, acc in stats.items():
                    x = row[m]
                    base = row["native_1" if m in NATIVE else "canonical_1"]
                    compare = row["native_2"] if m in NATIVE else row["canonical_frontier"]
                    acc.update(n=1, correct=int(x["correct"]), work=x["updates"], base=base["updates"],
                               rescue=int(x["correct"] and not base["correct"]),
                               regress=int(base["correct"] and not x["correct"]),
                               vs_quota_rescue=int(x["correct"] and not compare["correct"]),
                               vs_quota_regress=int(compare["correct"] and not x["correct"]),
                               active=int(x["updates"] > base["updates"]),
                               distinct_2=int(x.get("unique", 0) >= 2),
                               reached_2=int(x.get("hits", 0) >= 2),
                               duplicate_shots=int(x.get("duplicates", 0) > 0),
                               repeat_pins=int(x.get("repeated_pins", 0) > 0),
                               skip_conflict=x.get("root_skip_conflict", 0),
                               invalid_retained=int(x.get("hits", 0) > 0 and not x.get("valid", True)))
    with (directory / "comparison.csv").open("w", newline="") as stream:
        columns = ("dataset", "cohort", "code", "p", "native_first_depth", "policy", "gain_pp", "extra_pct",
                   "ler_pct", "discordance_p", *next(iter(groups.values()))["native_1"].keys())
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        for (dataset, cohort, code, rate, depth), modes in groups.items():
            for m, a in modes.items():
                writer.writerow(dict(dataset=dataset, cohort=cohort, code=code, p=rate, native_first_depth=depth,
                                     policy=m, gain_pp=100*(a["rescue"]-a["regress"])/a["n"],
                                     extra_pct=100*(a["work"]-a["base"])/a["base"] if a["base"] else 0.,
                                     ler_pct=100*(a["n"]-a["correct"])/a["n"],
                                     discordance_p=binomtest(a["rescue"],a["rescue"]+a["regress"]).pvalue
                                     if a["rescue"]+a["regress"] else 1., **a))


def exact_small(args):
    """Integrate the released search over all errors on Steane and surface."""
    results = []
    for code_id in ("color", "surface"):
        code, _ = load_study_code(code_id, args.survey)
        h, z = code.hz, code.logical_z
        positions = np.arange(code.n, dtype=np.uint32)
        errors = ((np.arange(1 << code.n, dtype=np.uint32)[:, None] >> positions) & 1).astype(np.uint8)
        s_powers = 1 << np.arange(len(h), dtype=np.uint32)
        class_powers = 1 << np.arange(code.k, dtype=np.uint32)
        sid = ((errors @ h.T) & 1) @ s_powers
        lid = ((errors @ z.T) & 1) @ class_powers
        stride = code.n + 1
        classes = 1 << code.k
        packed = (sid * classes + lid) * stride + errors.sum(axis=1).astype(np.int64)
        bins = np.bincount(packed, minlength=(1 << len(h))*classes*stride).reshape(-1, classes, stride)
        support = np.flatnonzero(bins.any(axis=(1, 2)))
        for p in (.04, .06, .09):
            a, b = Fraction(str(p)).as_integer_ratio()
            denom = b**code.n
            likelihood = np.array([a**w*(b-a)**(code.n-w) for w in range(stride)], dtype=object)
            mass = bins @ likelihood
            if sum(mass.flat) != denom:
                raise AssertionError("exact logical-class weights did not normalize")
            all_stats = {mode: Counter() for mode in NATIVE}
            with Adapter(args.libraries / "observed.so", h, p) as decoder:
                for j in support:
                    s = ((j & s_powers) != 0).astype(np.uint8)
                    for mode, param in NATIVE.items():
                        c, work, _ = decoder.decode(s, param)
                        stats = all_stats[mode]
                        prob = sum(mass[j])
                        if np.array_equal((h @ c) & 1, s):
                            label = int(((z @ c) & 1) @ class_powers)
                            stats["success"] += mass[j, label]
                        elif work["hits"] > 0:
                            stats["invalid"] += prob
                        stats["work"] += prob*work["updates"]
                        stats["duplicate"] += prob*int(work["duplicates"] > 0)
            baseline = all_stats["native_1"]
            for mode, stats in all_stats.items():
                results.append(dict(code=code_id, p=p, policy=mode, syndromes=len(support),
                                    ler_pct=100*(denom-stats["success"])/denom,
                                    gain_pp=100*(stats["success"]-baseline["success"])/denom,
                                    extra_pct=100*(stats["work"]-baseline["work"])/baseline["work"],
                                    invalid_hit_pct=100*stats["invalid"]/denom,
                                    duplicate_pct=100*stats["duplicate"]/denom))
    with (args.out / "exact-small.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)


def root_skip_audit(args):
    """Isolate the released root-bit bookkeeping from the quota trigger."""
    manifests = [(p, json.loads(p.read_text())) for p in sorted(args.out.glob("*.jsonl.manifest.json"))]
    by_code = {}
    for path, info in manifests:
        by_code.setdefault(info["code"], []).append((path, info))
    totals = {}
    details = args.out / "root-skip-changed-cases.jsonl.gz"
    with gzip.open(details, "wt", compresslevel=3) as stream:
        for code_id, entries in by_code.items():
            code, _ = load_study_code(code_id, args.survey)
            h = code.hz
            for path, info in entries:
                data = path.with_name(path.name.replace(".manifest.json", ".gz"))
                if info["cohort"] != "iid":
                    continue
                with Adapter(args.libraries / "root_skip_fixed.so", h, info["p"]) as fixed:
                    @lru_cache(maxsize=256)
                    def replay(key):
                        syndrome = unpack(key, len(h))
                        c, facts, _ = fixed.decode(syndrome, NATIVE["native_2"])
                        label = key_from_bits((code.logical_z @ c) & 1) if np.array_equal((h @ c) & 1, syndrome) else None
                        return label, facts

                    for r in read_rows(data):
                        orig, base = r["native_2"], r["native_1"]
                        conflict = bool(orig["root_skip_conflict"])
                        correct = orig["correct"]
                        work, doubles, issues = (orig[k] for k in ("updates", "duplicates", "repeated_pins"))
                        hits, unique = orig["hits"] >= 2, orig["unique"] >= 2
                        if conflict:
                            label, facts = replay(r["syndrome"])
                            correct = label == r["true_class"]
                            work, doubles, issues = (facts[k] for k in ("updates", "duplicates", "repeated_pins"))
                            hits, unique = facts["hits"] >= 2, facts["unique"] >= 2
                            if code_id not in {"color","surface"} and doubles:
                                raise AssertionError("corrected root still rediscovered its first candidate")
                            stream.write(json.dumps(dict(dataset=info["dataset"], code=code_id, p=info["p"],
                                                        case=r["case"], syndrome=r["syndrome"],
                                                        original=orig, fixed=dict(correct=correct, **facts))) + "\n")
                        groups = [(info["dataset"],code_id), (info["dataset"],"all")]
                        if code_id not in {"color","surface"}:
                            groups.append((info["dataset"], "larger"))
                        for key in groups:
                            a = totals.setdefault(key, Counter())
                            a.update(n=1, replays=int(conflict), rescue=int(correct and not base["correct"]),
                                     regress=int(base["correct"] and not correct),
                                     vs_original_rescue=int(correct and not orig["correct"]),
                                     vs_original_regress=int(orig["correct"] and not correct),
                                     work=work, base_work=base["updates"], original_work=orig["updates"],
                                     duplicate=int(doubles>0), repeated_pin=int(issues>0),
                                     quota_hit=int(hits), distinct_hit=int(unique))
    with (args.out / "root-skip-sensitivity.csv").open("w", newline="") as stream:
        keys = list(next(iter(totals.values())).keys())
        writer = csv.DictWriter(stream, fieldnames=("dataset","code","gain_pp","extra_pct",*keys))
        writer.writeheader()
        for (dataset, code), a in totals.items():
            writer.writerow(dict(dataset=dataset,code=code,gain_pp=100*(a["rescue"]-a["regress"])/a["n"],
                                 extra_pct=100*(a["work"]-a["base_work"])/a["base_work"], **a))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--libraries", type=Path, required=True)
    parser.add_argument("--survey", type=Path, default=ROOT / ".git/degeneracy-runtime/survey")
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--audit", type=int, default=12)
    parser.add_argument("--code", nargs="+", choices=(*DEFAULT_CODES, "4d-toric-l3"),
                        default=("lp-tanner","b1","bb72","4d-toric-l3","hgp225","surface","4d-toric",
                                 "gross","a5","bb108","color"))
    parser.add_argument("--summarize", action="store_true")
    parser.add_argument("--exact-small", action="store_true")
    parser.add_argument("--root-skip-audit", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    if args.root_skip_audit:
        root_skip_audit(args)
        return
    if args.exact_small:
        exact_small(args)
        return
    if args.summarize:
        summarize(args.out)
        return
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(replay_code, (args for _ in args.code), args.code))
    summarize(args.out)


if __name__ == "__main__":
    main()
