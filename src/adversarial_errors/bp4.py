"""Quaternary I/X/Z/Y belief propagation with complete belief traces."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import numpy as np
from numpy.typing import NDArray

from .algebra import pauli_syndrome, pauli_x, pauli_z, stable_array_hash
from .graph import PreparedGraph, prepare_pauli_graph

TraceMode = Literal["off", "aggregate", "full"]


def _frozen(array: object, dtype: object | None = None) -> np.ndarray:
    result = np.asarray(array, dtype=dtype).copy()
    result.setflags(write=False)
    return result


def _logsumexp(values: NDArray[np.float64]) -> float:
    maximum = float(np.max(values))
    return maximum + float(np.log(np.exp(values - maximum).sum()))


def _normalize_log(values: NDArray[np.float64]) -> NDArray[np.float64]:
    return values - _logsumexp(values)


def _anticommutes(local_pauli: int) -> NDArray[np.bool_]:
    candidates = np.arange(4, dtype=np.uint8)
    local = np.full(4, local_pauli, dtype=np.uint8)
    return ((pauli_x(candidates) * pauli_z(local) + pauli_z(candidates) * pauli_x(local)) & 1).astype(bool)


@dataclass(frozen=True)
class BP4Config:
    iterations: int = 20
    clip: float = 50.0
    damping: float = 0.0
    trace_mode: TraceMode = "full"
    max_trace_bytes: int = 512 * 1024 * 1024

    def __post_init__(self) -> None:
        if self.iterations < 1:
            raise ValueError("iterations must be positive")
        if self.clip <= 0:
            raise ValueError("clip must be positive")
        if not 0.0 <= self.damping < 1.0:
            raise ValueError("damping must be in [0, 1)")
        if self.trace_mode not in {"off", "aggregate", "full"}:
            raise ValueError("trace_mode must be off, aggregate, or full")


@dataclass(frozen=True)
class BP4State:
    iteration: int
    variable_to_check: NDArray[np.float64]
    check_to_variable: NDArray[np.float64]


@dataclass(frozen=True)
class BP4Snapshot:
    iteration: int
    posterior_log_weights: NDArray[np.float64]
    hard_decision: NDArray[np.uint8]
    syndrome: NDArray[np.uint8]
    syndrome_match: bool
    clipped_events: int


@dataclass(frozen=True)
class BP4Result:
    final_state: BP4State
    final_snapshot: BP4Snapshot
    first_syndrome_match: int | None
    trace: NDArray[np.float64] | None
    posterior_log_mean: NDArray[np.float64] | None
    graph_hash: str
    config_hash: str
    clipped_events: int


def depolarizing_log_prior(error_rate: float, variable_count: int) -> NDArray[np.float64]:
    if not 0 < error_rate < 1:
        raise ValueError("error_rate must be strictly between zero and one")
    probabilities = np.array([1.0 - error_rate, error_rate / 3.0, error_rate / 3.0, error_rate / 3.0])
    return np.tile(np.log(probabilities), (variable_count, 1))


def _validated_prior(log_prior: object, variables: int) -> NDArray[np.float64]:
    prior = np.asarray(log_prior, dtype=np.float64)
    if prior.shape != (variables, 4) or not np.all(np.isfinite(prior)):
        raise ValueError("log_prior must be a finite (variables, 4) array in I/X/Z/Y order")
    return np.stack([_normalize_log(row) for row in prior])


def initial_bp4_state(graph: PreparedGraph, log_prior: object) -> BP4State:
    prior = _validated_prior(log_prior, graph.variable_count)
    return BP4State(
        iteration=0,
        variable_to_check=_frozen(prior[graph.edge_var]),
        check_to_variable=_frozen(np.zeros(graph.edge_count, dtype=np.float64)),
    )


def bp4_step(
    graph: PreparedGraph,
    syndrome: object,
    log_prior: object,
    state: BP4State,
    *,
    clip: float = 50.0,
    damping: float = 0.0,
) -> tuple[BP4State, BP4Snapshot]:
    target = np.asarray(syndrome, dtype=np.uint8)
    prior = _validated_prior(log_prior, graph.variable_count)
    if target.shape != (graph.check_count,) or np.any(target > 1):
        raise ValueError("syndrome shape does not match graph")
    incoming = np.asarray(state.variable_to_check, dtype=np.float64)
    previous_check = np.asarray(state.check_to_variable, dtype=np.float64)
    if incoming.shape != (graph.edge_count, 4) or previous_check.shape != (graph.edge_count,):
        raise ValueError("state does not match graph")
    if not 0.0 <= damping < 1.0:
        raise ValueError("damping must be in [0, 1)")
    scalar_incoming = np.zeros(graph.edge_count, dtype=np.float64)
    clipped_events = 0
    for edge in range(graph.edge_count):
        anti = _anticommutes(int(graph.edge_local[edge]))
        scalar_incoming[edge] = _logsumexp(incoming[edge, ~anti]) - _logsumexp(incoming[edge, anti])
    check_messages = np.zeros(graph.edge_count, dtype=np.float64)
    epsilon = np.finfo(np.float64).eps
    for check in range(graph.check_count):
        edges = graph.check_edges(check)
        values = np.tanh(np.clip(scalar_incoming[edges], -clip, clip) / 2.0)
        for local_index, edge in enumerate(edges):
            others = np.delete(values, local_index)
            product = float(np.prod(others)) if others.size else 1.0
            product *= -1.0 if target[check] else 1.0
            bounded = float(np.clip(product, -1.0 + epsilon, 1.0 - epsilon))
            if bounded != product:
                clipped_events += 1
            raw = 2.0 * np.arctanh(bounded)
            clipped = float(np.clip(raw, -clip, clip))
            if clipped != raw:
                clipped_events += 1
            check_messages[edge] = clipped if damping == 0.0 else (1.0 - damping) * clipped + damping * previous_check[edge]

    posterior = prior.copy()
    for variable in range(graph.variable_count):
        for edge in graph.variable_edges(variable):
            anti = _anticommutes(int(graph.edge_local[edge]))
            posterior[variable, ~anti] += 0.5 * check_messages[edge]
            posterior[variable, anti] -= 0.5 * check_messages[edge]
        posterior[variable] = _normalize_log(posterior[variable])
    hard = np.argmax(posterior, axis=1).astype(np.uint8)
    observed = pauli_syndrome_from_graph(graph, hard)

    next_messages = np.empty((graph.edge_count, 4), dtype=np.float64)
    for variable in range(graph.variable_count):
        edges = graph.variable_edges(variable)
        for destination in edges:
            scores = prior[variable].copy()
            for edge in edges:
                if edge == destination:
                    continue
                anti = _anticommutes(int(graph.edge_local[edge]))
                scores[~anti] += 0.5 * check_messages[edge]
                scores[anti] -= 0.5 * check_messages[edge]
            normalized = _normalize_log(scores)
            next_messages[destination] = (
                normalized
                if damping == 0.0
                else _normalize_log((1.0 - damping) * normalized + damping * incoming[destination])
            )
    next_state = BP4State(
        iteration=state.iteration + 1,
        variable_to_check=_frozen(next_messages),
        check_to_variable=_frozen(check_messages),
    )
    snapshot = BP4Snapshot(
        iteration=next_state.iteration,
        posterior_log_weights=_frozen(posterior),
        hard_decision=_frozen(hard),
        syndrome=_frozen(observed),
        syndrome_match=bool(np.array_equal(observed, target)),
        clipped_events=clipped_events,
    )
    return next_state, snapshot


def pauli_syndrome_from_graph(graph: PreparedGraph, error: object) -> NDArray[np.uint8]:
    paulis = np.asarray(error, dtype=np.uint8)
    if paulis.shape != (graph.variable_count,) or np.any(paulis > 3):
        raise ValueError("error shape does not match graph")
    syndrome = np.zeros(graph.check_count, dtype=np.uint8)
    for check in range(graph.check_count):
        edges = graph.check_edges(check)
        local = graph.edge_local[edges]
        candidates = paulis[graph.edge_var[edges]]
        anti = (pauli_x(local) * pauli_z(candidates) + pauli_z(local) * pauli_x(candidates)) & 1
        syndrome[check] = int(anti.sum()) & 1
    return syndrome


def run_bp4(
    check_matrix: object,
    syndrome: object,
    *,
    error_rate: float | None = 0.05,
    log_prior: object | None = None,
    config: BP4Config | None = None,
) -> BP4Result:
    checks = np.asarray(check_matrix, dtype=np.uint8)
    graph = prepare_pauli_graph(checks)
    resolved = config or BP4Config()
    prior = depolarizing_log_prior(error_rate, graph.variable_count) if log_prior is None else _validated_prior(log_prior, graph.variable_count)
    required_bytes = resolved.iterations * graph.variable_count * 4 * np.dtype(np.float64).itemsize
    if resolved.trace_mode == "full" and required_bytes > resolved.max_trace_bytes:
        raise MemoryError(f"BP4 trace requires {required_bytes} bytes, budget is {resolved.max_trace_bytes}")
    state = initial_bp4_state(graph, prior)
    traces: list[NDArray[np.float64]] = []
    probability_sum = np.zeros((graph.variable_count, 4), dtype=np.float64)
    first_match: int | None = None
    total_clipped = 0
    final_snapshot: BP4Snapshot | None = None
    for _ in range(resolved.iterations):
        state, snapshot = bp4_step(
            graph,
            syndrome,
            prior,
            state,
            clip=resolved.clip,
            damping=resolved.damping,
        )
        final_snapshot = snapshot
        total_clipped += snapshot.clipped_events
        if snapshot.syndrome_match and first_match is None:
            first_match = snapshot.iteration
        if resolved.trace_mode == "full":
            traces.append(snapshot.posterior_log_weights)
        if resolved.trace_mode in {"aggregate", "full"}:
            probability_sum += np.exp(snapshot.posterior_log_weights)
    assert final_snapshot is not None
    trace = _frozen(np.stack(traces)) if traces else None
    mean_log = None
    if resolved.trace_mode in {"aggregate", "full"}:
        mean_prob = probability_sum / resolved.iterations
        mean_log = _frozen(np.log(mean_prob))
    config_hash = stable_array_hash(
        prior,
        np.asarray(syndrome, dtype=np.uint8),
        labels=("bp4-v2", str(resolved.iterations), str(resolved.clip), str(resolved.damping)),
    )
    return BP4Result(
        final_state=state,
        final_snapshot=final_snapshot,
        first_syndrome_match=first_match,
        trace=trace,
        posterior_log_mean=mean_log,
        graph_hash=graph.graph_hash,
        config_hash=config_hash,
        clipped_events=total_clipped,
    )
