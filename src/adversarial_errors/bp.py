"""Parallel-schedule binary product-sum belief propagation with trace retention."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import numpy as np
from numpy.typing import NDArray

from .algebra import binary_matrix, binary_syndrome, stable_array_hash
from .graph import PreparedGraph, prepare_binary_graph

TraceMode = Literal["off", "aggregate", "full"]


def _frozen(array: object, dtype: object | None = None) -> np.ndarray:
    result = np.asarray(array, dtype=dtype).copy()
    result.setflags(write=False)
    return result


@dataclass(frozen=True)
class BinaryBPConfig:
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
class BinaryBPState:
    iteration: int
    variable_to_check: NDArray[np.float64]
    check_to_variable: NDArray[np.float64]


@dataclass(frozen=True)
class BinaryBPSnapshot:
    iteration: int
    posterior_llr: NDArray[np.float64]
    hard_decision: NDArray[np.uint8]
    syndrome: NDArray[np.uint8]
    syndrome_match: bool
    clipped_events: int


@dataclass(frozen=True)
class BinaryBPResult:
    final_state: BinaryBPState
    final_snapshot: BinaryBPSnapshot
    first_syndrome_match: int | None
    trace: NDArray[np.float64] | None
    posterior_mean: NDArray[np.float64] | None
    graph_hash: str
    config_hash: str
    clipped_events: int


def binary_channel_llr(error_rate: float, variable_count: int) -> NDArray[np.float64]:
    if not 0 < error_rate < 1:
        raise ValueError("error_rate must be strictly between zero and one")
    return np.full(variable_count, np.log((1.0 - error_rate) / error_rate), dtype=np.float64)


def initial_binary_state(graph: PreparedGraph, channel_llr: object) -> BinaryBPState:
    prior = np.asarray(channel_llr, dtype=np.float64)
    if prior.shape != (graph.variable_count,) or not np.all(np.isfinite(prior)):
        raise ValueError("channel_llr must be a finite vector matching the graph")
    return BinaryBPState(
        iteration=0,
        variable_to_check=_frozen(prior[graph.edge_var]),
        check_to_variable=_frozen(np.zeros(graph.edge_count, dtype=np.float64)),
    )


def binary_bp_step(
    graph: PreparedGraph,
    syndrome: object,
    channel_llr: object,
    state: BinaryBPState,
    *,
    clip: float = 50.0,
    damping: float = 0.0,
) -> tuple[BinaryBPState, BinaryBPSnapshot]:
    target = binary_matrix(syndrome, ndim=1)
    prior = np.asarray(channel_llr, dtype=np.float64)
    if target.shape != (graph.check_count,) or prior.shape != (graph.variable_count,):
        raise ValueError("syndrome or prior shape does not match graph")
    incoming = np.asarray(state.variable_to_check, dtype=np.float64)
    previous_check = np.asarray(state.check_to_variable, dtype=np.float64)
    if incoming.shape != (graph.edge_count,) or previous_check.shape != (graph.edge_count,):
        raise ValueError("state does not match graph")
    if not 0.0 <= damping < 1.0:
        raise ValueError("damping must be in [0, 1)")
    check_messages = np.zeros(graph.edge_count, dtype=np.float64)
    clipped_events = 0
    epsilon = np.finfo(np.float64).eps
    for check in range(graph.check_count):
        edges = graph.check_edges(check)
        tanh_values = np.tanh(np.clip(incoming[edges], -clip, clip) / 2.0)
        for local_index, edge in enumerate(edges):
            others = np.delete(tanh_values, local_index)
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
        posterior[variable] += float(check_messages[graph.variable_edges(variable)].sum())
    hard = (posterior < 0.0).astype(np.uint8)
    observed_syndrome = binary_syndrome_from_graph(graph, hard)
    next_messages = np.empty(graph.edge_count, dtype=np.float64)
    for variable in range(graph.variable_count):
        edges = graph.variable_edges(variable)
        total = float(check_messages[edges].sum())
        for edge in edges:
            raw = prior[variable] + total - check_messages[edge]
            clipped = float(np.clip(raw, -clip, clip))
            if clipped != raw:
                clipped_events += 1
            next_messages[edge] = clipped if damping == 0.0 else (1.0 - damping) * clipped + damping * incoming[edge]
    next_state = BinaryBPState(
        iteration=state.iteration + 1,
        variable_to_check=_frozen(next_messages),
        check_to_variable=_frozen(check_messages),
    )
    snapshot = BinaryBPSnapshot(
        iteration=next_state.iteration,
        posterior_llr=_frozen(posterior),
        hard_decision=_frozen(hard),
        syndrome=_frozen(observed_syndrome),
        syndrome_match=bool(np.array_equal(observed_syndrome, target)),
        clipped_events=clipped_events,
    )
    return next_state, snapshot


def binary_syndrome_from_graph(graph: PreparedGraph, error: object) -> NDArray[np.uint8]:
    bits = binary_matrix(error, ndim=1)
    if bits.shape != (graph.variable_count,):
        raise ValueError("error shape does not match graph")
    syndrome = np.zeros(graph.check_count, dtype=np.uint8)
    for check in range(graph.check_count):
        syndrome[check] = int(bits[graph.edge_var[graph.check_edges(check)]].sum()) & 1
    return syndrome


def run_binary_bp(
    check_matrix: object,
    syndrome: object,
    *,
    error_rate: float | None = 0.05,
    channel_llr: object | None = None,
    config: BinaryBPConfig | None = None,
) -> BinaryBPResult:
    graph = prepare_binary_graph(check_matrix)
    resolved = config or BinaryBPConfig()
    prior = binary_channel_llr(error_rate, graph.variable_count) if channel_llr is None else np.asarray(channel_llr, dtype=np.float64)
    required_bytes = resolved.iterations * graph.variable_count * np.dtype(np.float64).itemsize
    if resolved.trace_mode == "full" and required_bytes > resolved.max_trace_bytes:
        raise MemoryError(f"binary trace requires {required_bytes} bytes, budget is {resolved.max_trace_bytes}")
    state = initial_binary_state(graph, prior)
    traces: list[NDArray[np.float64]] = []
    running_sum = np.zeros(graph.variable_count, dtype=np.float64)
    first_match: int | None = None
    total_clipped = 0
    final_snapshot: BinaryBPSnapshot | None = None
    for _ in range(resolved.iterations):
        state, snapshot = binary_bp_step(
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
            traces.append(snapshot.posterior_llr)
        if resolved.trace_mode in {"aggregate", "full"}:
            running_sum += snapshot.posterior_llr
    assert final_snapshot is not None
    trace = _frozen(np.stack(traces)) if traces else None
    mean = _frozen(running_sum / resolved.iterations) if resolved.trace_mode in {"aggregate", "full"} else None
    config_hash = stable_array_hash(
        prior,
        np.asarray(syndrome, dtype=np.uint8),
        labels=("binary-bp-v2", str(resolved.iterations), str(resolved.clip), str(resolved.damping)),
    )
    return BinaryBPResult(
        final_state=state,
        final_snapshot=final_snapshot,
        first_syndrome_match=first_match,
        trace=trace,
        posterior_mean=mean,
        graph_hash=graph.graph_hash,
        config_hash=config_hash,
        clipped_events=total_clipped,
    )
