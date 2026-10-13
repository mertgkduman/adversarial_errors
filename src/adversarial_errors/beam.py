"""Controlled masked-BP beam search with configurable branch diagnostics."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from .algebra import binary_matrix
from .bp import binary_channel_llr
from .diagnostics import LITERATURE_SCORE_DIRECTIONS, literature_marginal_scores
from .graph import PreparedGraph, prepare_binary_graph


@dataclass(frozen=True)
class BeamSearchConfig:
    """Fixed search budget used for branch-selector comparisons."""

    initial_iterations: int = 20
    iterations_per_round: int = 8
    max_rounds: int = 6
    beam_width: int = 8
    error_rate: float = 0.05
    clip: float = 50.0

    def __post_init__(self) -> None:
        if self.initial_iterations < 2 or self.iterations_per_round < 2:
            raise ValueError("beam diagnostic windows require at least two iterations")
        if self.max_rounds < 1 or self.beam_width < 1:
            raise ValueError("max_rounds and beam_width must be positive")
        if not 0.0 < self.error_rate < 1.0 or self.clip <= 0.0:
            raise ValueError("invalid error_rate or clip")


@dataclass(frozen=True)
class BeamSearchResult:
    selector: str
    syndrome_success: bool
    correction: NDArray[np.uint8] | None
    rounds_completed: int
    branches_evaluated: int
    selected_event_count: int
    selected_support_events: int
    terminal_fixed: tuple[tuple[int, int], ...]

    @property
    def support_hit_rate(self) -> float:
        return (
            self.selected_support_events / self.selected_event_count
            if self.selected_event_count
            else 0.0
        )


@dataclass(frozen=True)
class _MaskedRun:
    success: bool
    correction: NDArray[np.uint8] | None
    edge_messages: NDArray[np.float64]
    scores: dict[str, NDArray[np.float64]]
    path_score: float
    iterations: int


@dataclass(frozen=True)
class _Path:
    fixed: tuple[tuple[int, int], ...]
    edge_messages: NDArray[np.float64]
    next_position: int
    score: float


def _normalized(values: NDArray[np.float64]) -> NDArray[np.float64]:
    maximum = float(np.max(values)) if values.size else 0.0
    return values / maximum if maximum > 0.0 else np.zeros_like(values)


def _masked_bp(
    graph: PreparedGraph,
    syndrome: NDArray[np.uint8],
    prior: NDArray[np.float64],
    *,
    fixed: tuple[tuple[int, int], ...],
    initial_messages: NDArray[np.float64] | None,
    iterations: int,
    clip: float,
) -> _MaskedRun:
    masked = np.zeros(graph.variable_count, dtype=bool)
    fixed_values = np.zeros(graph.variable_count, dtype=np.uint8)
    for position, value in fixed:
        if position < 0 or position >= graph.variable_count or value not in (0, 1):
            raise ValueError("invalid fixed position/value pair")
        if masked[position]:
            raise ValueError("a beam path cannot fix one position twice")
        masked[position] = True
        fixed_values[position] = value

    adjusted = syndrome.copy()
    for position, value in fixed:
        if value:
            adjusted[graph.edge_check[graph.variable_edges(position)]] ^= 1

    incoming = (
        prior[graph.edge_var].copy()
        if initial_messages is None
        else np.asarray(initial_messages, dtype=np.float64).copy()
    )
    if incoming.shape != (graph.edge_count,):
        raise ValueError("initial_messages does not match the prepared graph")
    incoming[masked[graph.edge_var]] = 0.0
    traces: list[NDArray[np.float64]] = []
    previous_hard = np.zeros(graph.variable_count, dtype=bool)
    hard_flips = np.zeros(graph.variable_count, dtype=np.int64)
    message_flips = np.zeros(graph.edge_count, dtype=np.int64)
    check_messages = np.zeros(graph.edge_count, dtype=np.float64)
    observed = np.zeros(graph.check_count, dtype=np.uint8)
    epsilon = np.finfo(np.float64).eps

    for _ in range(iterations):
        check_messages.fill(0.0)
        for check in range(graph.check_count):
            edges = graph.check_edges(check)
            active = edges[~masked[graph.edge_var[edges]]]
            if not active.size:
                continue
            tanh_values = np.tanh(np.clip(incoming[active], -clip, clip) / 2.0)
            for local_index, edge in enumerate(active):
                others = np.delete(tanh_values, local_index)
                product = float(np.prod(others)) if others.size else 1.0
                if adjusted[check]:
                    product *= -1.0
                bounded = float(np.clip(product, -1.0 + epsilon, 1.0 - epsilon))
                check_messages[edge] = float(np.clip(2.0 * np.arctanh(bounded), -clip, clip))

        posterior = prior.copy()
        posterior[masked] = 0.0
        for variable in np.flatnonzero(~masked):
            posterior[variable] += float(check_messages[graph.variable_edges(int(variable))].sum())
        traces.append(posterior.copy())
        hard = (posterior < 0.0) & ~masked
        hard_flips += hard != previous_hard
        previous_hard = hard
        observed.fill(0)
        for check in range(graph.check_count):
            edges = graph.check_edges(check)
            active_variables = graph.edge_var[edges]
            observed[check] = int(hard[active_variables].sum()) & 1
        if np.array_equal(observed, adjusted):
            correction = hard.astype(np.uint8)
            correction[masked] = fixed_values[masked]
            correction.setflags(write=False)
            frozen_messages = incoming.copy()
            frozen_messages.setflags(write=False)
            empty_scores = {
                name: np.zeros(graph.variable_count, dtype=np.float64)
                for name in LITERATURE_SCORE_DIRECTIONS
            }
            return _MaskedRun(
                True,
                correction,
                frozen_messages,
                empty_scores,
                float("inf"),
                len(traces),
            )

        raw_next = posterior[graph.edge_var] - check_messages
        next_messages = np.clip(raw_next, -clip, clip)
        next_messages[masked[graph.edge_var]] = 0.0
        active_edges = ~masked[graph.edge_var]
        message_flips[active_edges] += (
            np.signbit(next_messages[active_edges]) != np.signbit(incoming[active_edges])
        )
        incoming = next_messages

    trace = np.stack(traces)
    scores = literature_marginal_scores(trace)
    residual = observed != adjusted
    unsatisfied = np.zeros(graph.variable_count, dtype=np.float64)
    disagreement = np.zeros(graph.variable_count, dtype=np.float64)
    posterior_sign = np.sign(trace[-1])
    for check in range(graph.check_count):
        if not residual[check]:
            continue
        edges = graph.check_edges(check)
        active = edges[~masked[graph.edge_var[edges]]]
        variables = graph.edge_var[active]
        unsatisfied[variables] += 1.0
        disagreement[variables] += np.maximum(
            0.0, -posterior_sign[variables] * check_messages[active]
        )
    numerator = (
        0.5 * _normalized(unsatisfied)
        + 0.3 * _normalized(disagreement)
        + 0.2 * _normalized(hard_flips.astype(np.float64))
    )
    reliability = _normalized(np.abs(trace[-1]))
    variable_message_flips = np.zeros(graph.variable_count, dtype=np.float64)
    for variable in np.flatnonzero(~masked):
        edges = graph.variable_edges(int(variable))
        active = edges[~masked[graph.edge_var[edges]]]
        if active.size:
            variable_message_flips[variable] = float(message_flips[active].mean())
    scores = {
        **scores,
        "rewinding_score": numerator / (reliability + 1e-12),
        "message_sign_changes": variable_message_flips,
        "hard_decision_flip_count": hard_flips.astype(np.float64),
    }
    signed = scores["signed_llr_accumulation"]
    unmasked = ~masked
    path_score = float(signed[unmasked].sum() / trace.shape[0])
    frozen_messages = incoming.copy()
    frozen_messages.setflags(write=False)
    for score in scores.values():
        score.setflags(write=False)
    return _MaskedRun(False, None, frozen_messages, scores, path_score, trace.shape[0])


def _select_position(
    selector: str,
    scores: dict[str, NDArray[np.float64]],
    masked: NDArray[np.bool_],
    oracle_support: NDArray[np.bool_],
) -> int:
    available = np.flatnonzero(~masked)
    if not available.size:
        raise ValueError("beam path has no unmasked positions")
    if selector == "support_oracle":
        supported = available[oracle_support[available]]
        if supported.size:
            return int(supported[0])
        selector = "signed_llr_accumulation"
    if selector not in LITERATURE_SCORE_DIRECTIONS:
        raise ValueError(f"unknown beam branch selector: {selector}")
    values = scores[selector][available]
    direction = LITERATURE_SCORE_DIRECTIONS[selector]
    target = np.min(values) if direction == "low" else np.max(values)
    return int(available[np.flatnonzero(values == target)[0]])


def run_binary_beam_search(
    check_matrix: object,
    syndrome: object,
    *,
    selector: str,
    oracle_support: object = (),
    config: BeamSearchConfig | None = None,
) -> BeamSearchResult:
    """Run the paper's masked-BP beam loop with one configurable branch score.

    Path pruning deliberately remains the paper's signed-LLR reliability sum so
    experiments isolate the causal effect of changing the branching diagnostic.
    """
    resolved = config or BeamSearchConfig()
    graph = prepare_binary_graph(check_matrix)
    target = binary_matrix(syndrome, ndim=1)
    if target.shape != (graph.check_count,):
        raise ValueError("syndrome does not match the check matrix")
    support_indices = np.asarray(oracle_support, dtype=np.int64)
    if support_indices.ndim != 1 or np.any(support_indices < 0) or np.any(support_indices >= graph.variable_count):
        raise ValueError("oracle_support contains an invalid variable")
    support_mask = np.zeros(graph.variable_count, dtype=bool)
    support_mask[support_indices] = True
    prior = binary_channel_llr(resolved.error_rate, graph.variable_count)
    seed = _masked_bp(
        graph,
        target,
        prior,
        fixed=(),
        initial_messages=None,
        iterations=resolved.initial_iterations,
        clip=resolved.clip,
    )
    if seed.success:
        return BeamSearchResult(selector, True, seed.correction, 0, 0, 0, 0, ())
    root_position = _select_position(
        selector, seed.scores, np.zeros(graph.variable_count, dtype=bool), support_mask
    )
    paths = [_Path((), seed.edge_messages, root_position, 0.0)]
    branches_evaluated = 0
    selected_events = 0
    selected_support_events = 0
    terminal_fixed: tuple[tuple[int, int], ...] = ()

    for round_index in range(1, resolved.max_rounds + 1):
        next_paths: list[_Path] = []
        for path in sorted(paths, key=lambda item: (-item.score, item.fixed)):
            selected_events += 1
            selected_support_events += int(support_mask[path.next_position])
            for value in (0, 1):
                fixed = path.fixed + ((path.next_position, value),)
                run = _masked_bp(
                    graph,
                    target,
                    prior,
                    fixed=fixed,
                    initial_messages=path.edge_messages,
                    iterations=resolved.iterations_per_round,
                    clip=resolved.clip,
                )
                branches_evaluated += 1
                terminal_fixed = fixed
                if run.success:
                    return BeamSearchResult(
                        selector,
                        True,
                        run.correction,
                        round_index,
                        branches_evaluated,
                        selected_events,
                        selected_support_events,
                        fixed,
                    )
                masked = np.zeros(graph.variable_count, dtype=bool)
                masked[[position for position, _ in fixed]] = True
                if np.all(masked):
                    continue
                next_position = _select_position(selector, run.scores, masked, support_mask)
                next_paths.append(_Path(fixed, run.edge_messages, next_position, run.path_score))
        if not next_paths:
            break
        next_paths.sort(key=lambda item: (-item.score, item.fixed, item.next_position))
        paths = next_paths[: resolved.beam_width]
        terminal_fixed = paths[0].fixed

    return BeamSearchResult(
        selector,
        False,
        None,
        resolved.max_rounds,
        branches_evaluated,
        selected_events,
        selected_support_events,
        terminal_fixed,
    )
