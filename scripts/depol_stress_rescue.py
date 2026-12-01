"""Phase 14 depolarizing rescue adapters, using perfect full CSS syndromes.

Binary methods independently decode Z with Hx and X with Hz, each with the
matched component probability 2p/3. This factorizes X/Z and therefore does
not preserve their depolarizing-channel correlation. aSCED instead uses the
native joint [I,X,Y,Z] = [1-p,p/3,p/3,p/3] prior.

Budgets reproduce the phase-consistency natural experiment: SPA 50; MS10/50
10/50; BPGD 5 sweeps per round, at most min(n,9) rounds; Beam initial 10,
width 2, depth 4, at most 16 extra nodes of 5 sweeps; PriorTilt and Relay
initial 10 plus 8 rounds of 5, four indexed seeds (controller seed 26112911,
shot + 1000000*j); Relay gamma 0 and range [-.24,.66]. All stop according
to their native first-valid policy. aSCED evaluates four qualified paths of
at most 20 sweeps and selects the minimum-weight valid candidate (path id as
stable tie-break), as in the existing canonical wrapper. Work is the sum of
actual BP sweeps across both sectors or all four aSCED paths; these sums are
not normalized by edge count and should not be compared as equal operations
across graph sizes or the binary and quaternary methods.
"""
from __future__ import annotations

import numpy as np

from bp_registry.circuit.paper_decoders import relay
from study_degeneracy_cutoff import Runs, SEED
from trace_exact_degeneracy import CompiledAscedPaths


class Rescuers:
    """Return method -> [(Pauli correction or None, aggregate sweeps), ...]."""

    def __init__(self, code, p):
        if not 0 < p < 1:
            raise ValueError("depolarizing probability must be in (0, 1)")
        self.code = code
        self.p = float(p)
        q = 2 * self.p / 3
        self.z = Runs(code.hx, code.logical_x, q)
        self.x = Runs(code.hz, code.logical_z, q)
        self.asced = CompiledAscedPaths(code, self.p)

    @staticmethod
    def _sector(r, syndrome, shot):
        out = {}
        def put(name, candidate, converged, steps):
            valid = bool(converged) and np.array_equal((r.h @ candidate) & 1, syndrome)
            out.setdefault(name, []).append((np.asarray(candidate, dtype=np.uint8).copy() if valid else None, int(steps)))
        bp = r.graph.run_paper_bp(syndrome, error_rate=r.p, max_iterations=50)
        put('SPA', bp.candidate, bp.converged, bp.iterations)
        beam = r.beam
        beam.reset(syndrome)
        root = beam.initial_bp()
        put('MS10', root.candidate, root.converged, root.iterations)
        ms = beam._bp_segment(fixed=(), iterations=50, stage_id='MS50')
        put('MS50', ms.candidate, ms.converged, ms.iterations)
        result = beam.run_beam(root)
        children = [u.segment for u in result.units if u.segment is not None]
        put('Beam', result.candidate, root.converged or any(c.converged for c in children),
            root.iterations + sum(c.iterations for c in children))
        gd = r.graph.run_paper_bpgd(syndrome, error_rate=r.p, sweeps_per_round=5,
                                     round_limit=min(9, r.h.shape[1]))
        put('BPGD', gd.candidate, gd.converged, gd.iterations)
        d = r.tilt
        for j in range(4):
            indexed_seed = int(shot) + 1000000 * j
            v = d.decode(syndrome, shot=indexed_seed)
            put('PriorTilt', v.candidate, v.converged, v.iterations)
            v = relay(d.rows, d.variables, d.prior, syndrome, 10, 5, 8,
                      0., -.24, .66, SEED, indexed_seed)
            put('Relay', v[0], v[2], v[3])
        return out

    def run(self, s_full, shot):
        s = np.asarray(s_full)
        m = len(self.code.hx)
        if s.shape != (m + len(self.code.hz),) or np.any((s != 0) & (s != 1)):
            raise ValueError('full syndrome must be binary with Hx rows followed by Hz rows')
        s = s.astype(np.uint8)
        z = self._sector(self.z, s[:m], shot)
        x = self._sector(self.x, s[m:], shot)
        out = {}
        for method in z:
            out[method] = []
            for (zc, zw), (xc, xw) in zip(z[method], x[method], strict=True):
                correction = None if zc is None or xc is None else (zc << 1) | xc
                if correction is not None:
                    assert np.array_equal((self.code.hx @ (correction >> 1)) & 1, s[:m])
                    assert np.array_equal((self.code.hz @ (correction & 1)) & 1, s[m:])
                out[method].append((correction, int(zw + xw)))
        a = self.asced.run(s, shot_id=int(shot))
        candidate = a['correction'] if a['valid'] else None
        if candidate is not None:
            candidate = np.asarray(candidate, dtype=np.uint8)
            assert np.array_equal((self.code.hx @ (candidate >> 1)) & 1, s[:m])
            assert np.array_equal((self.code.hz @ (candidate & 1)) & 1, s[m:])
        out['aSCED'] = [(candidate, sum(int(e['iterations']) for e in a['events']))]
        return out
