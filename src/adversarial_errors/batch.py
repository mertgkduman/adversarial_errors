"""Batched fixed-iteration BP kernels for exhaustive syndrome campaigns."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from .bp import binary_channel_llr
from .bp4 import depolarizing_log_prior
from .graph import prepare_binary_graph, prepare_pauli_graph


@dataclass(frozen=True)
class LiteratureBatchDiagnostics:
    """Message-level per-variable diagnostics retained by the literature campaign."""

    message_sign_changes: NDArray[np.float64]
    hard_decision_flip_count: NDArray[np.int64]
    rewinding_score: NDArray[np.float64]


@dataclass(frozen=True)
class BatchedTraceResult:
    trace: NDArray[np.float64]
    first_syndrome_match: NDArray[np.int64]
    final_syndrome_match: NDArray[np.bool_]
    clipped_events: NDArray[np.int64]
    literature: LiteratureBatchDiagnostics | None = None


def _normalized_rows(values: NDArray[np.float64]) -> NDArray[np.float64]:
    maxima = np.max(values, axis=1, keepdims=True)
    return np.divide(values, maxima, out=np.zeros_like(values), where=maxima > 0.0)


def _sector_llr(values: NDArray[np.float64], sector: str) -> NDArray[np.float64]:
    if sector == "x":
        absent, present = (0, 2), (1, 3)
    elif sector == "z":
        absent, present = (0, 1), (2, 3)
    else:
        raise ValueError("diagnostic_sector must be 'x' or 'z'")
    return np.logaddexp(values[..., absent[0]], values[..., absent[1]]) - np.logaddexp(
        values[..., present[0]], values[..., present[1]]
    )


def _validate_syndromes(syndromes: object, checks: int) -> NDArray[np.uint8]:
    values = np.asarray(syndromes, dtype=np.uint8)
    if values.ndim != 2 or values.shape[1] != checks or np.any(values > 1):
        raise ValueError("syndromes must be a binary (batch, checks) array")
    return values


def batched_binary_traces(
    check_matrix: object,
    syndromes: object,
    *,
    error_rate: float = 0.05,
    iterations: int = 20,
    clip: float = 50.0,
    collect_literature_diagnostics: bool = False,
) -> BatchedTraceResult:
    """Run parallel-schedule binary BP for a batch of independent syndromes."""
    if iterations < 1 or clip <= 0:
        raise ValueError("iterations and clip must be positive")
    graph = prepare_binary_graph(check_matrix)
    targets = _validate_syndromes(syndromes, graph.check_count)
    batch = targets.shape[0]
    prior = binary_channel_llr(error_rate, graph.variable_count)
    incoming = np.broadcast_to(prior[graph.edge_var], (batch, graph.edge_count)).copy()
    traces = np.empty((batch, iterations, graph.variable_count), dtype=np.float64)
    first_match = np.full(batch, -1, dtype=np.int64)
    final_match = np.zeros(batch, dtype=bool)
    clipped_total = np.zeros(batch, dtype=np.int64)
    epsilon = np.finfo(np.float64).eps
    if collect_literature_diagnostics:
        previous_hard = np.zeros((batch, graph.variable_count), dtype=bool)
        hard_flips = np.zeros((batch, graph.variable_count), dtype=np.int64)
        message_flips = np.zeros((batch, graph.edge_count), dtype=np.int64)

    for iteration in range(iterations):
        check_messages = np.zeros((batch, graph.edge_count), dtype=np.float64)
        clipped_iteration = np.zeros(batch, dtype=np.int64)
        for check in range(graph.check_count):
            edges = graph.check_edges(check)
            values = np.tanh(np.clip(incoming[:, edges], -clip, clip) / 2.0)
            sign = np.where(targets[:, check] != 0, -1.0, 1.0)
            for local_index, edge in enumerate(edges):
                others = np.delete(values, local_index, axis=1)
                product = (np.prod(others, axis=1) if others.shape[1] else np.ones(batch)) * sign
                bounded = np.clip(product, -1.0 + epsilon, 1.0 - epsilon)
                clipped_iteration += bounded != product
                raw = 2.0 * np.arctanh(bounded)
                clipped_value = np.clip(raw, -clip, clip)
                clipped_iteration += clipped_value != raw
                check_messages[:, edge] = clipped_value

        posterior = np.broadcast_to(prior, (batch, graph.variable_count)).copy()
        for variable in range(graph.variable_count):
            posterior[:, variable] += check_messages[:, graph.variable_edges(variable)].sum(axis=1)
        traces[:, iteration] = posterior
        hard = posterior < 0.0
        if collect_literature_diagnostics:
            hard_flips += hard != previous_hard
            previous_hard = hard
        observed = np.zeros_like(targets)
        for check in range(graph.check_count):
            observed[:, check] = hard[:, graph.edge_var[graph.check_edges(check)]].sum(axis=1) & 1
        matches = np.all(observed == targets, axis=1)
        first_match[(first_match < 0) & matches] = iteration + 1
        final_match = matches

        raw_next = posterior[:, graph.edge_var] - check_messages
        clipped_next = np.clip(raw_next, -clip, clip)
        clipped_iteration += np.count_nonzero(clipped_next != raw_next, axis=1)
        if collect_literature_diagnostics:
            message_flips += np.signbit(clipped_next) != np.signbit(incoming)
        incoming = clipped_next
        clipped_total += clipped_iteration

    literature = None
    if collect_literature_diagnostics:
        residual = observed != targets
        unsatisfied = np.zeros((batch, graph.variable_count), dtype=np.float64)
        disagreement = np.zeros_like(unsatisfied)
        posterior_sign = np.sign(posterior)
        for check in range(graph.check_count):
            edges = graph.check_edges(check)
            variables = graph.edge_var[edges]
            active = residual[:, check, None]
            unsatisfied[:, variables] += active
            disagreement[:, variables] += active * np.maximum(
                0.0, -posterior_sign[:, variables] * check_messages[:, edges]
            )
        oscillation = hard_flips.astype(np.float64)
        numerator = (
            0.5 * _normalized_rows(unsatisfied)
            + 0.3 * _normalized_rows(disagreement)
            + 0.2 * _normalized_rows(oscillation)
        )
        reliability = _normalized_rows(np.abs(posterior))
        variable_message_flips = np.zeros_like(unsatisfied)
        for variable in range(graph.variable_count):
            edges = graph.variable_edges(variable)
            variable_message_flips[:, variable] = message_flips[:, edges].mean(axis=1)
        literature = LiteratureBatchDiagnostics(
            message_sign_changes=variable_message_flips,
            hard_decision_flip_count=hard_flips,
            rewinding_score=numerator / (reliability + 1e-12),
        )
    return BatchedTraceResult(traces, first_match, final_match, clipped_total, literature)


def _logaddexp_selected(values: NDArray[np.float64], first: int, second: int) -> NDArray[np.float64]:
    return np.logaddexp(values[:, :, first], values[:, :, second])


def batched_bp4_traces(
    check_matrix: object,
    syndromes: object,
    *,
    error_rate: float = 0.05,
    iterations: int = 20,
    clip: float = 50.0,
    collect_literature_diagnostics: bool = False,
    diagnostic_sector: str | None = None,
) -> BatchedTraceResult:
    """Run parallel-schedule BP4 for a batch of independent syndromes."""
    if iterations < 1 or clip <= 0:
        raise ValueError("iterations and clip must be positive")
    graph = prepare_pauli_graph(check_matrix)
    targets = _validate_syndromes(syndromes, graph.check_count)
    batch = targets.shape[0]
    prior = depolarizing_log_prior(error_rate, graph.variable_count)
    prior -= np.logaddexp.reduce(prior, axis=1)[:, None]
    incoming = np.broadcast_to(prior[graph.edge_var], (batch, graph.edge_count, 4)).copy()
    traces = np.empty((batch, iterations, graph.variable_count, 4), dtype=np.float64)
    first_match = np.full(batch, -1, dtype=np.int64)
    final_match = np.zeros(batch, dtype=bool)
    clipped_total = np.zeros(batch, dtype=np.int64)
    epsilon = np.finfo(np.float64).eps
    anti_table = np.zeros((4, 4), dtype=bool)
    for local in range(4):
        for candidate in range(4):
            local_x, local_z = local & 1, (local >> 1) & 1
            candidate_x, candidate_z = candidate & 1, (candidate >> 1) & 1
            anti_table[local, candidate] = bool((local_x * candidate_z + local_z * candidate_x) & 1)
    edge_anti = anti_table[graph.edge_local]
    state_sign = np.where(edge_anti, -0.5, 0.5)
    if collect_literature_diagnostics:
        if diagnostic_sector not in {"x", "z"}:
            raise ValueError("diagnostic_sector is required when literature diagnostics are collected")
        previous_hard = np.zeros((batch, graph.variable_count), dtype=bool)
        hard_flips = np.zeros((batch, graph.variable_count), dtype=np.int64)
        message_flips = np.zeros((batch, graph.edge_count), dtype=np.int64)
        previous_sector_messages = _sector_llr(incoming, diagnostic_sector)
        local_checks = np.asarray(check_matrix, dtype=np.uint8)
        opposing_pauli = 2 if diagnostic_sector == "x" else 1
        sensitive_checks = np.array(
            [bool(np.any(row) and np.all(row[row != 0] == opposing_pauli)) for row in local_checks],
            dtype=bool,
        )
        if not np.any(sensitive_checks):
            raise ValueError("BP4 sector diagnostics require pure opposing CSS checks")

    for iteration in range(iterations):
        scalar_incoming = np.empty((batch, graph.edge_count), dtype=np.float64)
        for local_pauli in (1, 2, 3):
            edges = np.flatnonzero(graph.edge_local == local_pauli)
            if not edges.size:
                continue
            if local_pauli == 1:
                commute, anti = (0, 1), (2, 3)
            elif local_pauli == 2:
                commute, anti = (0, 2), (1, 3)
            else:
                commute, anti = (0, 3), (1, 2)
            selected = incoming[:, edges]
            scalar_incoming[:, edges] = _logaddexp_selected(selected, *commute) - _logaddexp_selected(selected, *anti)

        check_messages = np.zeros((batch, graph.edge_count), dtype=np.float64)
        clipped_iteration = np.zeros(batch, dtype=np.int64)
        for check in range(graph.check_count):
            edges = graph.check_edges(check)
            values = np.tanh(np.clip(scalar_incoming[:, edges], -clip, clip) / 2.0)
            sign = np.where(targets[:, check] != 0, -1.0, 1.0)
            for local_index, edge in enumerate(edges):
                others = np.delete(values, local_index, axis=1)
                product = (np.prod(others, axis=1) if others.shape[1] else np.ones(batch)) * sign
                bounded = np.clip(product, -1.0 + epsilon, 1.0 - epsilon)
                clipped_iteration += bounded != product
                raw = 2.0 * np.arctanh(bounded)
                clipped_value = np.clip(raw, -clip, clip)
                clipped_iteration += clipped_value != raw
                check_messages[:, edge] = clipped_value

        posterior = np.broadcast_to(prior, (batch, graph.variable_count, 4)).copy()
        for variable in range(graph.variable_count):
            edges = graph.variable_edges(variable)
            posterior[:, variable] += np.sum(
                check_messages[:, edges, None] * state_sign[edges][None, :, :], axis=1
            )
        posterior -= np.logaddexp.reduce(posterior, axis=2)[:, :, None]
        traces[:, iteration] = posterior
        hard = np.argmax(posterior, axis=2).astype(np.uint8)
        if collect_literature_diagnostics:
            sector_posterior = _sector_llr(posterior, diagnostic_sector)
            sector_hard = sector_posterior < 0.0
            hard_flips += sector_hard != previous_hard
            previous_hard = sector_hard
        observed = np.zeros_like(targets)
        for check in range(graph.check_count):
            edges = graph.check_edges(check)
            local = graph.edge_local[edges]
            candidates = hard[:, graph.edge_var[edges]]
            observed[:, check] = np.take_along_axis(anti_table[local][None, :, :], candidates[:, :, None], axis=2)[:, :, 0].sum(axis=1) & 1
        matches = np.all(observed == targets, axis=1)
        first_match[(first_match < 0) & matches] = iteration + 1
        final_match = matches

        edge_contribution = check_messages[:, :, None] * state_sign[None, :, :]
        incoming = posterior[:, graph.edge_var] - edge_contribution
        incoming -= np.logaddexp.reduce(incoming, axis=2)[:, :, None]
        if collect_literature_diagnostics:
            sector_messages = _sector_llr(incoming, diagnostic_sector)
            message_flips += np.signbit(sector_messages) != np.signbit(previous_sector_messages)
            previous_sector_messages = sector_messages
        clipped_total += clipped_iteration

    literature = None
    if collect_literature_diagnostics:
        residual = (observed != targets) & sensitive_checks[None, :]
        unsatisfied = np.zeros((batch, graph.variable_count), dtype=np.float64)
        disagreement = np.zeros_like(unsatisfied)
        posterior_sign = np.sign(sector_posterior)
        for check in np.flatnonzero(sensitive_checks):
            edges = graph.check_edges(int(check))
            variables = graph.edge_var[edges]
            active = residual[:, check, None]
            unsatisfied[:, variables] += active
            disagreement[:, variables] += active * np.maximum(
                0.0, -posterior_sign[:, variables] * check_messages[:, edges]
            )
        oscillation = hard_flips.astype(np.float64)
        numerator = (
            0.5 * _normalized_rows(unsatisfied)
            + 0.3 * _normalized_rows(disagreement)
            + 0.2 * _normalized_rows(oscillation)
        )
        reliability = _normalized_rows(np.abs(sector_posterior))
        variable_message_flips = np.zeros_like(unsatisfied)
        for variable in range(graph.variable_count):
            edges = graph.variable_edges(variable)
            variable_message_flips[:, variable] = message_flips[:, edges].mean(axis=1)
        literature = LiteratureBatchDiagnostics(
            message_sign_changes=variable_message_flips,
            hard_decision_flip_count=hard_flips,
            rewinding_score=numerator / (reliability + 1e-12),
        )
    return BatchedTraceResult(traces, first_match, final_match, clipped_total, literature)
