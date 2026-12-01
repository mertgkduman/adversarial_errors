"""Short homogeneous min-sum decoding using the Phase 14 flooding kernels.

Inputs use X-check rows followed by Z-check rows. Corrections use I=0,
X=1, Z=2, Y=3. The decoder sees only the syndrome and the channel prior.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property
from numbers import Integral, Real

import numpy as np

from run_degeneracy_channel import PAULI_ORDER, Policy, logical_labels, prepared_decoder, syndromes


VERSION = "short-ms-baseline-v1"


def _group_syndromes(observations):
    packed = np.packbits(observations, axis=1)
    _, first, inverse = np.unique(packed, axis=0, return_index=True, return_inverse=True)
    return observations[first], inverse


@dataclass(frozen=True)
class _PreparedSyndromes:
    observed: np.ndarray
    split: int

    @cached_property
    def joint(self):
        return _group_syndromes(self.observed)

    @cached_property
    def sectors(self):
        return (_group_syndromes(self.observed[:, self.split:]),
                _group_syndromes(self.observed[:, :self.split]))


@dataclass(frozen=True)
class ShortMSResult:
    """One final hard decision, syndrome validity and sweep count per shot."""

    candidate: np.ndarray
    valid: np.ndarray
    work: np.ndarray
    observed: np.ndarray

    def classify(self, code, physical_errors):
        """Return Phase 14 outcome codes (0 invalid, 1 wrong, 2 correct)."""
        errors = np.asarray(physical_errors)
        if (errors.shape != self.candidate.shape or not np.issubdtype(errors.dtype, np.integer)
                or np.any((errors < 0) | (errors > 3))):
            raise ValueError("physical_errors must be an integer Pauli array matching the corrections")
        errors = errors.astype(np.uint8, copy=False)
        if not np.array_equal(syndromes(code, errors), self.observed):
            raise ValueError("physical errors must have the decoded syndromes")
        status = np.zeros(len(errors), dtype=np.uint8)
        residual = self.candidate[self.valid] ^ errors[self.valid]
        status[self.valid] = 2 - np.any(logical_labels(code, residual), axis=1).astype(np.uint8)
        return status


class ShortMSBaseline:
    """One min-sum setting per run, with a code-specific cap per graph.

    A run stops on its first syndrome-matching decision after a complete
    sweep. Work for independent CSS sectors sums the two sweep counts.
    """

    def __init__(self, code, p):
        self.code = code
        self.p = self._rate(p)
        self._split = len(code.hx)
        self._check_count = self._split + len(code.hz)
        self._graphs = {}

    @staticmethod
    def _rate(p):
        if isinstance(p, bool) or not isinstance(p, Real) or not 0 < p < 1:
            raise ValueError("depolarizing probability must be strictly between zero and one")
        return float(p)

    def _settings(self, family, sweeps, damping, normalization, p):
        if family not in ("bp4", "sector"):
            raise ValueError("family must be bp4 or sector")
        if isinstance(sweeps, bool) or not isinstance(sweeps, Integral) or sweeps < 1:
            raise ValueError("sweeps must be a positive integer")
        if (isinstance(damping, bool) or not isinstance(damping, Real)
                or not 0 <= damping < 1):
            raise ValueError("damping must be a finite old-message weight in [0, 1)")
        if (isinstance(normalization, bool) or not isinstance(normalization, Real)
                or not 0 < normalization < np.inf):
            raise ValueError("normalization must be finite and positive")
        rate = self.p if p is None else self._rate(p)
        key = (family, rate if family == "bp4" else None, float(damping), float(normalization))
        if key not in self._graphs:
            policy = Policy("short-ms", "min_sum", float(damping), float(normalization))
            self._graphs[key] = prepared_decoder(self.code, "depolarizing", rate, policy, family == "bp4")
        return self._graphs[key], int(sweeps), 2 * rate / 3

    def prepare(self, observed):
        """Group repeated syndromes once when reusing a cohort across settings."""
        observed = np.asarray(observed)
        if (observed.ndim != 2 or observed.shape[1] != self._check_count
                or not (np.issubdtype(observed.dtype, np.integer) or observed.dtype == np.bool_)
                or np.any((observed != 0) & (observed != 1))):
            raise ValueError("observations must be a binary matrix ordered as X checks then Z checks")
        observed = np.array(observed, dtype=np.uint8, copy=True, order="C")
        observed.setflags(write=False)
        return _PreparedSyndromes(observed, self._split)

    def _result(self, observed, candidate, converged, work):
        valid = np.all(syndromes(self.code, candidate) == observed, axis=1)
        if not np.array_equal(valid, converged):
            raise ValueError("decoder convergence disagrees with original-space syndrome validity")
        for value in (candidate, valid, work):
            value.setflags(write=False)
        return ShortMSResult(candidate, valid, work, observed)

    def run(self, observed, *, family, sweeps, damping=0.0, normalization=1.0, p=None, workers=1):
        """Decode a syndrome matrix or the prepared result for that matrix."""
        if isinstance(workers, bool) or not isinstance(workers, Integral) or workers < 1:
            raise ValueError("workers must be a positive integer")
        cohort = observed if isinstance(observed, _PreparedSyndromes) else self.prepare(observed)
        if cohort.split != self._split or cohort.observed.shape[1] != self._check_count:
            raise ValueError("prepared syndrome dimensions do not match this code")
        graph, limit, sector_rate = self._settings(family, sweeps, damping, normalization, p)
        batch_kwargs = {"max_iterations": limit, "workers": int(workers)}
        if family == "bp4":
            unique, inverse = cohort.joint
            batch = graph.run_batch(unique, **batch_kwargs)
            candidate = PAULI_ORDER[batch.candidates[inverse]]
            converged, work = batch.converged[inverse], batch.iterations[inverse]
        else:
            (x_s, x_index), (z_s, z_index) = cohort.sectors
            x = graph[0].run_batch(x_s, error_rate=sector_rate, **batch_kwargs)
            z = graph[1].run_batch(z_s, error_rate=sector_rate, **batch_kwargs)
            candidate = x.candidates[x_index] | (z.candidates[z_index] << 1)
            converged = x.converged[x_index] & z.converged[z_index]
            work = x.iterations[x_index] + z.iterations[z_index]
        return self._result(cohort.observed, candidate, converged, work)

    def run_reference(self, syndrome, *, family, sweeps, damping=0.0, normalization=1.0, p=None):
        """Use the canonical single-shot entry points with an unbatched syndrome."""
        observed = self.prepare(np.asarray(syndrome)[None, :]).observed
        graph, limit, sector_rate = self._settings(family, sweeps, damping, normalization, p)
        if family == "bp4":
            result = graph.run(observed[0], max_iterations=limit)
            candidate = PAULI_ORDER[result.candidate]
            converged, work = result.converged, result.iterations
        else:
            x = graph[0].run(observed[0, self._split:], error_rate=sector_rate, max_iterations=limit)
            z = graph[1].run(observed[0, :self._split], error_rate=sector_rate, max_iterations=limit)
            candidate = x.candidate | (z.candidate << 1)
            converged, work = x.converged and z.converged, x.iterations + z.iterations
        return self._result(observed, candidate[None, :], np.array([converged]), np.array([work]))
