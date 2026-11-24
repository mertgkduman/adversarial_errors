"""Postprocess canonical decoder attempts with physical and tilted probabilities."""

from __future__ import annotations

from collections import defaultdict
import gzip
import io
import json
import math
from pathlib import Path

import numpy as np
from bp_registry.canonical.prior_tilt import PriorTiltSpec
from bp_registry.quaternary.kernel import ScalarLlrBp4Kernel
from bp_registry.quaternary.problems import QuaternaryOriginalProblem

from .algebra import gf2_nullspace
from .degeneracy_paths import AscedPaths, BeamPaths, PriorTiltPaths
from .models import CSSCode


def _span(basis):
    values = np.zeros((1, basis.shape[1]), dtype=np.uint8)
    for row in basis:
        values = np.concatenate((values, values ^ row))
    return values


def _codeword_offsets(code, channel, limit=65536):
    x_null = gf2_nullspace(code.hz)
    z_null = gf2_nullspace(code.hx)
    basis = x_null if channel == "x_bsc" else np.concatenate((x_null, z_null << 1))
    if (1 << len(basis)) > limit:
        return None
    return _span(basis)


def _error_id(error):
    return "".join(map(str, error.tolist()))


def _class_mask(code, candidates, error):
    x, z = (candidates ^ error) & 1, (candidates ^ error) >> 1
    mismatches_x = (x @ code.logical_z.T) & 1
    mismatches_z = (z @ code.logical_x.T) & 1
    return ~(np.any(mismatches_x, axis=1) | np.any(mismatches_z, axis=1))


def _logsum(scores):
    return float(np.logaddexp.reduce(scores)) if len(scores) else None


def _leaders(candidates, scores, mask, class_mask):
    selected = np.flatnonzero(mask)
    if not len(selected):
        return {"leader": None, "runner_up": None, "top_probability": None,
                "runner_up_probability": None, "gap": None, "true_class_mass": None,
                "leading_tie_count": 0, "active_representatives": 0}
    ranking = selected[np.argsort(-scores[selected], kind="stable")]
    total = _logsum(scores[selected])
    lead = ranking[0]
    second = ranking[1] if len(ranking) > 1 else None
    true_total = _logsum(scores[selected[class_mask[selected]]])
    return {
        "leader": _error_id(candidates[lead]),
        "runner_up": None if second is None else _error_id(candidates[second]),
        "top_probability": math.exp(float(scores[lead])-total),
        "runner_up_probability": None if second is None else math.exp(float(scores[second])-total),
        "gap": None if second is None else float(scores[lead]-scores[second]),
        "true_class_mass": 0. if true_total is None else math.exp(true_total-total),
        "leading_tie_count": int(np.count_nonzero(np.isclose(scores[selected], scores[lead], rtol=0, atol=1e-12))),
        "active_representatives": len(selected),
    }


def _event_mask(candidates, method, sector, event):
    mask = np.ones(len(candidates), dtype=bool)
    if method == "beam":
        bit_values = candidates & 1 if sector == "x" else candidates >> 1
        for index, bit in event["fixed"]:
            mask &= bit_values[:, index] == bit
    elif method == "asced":
        for constraint in event["constraints"]:
            values = candidates[:, constraint["support"]]
            bits = values >> 1 if constraint["role"].lower() == "x" else values & 1
            mask &= (bits.sum(axis=1) & 1) == constraint["bit"]
    return mask


def event_posteriors(candidates, truth, code, channel, p, method, sector, event):
    """Calculate exact finite-support normalizers for one controller event."""
    cost = math.log((1-p)/(p if channel == "x_bsc" else p/3))
    original = -cost * np.count_nonzero(candidates, axis=1)
    class_mask = _class_mask(code, candidates, truth)
    full = np.ones(len(candidates), dtype=bool)
    mask = _event_mask(candidates, method, sector, event)
    base = _leaders(candidates, original, full, class_mask)
    active_mass = _logsum(original[mask])
    retained = 0. if active_mass is None else math.exp(active_mass-_logsum(original))
    tilted = original
    if method == "priortilt":
        bits = candidates & 1 if sector == "x" else candidates >> 1
        tilted = original - bits @ np.asarray(event["offsets"])
    condition = _leaders(candidates, tilted, mask, class_mask)
    class_base = _leaders(candidates, original, class_mask, class_mask)
    class_condition = _leaders(candidates, tilted, mask & class_mask, class_mask)
    leader_in_mask = mask & np.isclose(original, original.max(), rtol=0, atol=1e-12)
    if mask.any():
        new_max = float(tilted[mask].max())
        displaced = not np.any(leader_in_mask & np.isclose(tilted, new_max, rtol=0, atol=1e-12))
    else:
        displaced = None
    proposed = np.asarray(event["candidate"])
    if sector == "pauli":
        agrees = np.all(candidates == proposed, axis=1)
    else:
        bits = candidates & 1 if sector == "x" else candidates >> 1
        agrees = np.all(bits == proposed, axis=1)
    proposal_mass = _logsum(tilted[mask & agrees])
    return {"retained_original_mass": retained,
            "leader_changed": None if condition["leader"] is None else base["leader"] != condition["leader"],
            "all_original_leaders_displaced": displaced,
            "proposal_probability": None if not mask.any() else (
                0. if proposal_mass is None else math.exp(proposal_mass-_logsum(tilted[mask]))),
            **{f"original_{key}": value for key, value in base.items()},
            **{f"conditioned_{key}": value for key, value in condition.items()},
            **{f"original_planted_{key}": value for key, value in class_base.items()},
            **{f"conditioned_planted_{key}": value for key, value in class_condition.items()}}


def _default(value):
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(type(value).__name__)


def _write(path: Path, rows):
    with path.open("wb") as destination:
        with gzip.GzipFile(filename="", fileobj=destination, mode="wb", mtime=0) as compressed:
            with io.TextIOWrapper(compressed, encoding="utf-8") as handle:
                for row in rows:
                    handle.write(json.dumps(row, default=_default, allow_nan=False, sort_keys=True) + "\n")


def _pick_cases(errors, observed, cohorts, facts, outcomes, cap):
    """Interleave gap, exit status and cohort strata before taking a fixed cap."""
    groups = defaultdict(list)
    seen = set()
    for i, (error, s, cohort, gap) in enumerate(zip(errors, observed, cohorts, facts, strict=True)):
        failure = tuple(outcomes[m][0][i] in {"syndrome_failure", "logical_failure"}
                        for m in ("bp", "qbp"))
        group = ("iid" if cohort == "iid" else "challenge",
                 "zero" if gap["weight_gap"] == 0 else "positive",
                 "baseline_failure" if any(failure) else "baseline_success")
        identity = (group[0], s.tobytes(), error.tobytes())
        if identity not in seen:
            seen.add(identity)
            groups[group].append(i)
    ordered = sorted(groups, key=lambda x: (x[2] != "baseline_failure", x[1] != "zero", x[0] != "iid"))
    chosen = []
    for j in range(max(map(len, groups.values()), default=0)):
        for group in ordered:
            if j < len(groups[group]):
                chosen.append((groups[group][j], "/".join(group)))
                if len(chosen) == cap:
                    return chosen
    return chosen


def _outcome(code, syndrome, truth, correction):
    if correction is None:
        return "syndrome_failure"
    residual = correction ^ truth
    sx = ((correction >> 1) @ code.hx.T) & 1
    sz = ((correction & 1) @ code.hz.T) & 1
    if not np.array_equal(np.concatenate((sx, sz)), syndrome):
        return "syndrome_failure"
    if not np.any(residual):
        return "exact_representative"
    return "stabilizer_equivalent" if _class_mask(code, correction[None, :], truth)[0] else "logical_failure"


def _combine(parts, n):
    candidate = np.zeros(n, dtype=np.uint8)
    for sector, correction in parts:
        if correction is None:
            return None
        candidate ^= np.asarray(correction, dtype=np.uint8) << (1 if sector == "z" else 0)
    return candidate


def _candidate_support(oracle, code, channel, truth, syndrome, outcomes, index, calls):
    """Build a shared finite support from discovered original-valid classes."""
    seeds = [truth]
    seeds.extend(outcomes[method][2][index] for method in ("bp", "bp_tuned", "qbp", "qbp_tuned"))
    for results in calls.values():
        correction = _combine([(sector, result["correction"]) for sector, result in results], code.n)
        if correction is not None:
            seeds.append(correction)
    pools, classes = [], set()
    for error in seeds:
        if channel == "x_bsc" and np.any(error > 1):
            continue
        x, z = error & 1, error >> 1
        observed = np.concatenate((z @ code.hx.T, x @ code.hz.T)) & 1
        if not np.array_equal(observed, syndrome):
            continue
        label = np.concatenate((z @ code.logical_x.T, x @ code.logical_z.T)) & 1
        key = label.tobytes()
        if key not in classes:
            classes.add(key)
            pools.append(oracle.candidate_representatives(error))
    return np.concatenate(pools)


def write_path_evidence(directory, code, channel, p, oracle, errors, observed, cohorts, gap_rows, outcomes, cap):
    selected = _pick_cases(errors, observed, cohorts, gap_rows, outcomes, cap)
    sectors = ("x",) if channel == "x_bsc" else ("x", "z")
    rate = p if channel == "x_bsc" else 2*p/3
    binary = {method: {s: controller(code, rate, sector=s) for s in sectors}
              for method, controller in (("beam", BeamPaths), ("priortilt", PriorTiltPaths))}
    no_tilt = {s: PriorTiltPaths(code, rate, spec=PriorTiltSpec(initial=30, round_len=5, rounds=0), sector=s)
               for s in sectors}
    asced = None
    no_split = ScalarLlrBp4Kernel()
    preparation = {}
    row = [1-p, p/3, p/3, p/3] if channel == "depolarizing" else [1-p-2e-12, p, 1e-12, 1e-12]
    # Large code splitters and scalar path enumeration have a separate,
    # declared exploration budget.
    if code.n <= 250:
        try:
            asced = AscedPaths(code, p, priors=np.tile(row, (code.n, 1)))
        except ValueError as exc:
            preparation["asced_unavailable"] = str(exc)
    else:
        preparation["asced_unavailable"] = "scalar path study capped at 250 qubits"
    offsets = _codeword_offsets(code, channel)
    trials, event_rows = [], []
    for index, selection in selected:
        truth, s = errors[index], observed[index]
        observations = {"x": s[len(code.hx):], "z": s[:len(code.hx)]}
        calls = {}
        for method, workers in binary.items():
            calls[method] = [(sector, workers[sector].run(observations[sector], shot_id=index))
                             for sector in sectors]
        controls = {
            "beam": ("unbranched identical root (10 sweeps per sector)", _combine(
                [(sector, result["initial_candidate"]) for sector, result in calls["beam"]], code.n)),
            "priortilt": ("no prior offsets (30 sweeps per sector)", _combine(
                [(sector, controller.run(observations[sector], shot_id=index)["correction"])
                 for sector, controller in no_tilt.items()], code.n)),
        }
        if asced is not None:
            calls["asced"] = [("pauli", asced.run(s, shot_id=index))]
            pauli_order = np.array([0, 1, 3, 2], dtype=np.uint8)
            original = QuaternaryOriginalProblem("original-asced-control", asced.pauli_code, s)
            session = no_split.new_session(original, asced.priors)
            controls["asced"] = ("unsplit BP4 (20 sweeps, same profile)",
                                 pauli_order[session.run(max_iterations=20).candidate])
        if offsets is not None:
            candidates, scope = offsets ^ truth, "exact_syndrome"
        elif (complete := oracle.exact_representatives(truth)) is not None:
            candidates, scope = complete, "exact_planted_class"
        else:
            candidates = _candidate_support(oracle, code, channel, truth, s, outcomes, index, calls)
            scope = "candidate_list"
        # Canonical order makes "leader changed" deterministic when weights tie.
        candidates = np.unique(candidates, axis=0)
        for method, results in calls.items():
            proposed = np.zeros(code.n, dtype=np.uint8)
            valid = True
            fact = gap_rows[index]
            trial = {"sample": index, "cohort": str(cohorts[index]), "method": method,
                     "selection_stratum": selection, "gap": fact["gap"], "weight_gap": fact["weight_gap"],
                     "gap_exact": fact["gap_exact"], "scope": scope, "syndrome": s.tolist()}
            for sector, result in results:
                correction = result["correction"]
                valid &= bool(result["valid"])
                if correction is not None:
                    proposed ^= correction << (1 if sector == "z" else 0)
                sector_events = []
                for event_index, event in enumerate(result["events"]):
                    # Every posterior sums physical-model representatives only.
                    # In particular, smoothing used by Q-BP does not enter it.
                    sector_events.append({**trial, "sector": sector, "event_index": event_index,
                                       "controller_event": event,
                                       **event_posteriors(candidates, truth, code, channel, p,
                                                          method, sector, event)})
                if method == "asced" and len(sector_events) == 4:
                    mass = sum(event["retained_original_mass"] for event in sector_events)
                    if not math.isclose(mass, 1., abs_tol=1e-12):
                        raise ValueError("aSCED virtual paths do not partition the posterior support")
                event_rows.extend(sector_events)
            control_name, control = controls[method]
            trials.append({**trial,
                           "outcome": _outcome(code, s, truth, proposed if valid else None),
                           "correction": None if not valid else _error_id(proposed),
                           "event_count": sum(len(r["events"]) for _, r in results),
                           "termination": {sector: r["termination"] for sector, r in results},
                           "control": control_name,
                           "control_outcome": _outcome(code, s, truth, control),
                           "controller_work": {sector: r.get("work", r.get("iterations")) for sector, r in results}})
    _write(directory / "path_trials.jsonl.gz", trials)
    _write(directory / "path_posteriors.jsonl.gz", event_rows)
    return {**preparation, "selected_samples": len(selected), "trials": len(trials),
            "path_events": len(event_rows), "sampling": "deterministic cohort × gap × baseline-failure stratification",
            "posterior_scopes": sorted({row["scope"] for row in event_rows}),
            "candidate_list_support": "physical witnesses in the planted and distinct decoder-discovered original-valid classes, shared by all methods for each selected shot",
            "asced_contract": "canonical qualified two-splitter, scalar four-state, 20 sweeps per virtual path",
            "beam_contract": "canonical controlled CSS min-sum, width 2, 10 root + 5 per branch, maximum 8 added units",
            "priortilt_contract": "canonical source recurrence on CSS code capacity, 10 root + four 5-sweep rounds"}
