"""Observable code-capacity traversals using the survey_bp canonical controllers."""
from __future__ import annotations

import numpy as np
from dataclasses import asdict

from bp_registry.canonical.fair_legs import FairLegConfig, FairLegController
from bp_registry.canonical.prior_tilt import PriorTiltDecoder, PriorTiltSpec, indexed_uniform, sweep
from bp_registry.canonical.schedules import EdgeTable
from bp_registry.css import CssCode
from bp_registry.quaternary.asced import (AscedController, AscedSpec, QualifiedAscedBatch,
    construct_splitter_batch, materialize_asced_batches)
from bp_registry.quaternary.kernel import ScalarLlrBp4Kernel
from bp_registry.quaternary.problems import QuaternaryOriginalProblem, compile_css_artifact


def _sector_checks(code, sector):
    if sector not in {"x", "z"}:
        raise ValueError("sector must be 'x' or 'z'")
    return code.hz if sector == "x" else code.hx


class BeamPaths:
    def __init__(self, code, p, config=None, *, sector="x"):
        self.code, self.p = code, p
        self.sector = sector
        self.checks = _sector_checks(code, sector)
        self.config = config or FairLegConfig(initial_iterations=10, extra_iterations_per_unit=5,
            max_extra_units=8, max_extra_c2v_updates=100000, v2c_gamma=1.0, beam_width=2, beam_rounds=2)

    def run(self, syndrome, shot_id=0):
        controller = FairLegController(self.checks, syndrome, error_rate=self.p, config=self.config)
        result = controller.run_beam(controller.initial_bp())
        events = [{"fixed": list(unit.segment.fixed), "candidate": unit.segment.candidate.copy(),
                   "valid": unit.segment.converged, "status": unit.status, "iterations": unit.segment.iterations,
                   "path_id": unit.unit_id, "parent_id": unit.parent_id, "sector": self.sector,
                   "work": unit.work.as_evidence(structural_event_version=4)}
                  for unit in result.units if unit.segment is not None]
        correction = None if result.candidate is None else np.array(result.candidate, dtype=np.uint8)
        return {"correction": correction, "valid": correction is not None, "events": events,
                "initial_candidate": result.initial.candidate.copy(), "termination": result.stopping_reason,
                "sector": self.sector, "settings": asdict(self.config),
                "selected_path_id": result.selected_stage_id,
                "work": result.total_work.as_evidence(structural_event_version=4)}


class AscedPaths:
    def __init__(self, code, p, *, row_weight=2, attempts=50000, iterations=20, priors=None):
        self.code, self.p, self.iterations = code, p, iterations
        self.css = CssCode(code.hx, code.hz, code.logical_x, code.logical_z).validate()
        self.pauli_code = compile_css_artifact(self.css)
        self.priors = np.tile([1-p, p/3, p/3, p/3], (code.n, 1)) if priors is None else np.asarray(priors, dtype=float).copy()
        if self.priors.shape != (code.n, 4) or np.any(~np.isfinite(self.priors)) or np.any(self.priors <= 0) or not np.allclose(self.priors.sum(axis=1), 1, rtol=0, atol=1e-12):
            raise ValueError("priors must be positive normalized (n,4) probabilities in I/X/Y/Z order")
        self.row_weight, self.attempts = row_weight, attempts
        self.batch = construct_splitter_batch(self.css, delta=2, row_weight=row_weight, attempt_cap=attempts)
        if not isinstance(self.batch, QualifiedAscedBatch):
            raise ValueError(f"aSCED splitter search exhausted: {self.batch}")

    def run(self, syndrome, shot_id=0):
        original = QuaternaryOriginalProblem("original-asced-study", self.pauli_code, syndrome)
        batches = materialize_asced_batches(original, (self.batch,), path_cap=4)
        result = AscedController(AscedSpec(self.iterations, 4, 4*self.iterations)).run(
            original, batches, self.priors, kernel=ScalarLlrBp4Kernel())
        order = np.array([0, 1, 3, 2], dtype=np.uint8)
        events = []
        for path in result.paths:
            constraints = [{"role": row.role, "support": list(row.support), "bit": int(bit)}
                           for row, bit in zip(self.batch.rows, path.virtual_bits, strict=True)]
            events.append({"constraints": constraints, "candidate": order[np.array(path.candidate)],
                           "valid": path.original_valid, "extended_valid": path.extended_valid,
                           "terminal": path.terminal, "path_id": [path.batch_index, path.path_index],
                           "parent_id": "original", "work": path.work.as_evidence(structural_event_version=4)})
        correction = None if result.selected_candidate is None else order[np.array(result.selected_candidate)]
        return {"correction": correction, "valid": correction is not None, "events": events,
                "termination": result.termination, "selected_origin": result.selected_origin,
                "settings": {"iterations": self.iterations, "row_weight": self.row_weight, "attempts": self.attempts, "delta": 2},
                "work": result.work.as_evidence(structural_event_version=4)}


class PriorTiltPaths:
    def __init__(self, code, p, spec=None, seed=0, *, sector="x"):
        self.code, self.p = code, p
        self.sector = sector
        self.checks = _sector_checks(code, sector)
        self.spec = spec or PriorTiltSpec(initial=10, round_len=5, rounds=4)
        table = EdgeTable.from_check_matrix(self.checks)
        self.decoder = PriorTiltDecoder(table, np.full(code.n, np.log((1-p)/p)), self.spec, seed)

    def run(self, syndrome, shot_id=0):
        d, spec = self.decoder, self.spec
        syndrome = np.asarray(syndrome, dtype=np.uint8)
        old = d.prior[d.variables].copy()
        new, c2v = np.empty_like(old), np.empty_like(old)
        post, candidate = d.prior.copy(), np.zeros(self.code.n, dtype=np.uint8)
        sums, low, high = np.zeros(self.code.n), np.zeros(self.code.n), np.zeros(self.code.n)
        events = []

        def step(prior, collect):
            nonlocal old, new
            sweep(d.rows, d.variables, self.code.n, old, syndrome, prior, c2v, post, candidate, new)
            old, new = new, old
            if collect:
                sums[:] += post
                np.minimum(low, post, out=low)
                np.maximum(high, post, out=high)
                np.minimum.at(low, d.variables, old)
                np.maximum.at(high, d.variables, old)
            return bool(np.array_equal((self.checks @ candidate) % 2, syndrome))

        valid = False
        for iteration in range(spec.initial):
            valid = step(d.prior, iteration >= spec.initial-spec.round_len)
            if valid:
                break
        if not valid:
            for stage in range(1, spec.rounds+1):
                phase = sum(stage > end for end in spec.ends)
                probability, c1, c2, theta = spec.phases[phase]
                offsets = np.zeros(self.code.n)
                for v in range(self.code.n):
                    if sums[v] < theta*d.prior[v]:
                        offsets[v] = (-c1*low[v] if indexed_uniform(d.seed, shot_id, stage, v) < probability
                                      else -c2*high[v])
                effective = d.prior + offsets
                sums.fill(0); low.fill(0); high.fill(0)
                for _ in range(spec.round_len):
                    valid = step(effective, True)
                    if valid:
                        break
                events.append({"stage": stage, "offsets": offsets.copy(), "candidate": candidate.copy(), "valid": valid,
                               "path_id": stage, "parent_id": stage - 1, "sector": self.sector})
                if valid:
                    break
        reference = d.decode(syndrome, shot=shot_id)
        if not np.array_equal(candidate, reference.candidate) or valid != reference.converged or not np.allclose(post, reference.posterior, rtol=0, atol=0):
            raise RuntimeError("instrumented PriorTilt diverged from canonical controller")
        return {"correction": candidate.copy(), "valid": valid, "events": events,
                "iterations": reference.iterations, "termination": "converged" if valid else "iteration_limit",
                "sector": self.sector, "settings": asdict(spec), "seed": d.seed,
                "directed_edge_updates": reference.directed_edge_updates,
                "random_draws": reference.random_draws, "biased_node_updates": reference.biased_node_updates}
