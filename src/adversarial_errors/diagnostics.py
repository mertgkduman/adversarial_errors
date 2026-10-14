"""Temporal ambiguity and oscillation diagnostics for decoder traces."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
from numpy.typing import NDArray


@dataclass(frozen=True)
class ScalarTraceDiagnostics:
    window_start: int
    window_stop: int
    temporal_mean: NDArray[np.float64]
    temporal_mean_absolute: NDArray[np.float64]
    rms_deviation: NDArray[np.float64]
    max_deviation: NDArray[np.float64]
    sign_flips: NDArray[np.int64]
    period_two_amplitude: NDArray[np.float64]
    lag_two_residual: NDArray[np.float64]
    support_metrics: dict[str, dict[str, float | int]]

    def summary(self) -> dict[str, Any]:
        return {
            "window_start": self.window_start,
            "window_stop": self.window_stop,
            "support_metrics": self.support_metrics,
        }


@dataclass(frozen=True)
class SupportRanking:
    """How well a scalar qubit score ranks a known candidate support."""

    support_size: int
    precision_at_support_size: float
    auroc: float
    strict_separation: bool
    separation_margin: float
    support_mean: float
    outside_mean: float
    support_minimum: float
    outside_maximum: float
    top_indices: tuple[int, ...]


@dataclass(frozen=True)
class TopOneSupport:
    """Whether the first directed-score position belongs to a known support."""

    first_index: int
    deterministic_hit: bool
    tied_first_indices: tuple[int, ...]
    tied_first_size: int
    tied_support_size: int
    any_tied_hit: bool
    all_tied_hit: bool
    fractional_tie_hit: float
    chance_hit_rate: float


@dataclass(frozen=True)
class MarginalDiagnosticVector:
    """Per-qubit marginal dynamics in raw, directed, and fused forms."""

    feature_names: tuple[str, ...]
    raw: NDArray[np.float64]
    directed_percentiles: NDArray[np.float64]
    group_names: tuple[str, ...]
    group_scores: NDArray[np.float64]
    composite: NDArray[np.float64]


LITERATURE_SCORE_DIRECTIONS = {
    "signed_llr_accumulation": "low",
    "probability_variation_tail20": "high",
    "uncertainty_instability_tail20": "high",
    "rewinding_score": "high",
    "message_sign_changes": "high",
    "hard_decision_flip_count": "high",
}


def literature_marginal_scores(trace: object) -> dict[str, NDArray[np.float64]]:
    """Compute the three literature scores defined only from posterior LLRs.

    BP--Tesseract measures variation over the final 20 percent of iterations;
    at least two posterior samples are retained so the step mean is defined.
    """
    values = np.asarray(trace, dtype=np.float64)
    if values.ndim != 2 or values.shape[0] < 2 or not np.all(np.isfinite(values)):
        raise ValueError("trace must be a finite (iterations, variables) array with at least two iterations")
    positive = values >= 0.0
    probabilities = np.empty_like(values)
    exp_negative = np.exp(-np.abs(values))
    probabilities[positive] = exp_negative[positive] / (1.0 + exp_negative[positive])
    probabilities[~positive] = 1.0 / (1.0 + exp_negative[~positive])
    width = max(2, int(np.ceil(values.shape[0] * 0.2)))
    variation = np.mean(np.abs(np.diff(probabilities[-width:], axis=0)), axis=0)
    final_probability = probabilities[-1]
    uncertainty = np.minimum(final_probability, 1.0 - final_probability)
    scores = {
        "signed_llr_accumulation": np.abs(values.sum(axis=0)),
        "probability_variation_tail20": variation,
        "uncertainty_instability_tail20": uncertainty * variation,
    }
    for score in scores.values():
        score.setflags(write=False)
    return scores


def tail_score_vectors(trace: object, window: int) -> dict[str, NDArray[np.float64]]:
    """Return per-qubit tail diagnostics suitable for support ranking."""
    values = np.asarray(trace, dtype=np.float64)
    width = int(window)
    if values.ndim != 2 or not np.all(np.isfinite(values)):
        raise ValueError("trace must be a finite (iterations, variables) array")
    if not 1 <= width <= values.shape[0]:
        raise ValueError("window must lie within the recorded iteration count")
    tail = values[-width:]
    temporal_mean = tail.mean(axis=0)
    deviations = tail - temporal_mean
    even = tail[::2]
    odd = tail[1::2]
    period_two = (
        np.abs(even[: odd.shape[0]].mean(axis=0) - odd.mean(axis=0)) / 2.0
        if odd.shape[0]
        else np.zeros(values.shape[1], dtype=np.float64)
    )
    scores = {
        "abs_time_mean": np.abs(temporal_mean),
        "mean_absolute": np.abs(tail).mean(axis=0),
        "rms_deviation": np.sqrt(np.mean(np.square(deviations), axis=0)),
        "period_two_amplitude": period_two,
    }
    for score in scores.values():
        score.setflags(write=False)
    return scores


def marginal_dynamics_features(trace: object, window: int) -> dict[str, NDArray[np.float64]]:
    """Return the six raw features used by the marginal diagnostic vector."""
    values = np.asarray(trace, dtype=np.float64)
    scores = tail_score_vectors(values, window)
    tail = values[-int(window) :]
    sign_flip_rate = (
        np.mean(np.signbit(tail[1:]) != np.signbit(tail[:-1]), axis=0)
        if tail.shape[0] > 1
        else np.zeros(tail.shape[1], dtype=np.float64)
    )
    lag_two_residual = (
        np.sqrt(np.mean(np.square(tail[2:] - tail[:-2]), axis=0))
        if tail.shape[0] > 2
        else np.zeros(tail.shape[1], dtype=np.float64)
    )
    features = {
        "abs_time_mean": scores["abs_time_mean"],
        "mean_absolute": scores["mean_absolute"],
        "rms_deviation": scores["rms_deviation"],
        "period_two_amplitude": scores["period_two_amplitude"],
        "sign_flip_rate": sign_flip_rate,
        "lag_two_residual": lag_two_residual,
    }
    for feature in features.values():
        feature.setflags(write=False)
    return features


def _percentile_ranks(values: NDArray[np.float64]) -> NDArray[np.float64]:
    """Return tie-aware increasing ranks scaled to the closed unit interval."""
    count = values.size
    if count == 1:
        return np.full(1, 0.5, dtype=np.float64)
    order = np.argsort(values, kind="stable")
    sorted_values = values[order]
    ranks = np.empty(count, dtype=np.float64)
    start = 0
    while start < count:
        stop = start + 1
        while stop < count and sorted_values[stop] == sorted_values[start]:
            stop += 1
        ranks[order[start:stop]] = (start + stop - 1) / (2.0 * (count - 1))
        start = stop
    return ranks


def build_marginal_diagnostic_vector(trace: object, window: int) -> MarginalDiagnosticVector:
    """Build a fixed, unitless six-feature vector and equal-group rank fusion.

    The directions encode the hypothesized half-stabilizer signature: low absolute
    time mean, high oscillation magnitude, frequent sign flips, and small lag-two
    residual. No support labels or fitted weights enter the construction.
    """
    features = marginal_dynamics_features(trace, window)
    feature_names = tuple(features)
    raw = np.column_stack([features[name] for name in feature_names])
    directed = np.column_stack([_percentile_ranks(raw[:, index]) for index in range(raw.shape[1])])
    directed[:, 0] = 1.0 - directed[:, 0]
    directed[:, 5] = 1.0 - directed[:, 5]
    groups = np.column_stack(
        [
            directed[:, 0],
            directed[:, 1:4].mean(axis=1),
            directed[:, 4:6].mean(axis=1),
        ]
    )
    composite = groups.mean(axis=1)
    for array in (raw, directed, groups, composite):
        array.setflags(write=False)
    return MarginalDiagnosticVector(
        feature_names=feature_names,
        raw=raw,
        directed_percentiles=directed,
        group_names=("ambiguity", "oscillation", "periodicity"),
        group_scores=groups,
        composite=composite,
    )


def rank_support_score(score: object, support: object, *, tolerance: float = 1e-12) -> SupportRanking:
    """Evaluate descending score order against a known qubit support."""
    values = np.asarray(score, dtype=np.float64)
    indices = np.asarray(support, dtype=np.int64)
    if values.ndim != 1 or not np.all(np.isfinite(values)):
        raise ValueError("score must be a finite one-dimensional array")
    if indices.ndim != 1 or indices.size == 0 or np.unique(indices).size != indices.size:
        raise ValueError("support must contain unique qubit indices")
    if np.any(indices < 0) or np.any(indices >= values.size) or indices.size == values.size:
        raise ValueError("support must be a nonempty proper subset of the score")
    mask = np.zeros(values.size, dtype=bool)
    mask[indices] = True
    outside = np.flatnonzero(~mask)
    order = np.lexsort((np.arange(values.size), -values))
    top = order[: indices.size]
    precision = float(mask[top].mean())
    pairwise = values[indices, None] - values[outside]
    auroc = float((np.count_nonzero(pairwise > tolerance) + 0.5 * np.count_nonzero(np.abs(pairwise) <= tolerance)) / pairwise.size)
    support_minimum = float(values[indices].min())
    outside_maximum = float(values[outside].max())
    margin = support_minimum - outside_maximum
    return SupportRanking(
        support_size=int(indices.size),
        precision_at_support_size=precision,
        auroc=auroc,
        strict_separation=bool(margin > tolerance),
        separation_margin=float(margin),
        support_mean=float(values[indices].mean()),
        outside_mean=float(values[outside].mean()),
        support_minimum=support_minimum,
        outside_maximum=outside_maximum,
        top_indices=tuple(int(index) for index in top),
    )


def evaluate_top_one_support(
    directed_score: object,
    support: object,
    *,
    tolerance: float = 1e-12,
) -> TopOneSupport:
    """Evaluate the first position of a descending, already-directed score.

    The deterministic ordering matches NumPy's stable index-first ``argmax``.
    Scores within ``tolerance`` of the maximum are also treated as tied so a
    campaign can report optimistic, conservative, and fractional tie results
    without hiding index-order effects.
    """
    values = np.asarray(directed_score, dtype=np.float64)
    indices = np.asarray(support, dtype=np.int64)
    if values.ndim != 1 or values.size == 0 or not np.all(np.isfinite(values)):
        raise ValueError("directed_score must be a nonempty finite one-dimensional array")
    if indices.ndim != 1 or indices.size == 0 or np.unique(indices).size != indices.size:
        raise ValueError("support must contain unique qubit indices")
    if np.any(indices < 0) or np.any(indices >= values.size):
        raise ValueError("support index outside score width")
    if tolerance < 0.0:
        raise ValueError("tolerance must be nonnegative")

    mask = np.zeros(values.size, dtype=bool)
    mask[indices] = True
    first_index = int(np.argmax(values))
    maximum = float(values[first_index])
    tied = np.flatnonzero(np.abs(values - maximum) <= tolerance)
    tied_support_size = int(np.count_nonzero(mask[tied]))
    tied_size = int(tied.size)
    return TopOneSupport(
        first_index=first_index,
        deterministic_hit=bool(mask[first_index]),
        tied_first_indices=tuple(int(index) for index in tied),
        tied_first_size=tied_size,
        tied_support_size=tied_support_size,
        any_tied_hit=bool(tied_support_size > 0),
        all_tied_hit=bool(tied_support_size == tied_size),
        fractional_tie_hit=float(tied_support_size / tied_size),
        chance_hit_rate=float(indices.size / values.size),
    )


def _support_summary(
    indices: NDArray[np.int64],
    mean: NDArray[np.float64],
    mean_absolute: NDArray[np.float64],
    rms: NDArray[np.float64],
    maximum: NDArray[np.float64],
    flips: NDArray[np.int64],
    period_two: NDArray[np.float64],
    lag_two: NDArray[np.float64],
) -> dict[str, float | int]:
    if indices.size == 0:
        raise ValueError("diagnostic support cannot be empty")
    return {
        "size": int(indices.size),
        "mean_abs_averaged_llr": float(np.mean(np.abs(mean[indices]))),
        "sum_abs_averaged_llr": float(np.sum(np.abs(mean[indices]))),
        "mean_averaged_abs_llr": float(np.mean(mean_absolute[indices])),
        "sum_averaged_abs_llr": float(np.sum(mean_absolute[indices])),
        "rms_deviation": float(np.sqrt(np.mean(np.square(rms[indices])))),
        "max_deviation": float(np.max(maximum[indices])),
        "mean_sign_flips": float(np.mean(flips[indices])),
        "mean_period_two_amplitude": float(np.mean(period_two[indices])),
        "mean_lag_two_residual": float(np.mean(lag_two[indices])),
    }


def diagnose_scalar_trace(
    trace: object,
    *,
    first_support: object,
    complement_support: object,
    window: int | None = None,
) -> ScalarTraceDiagnostics:
    values = np.asarray(trace, dtype=np.float64)
    if values.ndim != 2 or values.shape[0] < 1 or not np.all(np.isfinite(values)):
        raise ValueError("trace must be a finite (iterations, variables) array")
    width = values.shape[0] if window is None else int(window)
    if not 1 <= width <= values.shape[0]:
        raise ValueError("window must lie within the recorded iteration count")
    selected = values[-width:]
    mean = selected.mean(axis=0)
    mean_absolute = np.abs(selected).mean(axis=0)
    deviations = selected - mean
    rms = np.sqrt(np.mean(np.square(deviations), axis=0))
    maximum = np.max(np.abs(deviations), axis=0)
    signs = np.signbit(selected)
    flips = np.sum(signs[1:] != signs[:-1], axis=0).astype(np.int64)
    even = selected[::2]
    odd = selected[1::2]
    if odd.shape[0]:
        period_two = np.abs(even[: odd.shape[0]].mean(axis=0) - odd.mean(axis=0)) / 2.0
    else:
        period_two = np.zeros(values.shape[1], dtype=np.float64)
    if selected.shape[0] >= 3:
        lag_two = np.mean(np.abs(selected[2:] - selected[:-2]), axis=0)
    else:
        lag_two = np.zeros(values.shape[1], dtype=np.float64)
    first = np.asarray(first_support, dtype=np.int64)
    complement = np.asarray(complement_support, dtype=np.int64)
    if np.any(first < 0) or np.any(first >= values.shape[1]) or np.any(complement < 0) or np.any(complement >= values.shape[1]):
        raise ValueError("support index outside trace width")
    metrics = {
        "first": _support_summary(first, mean, mean_absolute, rms, maximum, flips, period_two, lag_two),
        "complement": _support_summary(complement, mean, mean_absolute, rms, maximum, flips, period_two, lag_two),
        "union": _support_summary(
            np.unique(np.concatenate([first, complement])), mean, mean_absolute, rms, maximum, flips, period_two, lag_two
        ),
    }
    frozen_arrays = [mean, mean_absolute, rms, maximum, flips, period_two, lag_two]
    for array in frozen_arrays:
        array.setflags(write=False)
    return ScalarTraceDiagnostics(
        window_start=values.shape[0] - width + 1,
        window_stop=values.shape[0],
        temporal_mean=mean,
        temporal_mean_absolute=mean_absolute,
        rms_deviation=rms,
        max_deviation=maximum,
        sign_flips=flips,
        period_two_amplitude=period_two,
        lag_two_residual=lag_two,
        support_metrics=metrics,
    )


def bp4_projections(
    posterior_log_trace: object,
    stabilizer: object,
) -> dict[str, NDArray[np.float64]]:
    """Project authoritative four-state beliefs into named scalar diagnostics."""
    trace = np.asarray(posterior_log_trace, dtype=np.float64)
    stabilizer_pauli = np.asarray(stabilizer, dtype=np.uint8)
    if trace.ndim != 3 or trace.shape[2] != 4 or stabilizer_pauli.shape != (trace.shape[1],):
        raise ValueError("expected (iterations, qubits, 4) trace and matching stabilizer")
    if np.any(stabilizer_pauli > 3):
        raise ValueError("invalid stabilizer Pauli")
    rows = np.arange(trace.shape[0])[:, None]
    qubits = np.arange(trace.shape[1])[None, :]
    directional = trace[:, :, 0] - trace[rows, qubits, stabilizer_pauli[None, :]]
    maximum = np.max(trace[:, :, 1:], axis=2)
    any_error_log = maximum + np.log(np.exp(trace[:, :, 1:] - maximum[:, :, None]).sum(axis=2))
    any_error_llr = trace[:, :, 0] - any_error_log
    probabilities = np.exp(trace)
    entropy = -np.sum(probabilities * trace, axis=2)
    projected = {
        "identity_vs_stabilizer_pauli": directional,
        "identity_vs_any_error_llr": any_error_llr,
        "pauli_entropy": entropy,
    }
    for array in projected.values():
        array.setflags(write=False)
    return projected


def bp4_sector_llr(posterior_log_trace: object, sector: str) -> NDArray[np.float64]:
    """Project BP4 beliefs to the binary X- or Z-error component LLR.

    The BP4 state order is I/X/Z/Y.  X-component absence/presence therefore
    compares (I,Z) with (X,Y), while Z compares (I,X) with (Z,Y).
    """
    trace = np.asarray(posterior_log_trace, dtype=np.float64)
    if trace.ndim != 3 or trace.shape[2] != 4 or not np.all(np.isfinite(trace)):
        raise ValueError("expected a finite (iterations, qubits, 4) BP4 trace")
    normalized_sector = sector.lower()
    if normalized_sector == "x":
        absent, present = (0, 2), (1, 3)
    elif normalized_sector == "z":
        absent, present = (0, 1), (2, 3)
    else:
        raise ValueError("sector must be 'x' or 'z'")

    def logsumexp_pair(indices: tuple[int, int]) -> NDArray[np.float64]:
        values = trace[:, :, indices]
        maximum = np.max(values, axis=2)
        return maximum + np.log(np.exp(values - maximum[:, :, None]).sum(axis=2))

    llr = logsumexp_pair(absent) - logsumexp_pair(present)
    llr.setflags(write=False)
    return llr
