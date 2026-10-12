"""Batched fixed-iteration BP kernels for exhaustive syndrome campaigns."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from .bp import binary_channel_llr
from .bp4 import depolarizing_log_prior
from .graph import prepare_binary_graph, prepare_pauli_graph


@dataclass(frozen=True)
class BatchedTraceResult:
    trace: NDArray[np.float64]
    first_syndrome_match: NDArray[np.int64]
    final_syndrome_match: NDArray[np.bool_]
    clipped_events: NDArray[np.int64]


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
        observed = np.zeros_like(targets)
        for check in range(graph.check_count):
            observed[:, check] = hard[:, graph.edge_var[graph.check_edges(check)]].sum(axis=1) & 1
        matches = np.all(observed == targets, axis=1)
        first_match[(first_match < 0) & matches] = iteration + 1
        final_match = matches

        raw_next = posterior[:, graph.edge_var] - check_messages
        clipped_next = np.clip(raw_next, -clip, clip)
        clipped_iteration += np.count_nonzero(clipped_next != raw_next, axis=1)
        incoming = clipped_next
        clipped_total += clipped_iteration

    return BatchedTraceResult(traces, first_match, final_match, clipped_total)


def _logaddexp_selected(values: NDArray[np.float64], first: int, second: int) -> NDArray[np.float64]:
    return np.logaddexp(values[:, :, first], values[:, :, second])


def batched_bp4_traces(
    check_matrix: object,
    syndromes: object,
    *,
    error_rate: float = 0.05,
    iterations: int = 20,
    clip: float = 50.0,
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
        clipped_total += clipped_iteration

    return BatchedTraceResult(traces, first_match, final_match, clipped_total)
