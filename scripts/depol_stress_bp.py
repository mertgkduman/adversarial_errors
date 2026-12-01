"""Reusable deterministic flooding-BP baselines for depolarizing studies.

Syndromes are ordered as the code's X checks followed by Z checks.  Returned
Paulis use I=0, X=1, Z=2, Y=3; invalid final decisions are represented by None.
All parameters are uniform across checks, edges and qubits and fixed per run.
"""
from __future__ import annotations

import numpy as np

from run_degeneracy_channel import GRID, PAULI_ORDER, prepared_decoder
from study_degeneracy_cutoff import Runs


VERSION = "depol-stress-bp-v1"


class Baselines:
    """Canonical native BP4 and independent matched binary-sector baselines.

    ``run`` returns every grid member so that a caller can select parameters
    on separate training data; it does not select using the input syndrome.
    Sector work is the sum of X- and Z-sector flooding iterations.
    """

    def __init__(self, code, p, max_iter=50):
        if not np.isfinite(p) or not 0 < p < 1:
            raise ValueError("depolarizing probability must be in (0, 1)")
        if isinstance(max_iter, bool) or not isinstance(max_iter, (int, np.integer)) or max_iter < 1:
            raise ValueError("max_iter must be a positive integer")
        self.code, self.p, self.max_iter = code, float(p), int(max_iter)
        self.graphs = {}
        self.specs = {}
        for family, pauli in (("bp4", True), ("sector", False)):
            for policy in GRID:
                name = f"{family}-{policy.label}"
                self.graphs[name] = prepared_decoder(code, "depolarizing", self.p, policy, pauli)
                self.specs[name] = {
                    "version": VERSION,
                    "family": "native_quaternary_bp4" if pauli else "independent_binary_css_sectors",
                    "policy": policy.resolved(pauli=pauli).as_evidence(),
                    "channel": "depolarizing", "physical_p": self.p,
                    "sector_error_rate": None if pauli else 2 * self.p / 3,
                    "schedule": "flooding", "max_iterations_per_sector": self.max_iter,
                    "stop": "first syndrome-matching hard decision after a sweep; otherwise iteration cap",
                    "zero_syndrome_shortcut": False,
                    "tie": "first minimum in native I,X,Y,Z order" if pauli else "zero LLR selects 0",
                    "message_clip": "none for float64; nonfinite state raises; unary checks use finite magnitude",
                    "damping": "new v2c = damping * old v2c + (1-damping) * proposal",
                    "work": "flooding iterations" if pauli else "sum of both sector flooding iterations",
                }
        q = 2 * self.p / 3
        self.paper_x = Runs(code.hz, code.logical_z, q)
        self.paper_z = Runs(code.hx, code.logical_x, q)
        for rule in ("spa", "ms"):
            self.specs[f"paper-sector-{rule}"] = {
                "version": VERSION, "family": "paper_binary_css_sectors",
                "rule": rule, "schedule": "flooding", "physical_p": self.p,
                "sector_error_rate": q, "max_iterations_per_sector": 50,
                "stop": "first valid hard decision, maximum 50 sweeps",
                "implementation": "Runs.graph.run_paper_bp" if rule == "spa" else "Runs.beam._bp_segment",
                "work": "sum of sector flooding iterations",
            }
        self.specs["sector-mixed"] = {
            "version": VERSION, "family": "deterministic_sector_portfolio",
            "order": [f"sector-{p.label}" for p in GRID] + ["paper-sector-spa", "paper-sector-ms"],
            "selection": "first syndrome-valid candidate independently in each sector",
            "work": "sum of sector sweeps through and including first valid setting, or all settings if none valid",
        }
        self.names = tuple(self.specs)

    def run(self, s_full):
        s = np.asarray(s_full)
        m_x, m_z = len(self.code.hx), len(self.code.hz)
        if s.shape != (m_x + m_z,) or not np.all((s == 0) | (s == 1)):
            raise ValueError("syndrome must be a binary vector ordered as X checks then Z checks")
        s = np.asarray(s, dtype=np.uint8)
        out = {}
        sector_results = []
        for name, graph in self.graphs.items():
            if name.startswith("bp4-"):
                result = graph.run(s, max_iterations=self.max_iter)
                candidate = PAULI_ORDER[result.candidate]
                work = result.iterations
            else:
                x = graph[0].run(s[m_x:], error_rate=2 * self.p / 3, max_iterations=self.max_iter)
                z = graph[1].run(s[:m_x], error_rate=2 * self.p / 3, max_iterations=self.max_iter)
                candidate = x.candidate | (z.candidate << 1)
                work = x.iterations + z.iterations
                sector_results.append((x, z))
            # Independently check the complete original-space syndrome.
            actual = np.concatenate(((candidate >> 1) @ self.code.hx.T,
                                     (candidate & 1) @ self.code.hz.T)) & 1
            out[name] = (candidate.copy() if np.array_equal(actual, s) else None, int(work))
        for name, rule in (("paper-sector-spa", "spa"), ("paper-sector-ms", "ms")):
            pair = []
            for engine, observed in ((self.paper_x, s[m_x:]), (self.paper_z, s[:m_x])):
                if rule == "spa":
                    result = engine.graph.run_paper_bp(observed, error_rate=engine.p, max_iterations=50)
                else:
                    engine.beam.reset(observed)
                    result = engine.beam._bp_segment(fixed=(), iterations=50, stage_id="MS50")
                pair.append(result)
            x, z = pair
            sector_results.append((x, z))
            candidate = x.candidate | (z.candidate << 1)
            actual = np.concatenate(((candidate >> 1) @ self.code.hx.T,
                                     (candidate & 1) @ self.code.hz.T)) & 1
            out[name] = (candidate.copy() if np.array_equal(actual, s) else None,
                         int(x.iterations + z.iterations))
        chosen = [None, None]
        work = 0
        for x, z in sector_results:
            for i, (result, h, observed) in enumerate(((x, self.code.hz, s[m_x:]),
                                                       (z, self.code.hx, s[:m_x]))):
                if chosen[i] is None:
                    work += int(result.iterations)
                    if np.array_equal((h @ result.candidate) & 1, observed):
                        chosen[i] = result.candidate
        candidate = None if any(v is None for v in chosen) else (chosen[0] | (chosen[1] << 1))
        out["sector-mixed"] = (candidate, work)
        return out
