"""Invalid-only adapters for the five canonical depolarizing rescue methods.

A valid baseline is terminal even when its logical class is wrong.  Work is
actual rescue BP sweeps, summed over the two CSS sectors or aSCED paths; it
is not a hardware-normalized cost.  Pauli order is I=0, X=1, Z=2, Y=3.
"""
from __future__ import annotations

import numpy as np

from bp_registry.canonical.prior_tilt import PriorTiltDecoder, PriorTiltSpec
from bp_registry.circuit.paper_decoders import relay
from study_degeneracy_cutoff import Runs, SEED
from trace_exact_degeneracy import CompiledAscedPaths
from depol_stress import classify

METHODS = ("BPGD", "Beam", "Relay", "PriorTilt", "aSCED")


class Cascade:
    """Run exactly one canonical rescue when a locked baseline is invalid.

    ``baseline`` is (correction or None, baseline_sweeps); a non-None
    correction must match the original full syndrome.  ``seed_index`` indexes
    the canonical four-seed schedule, and ``seed`` sets the controller seed.
    An unavailable aSCED splitter raises ValueError rather than silently
    substituting another algorithm.
    """

    def __init__(self, code, p, seed=SEED):
        if not np.isfinite(p) or not 0 < p < 1:
            raise ValueError("depolarizing probability must be in (0, 1)")
        self.code, self.p, self.seed = code, float(p), int(seed)
        self.z = Runs(code.hx, code.logical_x, 2 * self.p / 3)
        self.x = Runs(code.hz, code.logical_z, 2 * self.p / 3)
        if self.seed != SEED:
            # Keep the canonical graph, prior, and budgets; change only the
            # stochastic controller seed.
            from bp_registry.canonical.schedules import EdgeTable
            for engine in (self.z, self.x):
                table = EdgeTable.from_check_matrix(engine.h)
                prior = np.full(engine.h.shape[1], np.log((1-engine.p)/engine.p))
                engine.tilt = PriorTiltDecoder(table, prior, PriorTiltSpec(initial=10, round_len=5, rounds=8), self.seed)
        self._asced = None

    def _syndrome(self, correction):
        c = np.asarray(correction)
        if c.shape != (self.code.n,) or not np.all((c >= 0) & (c < 4) & (c == np.floor(c))):
            raise ValueError("invalid Pauli correction")
        c = c.astype(np.uint8)
        return np.concatenate(((self.code.hx @ (c >> 1)) & 1,
                               (self.code.hz @ (c & 1)) & 1))

    def _sector(self, method, r, s, indexed_seed):
        if method == "BPGD":
            v = r.graph.run_paper_bpgd(s, error_rate=r.p, sweeps_per_round=5,
                                        round_limit=min(9, r.h.shape[1]))
            candidate, converged, work = v.candidate, v.converged, v.iterations
        elif method == "Beam":
            r.beam.reset(s)
            root = r.beam.initial_bp()
            v = r.beam.run_beam(root)
            children = [u.segment for u in v.units if u.segment is not None]
            candidate = v.candidate
            converged = root.converged or any(c.converged for c in children)
            work = root.iterations + sum(c.iterations for c in children)
        elif method == "PriorTilt":
            v = r.tilt.decode(s, shot=indexed_seed)
            candidate, converged, work = v.candidate, v.converged, v.iterations
        else:
            d = r.tilt
            v = relay(d.rows, d.variables, d.prior, s, 10, 5, 8,
                      0., -.24, .66, self.seed, indexed_seed)
            candidate, converged, work = v[0], v[2], v[3]
        valid = bool(converged) and np.array_equal((r.h @ candidate) & 1, s)
        return (np.asarray(candidate, dtype=np.uint8).copy() if valid else None, int(work))

    def run(self, method, syndrome, baseline, shot=0, seed_index=0):
        """Return (final correction or None, rescue sweeps), with no hidden calls."""
        if method not in METHODS:
            raise ValueError(f"unknown rescue method: {method}")
        s = np.asarray(syndrome)
        m = len(self.code.hx)
        if s.shape != (m + len(self.code.hz),) or not np.all((s == 0) | (s == 1)):
            raise ValueError("syndrome must be binary, ordered Hx then Hz")
        s = s.astype(np.uint8)
        candidate, _ = baseline
        if candidate is not None:
            if not np.array_equal(self._syndrome(candidate), s):
                raise ValueError("baseline candidate does not match original syndrome")
            return np.asarray(candidate, dtype=np.uint8).copy(), 0
        if not isinstance(seed_index, (int, np.integer)) or not 0 <= seed_index < 4:
            raise ValueError("seed_index must be 0, 1, 2, or 3")
        indexed_seed = int(shot) + 1000000 * int(seed_index)
        if method == "aSCED":
            if self._asced is None:
                self._asced = CompiledAscedPaths(self.code, self.p)
            a = self._asced.run(s, shot_id=int(shot))
            candidate = np.asarray(a['correction'], dtype=np.uint8) if a['valid'] else None
            work = sum(int(e['iterations']) for e in a['events'])
        else:
            z, zw = self._sector(method, self.z, s[:m], indexed_seed)
            x, xw = self._sector(method, self.x, s[m:], indexed_seed)
            candidate = None if z is None or x is None else (z << 1) | x
            work = zw + xw
        if candidate is not None and not np.array_equal(self._syndrome(candidate), s):
            raise ValueError("rescue candidate does not match original syndrome")
        return candidate, int(work)

    def evaluate(self, method, syndrome, baseline, error, shot=0, seed_index=0):
        """Classify a paired shot: 0 invalid, 1 valid wrong, 2 correct."""
        base_status, base_work = classify(self.code, error, syndrome, baseline)
        candidate, work = self.run(method, syndrome, baseline, shot, seed_index)
        status, _ = classify(self.code, error, syndrome, (candidate, work))
        return {"method": method, "shot": int(shot), "seed_index": int(seed_index),
                "baseline_status": base_status, "status": status,
                "baseline_sweeps": base_work, "rescue_sweeps": work,
                "called": base_status == 0, "correct_on_invalid": base_status == 0 and status == 2,
                "candidate": candidate}
