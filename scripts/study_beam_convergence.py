"""Paired first-convergence and budgeted second-solution tests for survey Beam."""
from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass, replace
from functools import lru_cache
import gzip
import json
from pathlib import Path
import time
from types import SimpleNamespace
from unittest.mock import patch

from numba import njit
import numpy as np

from bp_registry.canonical import fair_legs
from bp_registry.canonical.budgets import WorkVector
from bp_registry.canonical.compiled import _candidate_matches, _flooding_sweep_into
from bp_registry.canonical.fair_legs import BPSegment, FairLegConfig, FairLegController

from adversarial_errors.codes import four_dimensional_toric_code
from run_degeneracy_channel import DEFAULT_CODES, ROOT, key_from_bits, load_code, rand_stream, sample_iid, survey_identity

BUDGETS = (4, 8, 16)
POLICIES = ("finish_round", "second_frontier", "round-4", "round-8", "round-16",
            "frontier-4", "frontier-8", "frontier-16",
            "sibling-4", "sibling-8", "sibling-16", "root-4", "root-8", "root-16")
ARCHIVE_NODES = {.04: 20, .06: 36, .09: 60}
DISTANCES = {"bb72": 6, "gross": 12, "4d-toric": 4, "4d-toric-l3": 9, "lp-tanner": 20}
SURVEY_COMMIT = "0ab0db56a0f4ee3e310241a71ec5b259fe1027f1"


@njit(cache=True)
def _sweeps(ptr, variables, prior, syndrome, v2c, post, count, record, limit):
    old, c2v, fresh = np.empty_like(v2c), np.empty_like(v2c), np.empty_like(v2c)
    summed = np.zeros_like(post)
    history = np.empty((count if record else 0, len(post)))
    candidate = (post < 0).astype(np.uint8)
    valid = False
    completed = 0
    if len(variables) == 0:
        return candidate, post, post.copy(), v2c, completed, _candidate_matches(ptr, variables, candidate, syndrome), history
    for i in range(count):
        _flooding_sweep_into(ptr, variables, len(post), v2c, syndrome, prior, limit, 1,
                             old, c2v, post, candidate, fresh, True)
        v2c, fresh = fresh, v2c
        summed += post
        completed += 1
        if record:
            history[i] = post
        valid = _candidate_matches(ptr, variables, candidate, syndrome)
        if valid:
            break
    return candidate, post, summed, v2c, completed, valid, history[:completed]


class EdgeCount:
    @staticmethod
    def from_check_matrix(matrix):
        # The canonical traversal needs only the edge count for its work cap.
        return SimpleNamespace(edge_count=int(np.count_nonzero(matrix)))


@dataclass(frozen=True, slots=True)
class RecordedSegment(BPSegment):
    history: np.ndarray
    active_edges: int

    @property
    def next_variable(self):
        return self.unmasked[int(np.argmin(np.abs(self.sum_llr)))] if self.unmasked else None


class RecordedBeam(FairLegController):
    """Use the canonical Beam traversal with the canonical compiled v1 BP update."""
    def __init__(self, checks, p, config):
        if config.v2c_gamma != 1.0:
            raise ValueError("compiled replay requires fresh V2C messages at every sweep")
        super().__init__(checks, np.zeros(len(checks), dtype=np.uint8), error_rate=p, config=config)
        self.rows, self.columns = np.nonzero(self.h)
        self.geometry = lru_cache(maxsize=256)(self._geometry)
        self.record = False

    def reset(self, target, *, record=False):
        self.s = np.asarray(target, dtype=np.uint8)
        self._initial = None
        self.record = record

    def run_beam(self, initial):
        # This single-threaded replay already owns the validated binary graph.
        # Avoid constructing and sorting the same edge table just to count it.
        with patch.object(fair_legs, "EdgeTable", EdgeCount):
            return super().run_beam(initial)

    def _geometry(self, positions):
        active = np.ones(self.h.shape[1], dtype=bool)
        active[list(positions)] = False
        indices = np.flatnonzero(active[self.columns])
        unmasked = tuple(np.flatnonzero(active).tolist())
        variables = (np.cumsum(active) - 1)[self.columns[indices]]
        ptr = np.r_[0, np.cumsum(np.bincount(self.rows[indices], minlength=len(self.h)))]
        return unmasked, indices, ptr, variables

    def _valid(self, candidate):
        _, _, ptr, variables = self.geometry(())
        return bool(_candidate_matches(ptr, variables, candidate, self.s))

    def _bp_segment(self, *, fixed, iterations, stage_id, warm_messages=None,
                    start_posterior=None, relay_gamma=None):
        if relay_gamma is not None:
            raise ValueError("compiled replay handles Beam only")
        unmasked, active, ptr, variables = self.geometry(tuple(q for q, _ in fixed))
        target = self.s.copy()
        for q, bit in fixed:
            if bit:
                target ^= self.h[:, q]
        messages = (np.full(len(active), self.channel_prior) if warm_messages is None
                    else warm_messages[active])
        post = (np.full(len(unmasked), self.channel_prior) if start_posterior is None
                else start_posterior[list(unmasked)])
        local, post, summed, values, steps, valid, history = _sweeps(
            ptr, variables, self.channel_prior, target, messages, post,
            iterations, self.record, self.kernel.profile.saturation,
        )
        candidate = np.zeros(self.h.shape[1], dtype=np.uint8)
        candidate[list(unmasked)] = local
        for q, bit in fixed:
            candidate[q] = bit
        v2c = np.full(len(self.columns), self.channel_prior)
        v2c[active] = values
        edges = len(active)
        work = WorkVector(check_to_variable_updates=steps * edges, variable_to_check_updates=steps * edges,
                          belief_assemblies=steps * len(unmasked), candidate_constructions=steps,
                          convergence_checks=steps, candidate_checks=steps * len(unmasked),
                          original_checks=steps, bp_calls=int(steps > 0))
        return RecordedSegment(candidate, post, summed, v2c, unmasked, fixed, steps, valid,
                               work, stage_id, history, edges)

    def continuation(self, target, parent, limit):
        """Resume a failed segment or begin an unvisited sibling from the split."""
        segment, fixed = target
        if segment is not None and segment.converged:
            return None
        state = segment if segment is not None else parent
        _, active, _, _ = self.geometry(tuple(q for q, _ in fixed))
        count = limit // len(active) if len(active) else 1
        if count == 0:
            return None
        return self._bp_segment(fixed=fixed, iterations=count, stage_id=f"extra-{state.stage_id}",
                                warm_messages=state.edge_messages, start_posterior=self._lift_posterior(state))


def load_study_code(name, survey):
    if name == "4d-toric-l3":
        return four_dimensional_toric_code(3), {}
    return load_code(name, survey)


def config_for(checks):
    return FairLegConfig(initial_iterations=10, extra_iterations_per_unit=5, max_extra_units=10,
                         max_extra_c2v_updates=int(np.count_nonzero(checks)) * 50, beam_width=2,
                         beam_rounds=3, solution_limit=11, v2c_gamma=1.0)


def updates(segment):
    return segment.work.check_to_variable_updates


def label(logicals, e):
    return bytes((logicals @ e) & 1)


def path_string(fixed):
    return ";".join(f"{q}={v}" for q, v in fixed)


def allowed(fixed, e):
    return all(e[q] == bit for q, bit in fixed)


def compact_trace(s, pair, *, full=False):
    trace = dict(id=s.stage_id, pins=s.fixed, sweeps=s.iterations, converged=s.converged,
                 updates=updates(s), next_pin=s.next_variable, weight=int(s.candidate.sum()),
                 candidate=key_from_bits(s.candidate), score=s.reliability_score)
    if pair is not None:
        a, b = pair
        admits = [bool(allowed(s.fixed, e)) for e in pair]
        diff = b[list(s.unmasked)].astype(np.float64) - a[list(s.unmasked)]
        trace["admits"] = admits
        trace["factorized_llr_log_odds_first_over_second"] = float(s.posterior @ diff) if all(admits) else None
        if full and all(admits):
            trace["factorized_log_odds_by_sweep"] = (s.history @ diff).tolist()
        if full:
            pivot = np.flatnonzero((a ^ b)[list(s.unmasked)])
            trace["pair_diff_unmasked"] = [s.unmasked[i] for i in pivot]
            trace["pair_diff_llrs_by_sweep"] = s.history[:, pivot].tolist()
    if full:
        trace["unmasked"] = s.unmasked
        trace["llr_by_sweep"] = np.round(s.history, 10).tolist()
    return trace


@dataclass(frozen=True, slots=True)
class Search:
    proposal: RecordedSegment | None = None
    extra: int = 0


def take_first(alternates, incumbent, cap=None):
    work = 0
    for candidate in alternates:
        sweep_work = candidate.active_edges
        if cap is not None and work + updates(candidate) > cap:
            return Search(None, work + (cap - work) // sweep_work * sweep_work)
        work += updates(candidate)
        if candidate.converged and np.any(candidate.candidate != incumbent.candidate):
            return Search(candidate, work)
    return Search(None, work)


def continuation_at(segment, base_edges, cap):
    if segment is None:
        return Search()
    allowed_sweeps = cap * base_edges // segment.active_edges if segment.active_edges else 1
    extra = min(allowed_sweeps, segment.iterations) * segment.active_edges
    if segment.converged and segment.iterations <= allowed_sweeps:
        return Search(segment, extra)
    return Search(None, extra)


def measure(controller):
    initial = controller.initial_bp()
    tape = controller.run_beam(initial)
    legs = [u.segment for u in tape.units if u.segment is not None]
    first = initial if initial.converged else next((s for s in legs if s.converged), None)
    result = dict.fromkeys(POLICIES, Search())
    if first is None or first is initial:
        return first, updates(initial) + sum(map(updates, legs)), result, tape, {}
    cut = next(i for i, leg in enumerate(legs, 1) if leg is first)
    before = legs[:cut]
    later = legs[cut:]
    depth = len(first.fixed)
    same_round = [s for s in later if len(s.fixed) == depth]
    parents = {s.stage_id: s for s in [initial, *before]}
    parent = parents[tape.units[cut - 1].parent_id]
    pin, value = next(pair for pair in first.fixed if pair not in parent.fixed)
    root_q, root_value = next(pair for pair in first.fixed if pair[0] == initial.next_variable)
    sibling_pins = tuple(sorted((*parent.fixed, (pin, 1 - value))))
    opposite_pins = ((root_q, 1 - root_value),)
    prefix = {s.fixed: s for s in before}
    modified = {}
    base_edges = len(controller.columns)
    for kind, pins, ancestor in (("sibling", sibling_pins, parent), ("root", opposite_pins, initial)):
        if depth == 1 and kind == "root":
            modified[kind] = modified["sibling"]
        else:
            modified[kind] = controller.continuation((prefix.get(pins), pins), ancestor, BUDGETS[-1] * base_edges)
    for cap in BUDGETS:
        result[f"round-{cap}"] = take_first(same_round, first, cap * base_edges)
        result[f"frontier-{cap}"] = take_first(later, first, cap * base_edges)
        for kind, segment in modified.items():
            result[f"{kind}-{cap}"] = continuation_at(segment, base_edges, cap)
    result["finish_round"] = take_first(same_round, first)
    result["second_frontier"] = take_first(later, first)
    return first, updates(initial) + sum(map(updates, before)), result, tape, modified


def resume_middle_split(controller, tape, first):
    """Test the other depth-two branch when the first match is at depth three."""
    if len(first.fixed) != 3:
        raise ValueError("the intermediate split is defined for a depth-three match")
    units = {}
    prefix = {tape.initial.fixed: tape.initial}
    for unit in tape.units:
        if unit.segment is None:
            continue
        units[unit.unit_id] = unit
        prefix[unit.segment.fixed] = unit.segment
        if unit.segment is first:
            break
    winning_middle = units[units[first.stage_id].parent_id]
    root_child = units[winning_middle.parent_id].segment
    q, value = next(pair for pair in winning_middle.segment.fixed if pair not in root_child.fixed)
    other = tuple(sorted((*root_child.fixed, (q, 1 - value))))
    return controller.continuation((prefix.get(other), other), root_child,
                                   BUDGETS[-1] * len(controller.columns))


def bits(s):
    return np.frombuffer(s.encode("ascii"), dtype=np.uint8) - 48


def classify_gap(row):
    if row["weight_gap_upper"] == row["weight_gap_lower"] == "0":
        return "exact_tie"
    if int(row["weight_gap_lower"] or 0) > 0:
        return "exact_positive" if row["gap_exact"].lower() == "true" else "bounded_positive"
    return "unresolved"


def cases(args, code):
    if args.cohort == "iid":
        rng, signature = rand_stream(args.seed, args.code, "x_bsc", f"{args.p:.4f}", "beam_convergence_iid")
        yield from ((i, e, None, "unmeasured", None, None, signature, i < args.trace_iid)
                    for i, e in enumerate(sample_iid(rng, code.n, args.p, "x_bsc", args.shots)))
        return
    base = ROOT / "results/degeneracy-resolution"
    if args.cohort == "archive":
        source = base / f"population/{args.code}-x_bsc/{args.code}/x_bsc/{ARCHIVE_NODES[args.p]:03d}.csv.gz"
        with gzip.open(source, "rt", newline="") as handle:
            for row in csv.DictReader(handle):
                if row["cohort"] != "iid":
                    continue
                error = bits(row["error"])
                canonical_label = np.r_[np.zeros(code.k, dtype=np.uint8), (code.logical_z @ error) & 1]
                if key_from_bits(canonical_label) != row["logical_label"]:
                    raise AssertionError("archived logical labels changed")
                pair = tuple(bits(row[key]) for key in ("best_error", "second_error")) if row["second_error"] else None
                yield (row["sample"], error, pair, classify_gap(row),
                       row["weight_gap_lower"], row["weight_gap_upper"], str(source.relative_to(ROOT)), False)
        return
    if args.p != .06:
        raise ValueError("certified trajectory bank uses p=.06")
    source = base / f"trajectories/{args.code}-x_bsc/cases.jsonl.gz"
    with gzip.open(source, "rt") as handle:
        for line in handle:
            row = json.loads(line)
            pair = tuple(np.asarray(row[k], dtype=np.uint8) for k in ("first", "second"))
            yield (row["index"], np.asarray(row["error"], dtype=np.uint8),
                   pair, "exact_tie", 0, 0, str(source.relative_to(ROOT)), True)


def audit_reference(controller, target, first, tape, modified):
    """Bit-exact differential against the pinned scalar controller."""
    scalar = FairLegController(controller.h, target, error_rate=controller.error_rate, config=controller.config)
    scalar_run = scalar.run_beam(scalar.initial_bp())
    compare_segments(controller, tape.initial, scalar_run.initial)
    if [(x.parent_id, x.status, x.work) for x in tape.units] != [
        (x.parent_id, x.status, x.work) for x in scalar_run.units
    ] or tape.selected_stage_id != scalar_run.selected_stage_id:
        raise AssertionError("canonical Beam traversal differs")
    for fast, ref in zip(tape.units, scalar_run.units, strict=True):
        compare_segments(controller, fast.segment, ref.segment)
    scalar.config = replace(scalar.config, solution_limit=1)
    ordinary = scalar.run_beam(scalar.initial_bp())
    if ordinary.selected_stage_id != (first.stage_id if first is not None else None):
        raise AssertionError("first-hit extraction differs from canonical solution_limit=1")
    segments = {s.stage_id: s for s in (scalar_run.initial, *(u.segment for u in scalar_run.units))}
    for s in (modified or {}).values():
        if s is None:
            continue
        state = segments[s.stage_id.removeprefix("extra-")]
        continued = scalar._bp_segment(fixed=s.fixed, iterations=s.iterations, stage_id=s.stage_id,
                                       warm_messages=state.edge_messages, start_posterior=scalar._lift_posterior(state))
        compare_segments(controller, s, continued)


def compare_segments(controller, fast, ref):
    if (fast.fixed, fast.unmasked, fast.iterations, fast.converged, fast.work, fast.next_variable) != (
        ref.fixed, ref.unmasked, ref.iterations, ref.converged, ref.work, ref.next_variable
    ):
        raise AssertionError(f"segment metadata differs on {fast.stage_id}")
    for name in ("candidate", "posterior", "sum_llr"):
        np.testing.assert_array_equal(getattr(fast, name), getattr(ref, name), err_msg=f"{fast.stage_id} {name}")
    positions = {(r, q): value for r, q, value in ref.edge_messages}
    for r, q, value in zip(controller.rows, controller.columns, fast.edge_messages, strict=True):
        if (r, q) in positions and positions[r, q] != value:
            raise AssertionError(f"edge state differs on {fast.stage_id}")


def run(args):
    start = time.monotonic()
    identity = survey_identity(args.survey)
    if identity["survey_checkout_revision"] != SURVEY_COMMIT:
        raise ValueError("use the pinned survey kernel checkout")
    code, artifact = load_study_code(args.code, args.survey)
    logicals = code.logical_z
    controller = RecordedBeam(code.hz, args.p, config_for(code.hz))
    args.out.mkdir(parents=True, exist_ok=True)
    shard = args.out / f"{args.code}-{args.p:.2f}-{args.cohort}"
    count, audits = 0, 0
    trace_written = 0
    with gzip.open(shard.with_suffix(shard.suffix + ".rows.jsonl.gz.tmp"), "wt", compresslevel=3) as shots, \
            gzip.open(shard.with_suffix(shard.suffix + ".traces.jsonl.gz.tmp"), "wt", compresslevel=2) as traces:
        for case, error, pair, gap, lo, hi, source, full in cases(args, code):
            target = (code.hz @ error) & 1
            actual = label(logicals, error)
            controller.reset(target, record=full)
            first, baseline_work, result, tape, modified = measure(controller)
            count += 1
            if audits < args.audit and (len(tape.units) > 0 or (args.cohort == "iid" and count == 1)):
                audit_reference(controller, target, first, tape, modified)
                audits += 1
            first_label = None if first is None else label(logicals, first.candidate)
            w = None if first is None else int(first.candidate.sum())
            found = {}
            for mode, search in result.items():
                s = search.proposal
                if search.extra == 0 and s is None:
                    continue
                alternative = None
                if s is not None:
                    other = label(logicals, s.candidate)
                    weight = int(s.candidate.sum())
                    alternative = [weight, bool(other == first_label), bool(other == actual), s.stage_id]
                found[mode] = [search.extra, alternative]
            row = dict(case=case, syndrome=key_from_bits(target), true_class=actual.hex(),
                       error=key_from_bits(error), depth=None if first is None else len(first.fixed),
                       weight=w, correct=first_label == actual, prefix=baseline_work,
                       first_pins=None if first is None else path_string(first.fixed),
                       first_id=None if first is None else first.stage_id, edge_count=len(controller.columns),
                       gap=gap, gap_lower=lo, gap_upper=hi, source=source, policies=found)
            if pair is not None:
                if any(not np.array_equal((code.hz @ e) & 1, target) for e in pair) or label(logicals, pair[0]) != label(logicals, pair[1]):
                    raise AssertionError("archived leading witnesses lack the original syndrome and class")
                row["witness_log_odds"] = float((int(pair[1].sum()) - int(pair[0].sum())) * controller.channel_prior)
                row["witness_admits_first"] = None if first is None else [bool(allowed(first.fixed, e)) for e in pair]
                row["witness_class_is_first"] = first_label == label(logicals, pair[0])
            print(json.dumps(row, separators=(",", ":")), file=shots)
            has_pair = any(value[1] is not None for value in found.values())
            if full or pair is not None or (has_pair and trace_written < args.trace_success):
                if pair is None and has_pair:
                    alternate = next(x.proposal for x in result.values() if x.proposal is not None)
                    pair = (first.candidate, alternate.candidate)
                details = {"case": case, "syndrome": row["syndrome"], "gap": gap,
                           "witnesses": None if pair is None else [key_from_bits(e) for e in pair],
                           "witness_kind": "archive" if "witness_log_odds" in row else "decoder_pair",
                           "initial": compact_trace(tape.initial, pair, full=full),
                           "baseline_stage": row["first_id"],
                           "branches": [{**compact_trace(u.segment, pair, full=full), "parent": u.parent_id,
                                         "status": u.status} for u in tape.units if u.segment is not None],
                           "continuations": {mode: compact_trace(s, pair, full=full)
                                             for mode, s in modified.items() if s is not None}}
                print(json.dumps(details, separators=(",", ":")), file=traces)
                trace_written += 1
    for extension in ("rows", "traces"):
        path = Path(f"{shard}.{extension}.jsonl.gz")
        Path(f"{path}.tmp").replace(path)
    metadata = dict(code=args.code, parameters=[code.n, code.k, code.metadata.get("distance", DISTANCES.get(args.code))],
                    matrix_sha256=code.matrix_hash, artifact=artifact, p=args.p, cohort=args.cohort,
                    seed=args.seed, shots=count, differential_audits=audits, trace_rows=trace_written,
                    kernel=identity, config=controller.config.as_evidence(), budgets=list(BUDGETS),
                    elapsed_seconds=time.monotonic() - start)
    Path(f"{shard}.json").write_text(json.dumps(metadata, indent=2) + "\n")
    print(json.dumps(metadata), flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--survey", type=Path, default=ROOT / ".git/degeneracy-runtime/survey")
    ap.add_argument("--code", choices=(*DEFAULT_CODES, "4d-toric-l3"), required=True)
    ap.add_argument("--p", type=float, required=True)
    ap.add_argument("--cohort", choices=("iid", "archive", "tie"), default="iid")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--seed", type=int, default=26112624)
    ap.add_argument("--shots", type=int, default=2048)
    ap.add_argument("--trace-iid", type=int, default=2)
    ap.add_argument("--trace-success", type=int, default=64)
    ap.add_argument("--audit", type=int, default=0)
    run(ap.parse_args())


if __name__ == "__main__":
    main()
