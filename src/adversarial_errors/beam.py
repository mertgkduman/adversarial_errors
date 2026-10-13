"""Controlled masked-BP beam search with configurable branch diagnostics."""

from __future__ import annotations

import time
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
    clip: float | None = 50.0
    update_rule: str = "sum_product"

    def __post_init__(self) -> None:
        if self.initial_iterations < 2 or self.iterations_per_round < 2:
            raise ValueError("beam diagnostic windows require at least two iterations")
        if self.max_rounds < 1 or self.beam_width < 1:
            raise ValueError("max_rounds and beam_width must be positive")
        if not 0.0 < self.error_rate < 1.0:
            raise ValueError("invalid error_rate")
        if self.clip is not None and self.clip <= 0.0:
            raise ValueError("clip must be positive or None")
        if self.update_rule not in {"sum_product", "min_sum"}:
            raise ValueError("update_rule must be 'sum_product' or 'min_sum'")

    @classmethod
    def paper_beam8(cls, error_rate: float) -> BeamSearchConfig:
        """Return the paper's beam8_230iters min-sum configuration."""
        return cls(
            initial_iterations=30,
            iterations_per_round=20,
            max_rounds=10,
            beam_width=8,
            error_rate=error_rate,
            clip=None,
            update_rule="min_sum",
        )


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
    clip: float | None,
    update_rule: str,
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
        active_edges = ~masked[graph.edge_var]
        if update_rule == "min_sum":
            magnitudes = np.where(active_edges, np.abs(incoming), np.inf)
            minimum = np.full(graph.check_count, np.inf, dtype=np.float64)
            np.minimum.at(minimum, graph.edge_check, magnitudes)
            is_unique_minimum = active_edges & (magnitudes == minimum[graph.edge_check])
            minimum_counts = np.bincount(
                graph.edge_check,
                weights=is_unique_minimum,
                minlength=graph.check_count,
            )
            second_candidates = np.where(
                is_unique_minimum & (minimum_counts[graph.edge_check] == 1.0),
                np.inf,
                magnitudes,
            )
            second_minimum = np.full(graph.check_count, np.inf, dtype=np.float64)
            np.minimum.at(second_minimum, graph.edge_check, second_candidates)
            active_degrees = np.bincount(
                graph.edge_check,
                weights=active_edges,
                minlength=graph.check_count,
            )
            use_second = is_unique_minimum & (minimum_counts[graph.edge_check] == 1.0)
            outgoing_magnitude = np.where(
                use_second,
                second_minimum[graph.edge_check],
                minimum[graph.edge_check],
            )
            outgoing_magnitude[active_degrees[graph.edge_check] <= 1.0] = 0.0
            negative_counts = np.bincount(
                graph.edge_check,
                weights=active_edges & (incoming < 0.0),
                minlength=graph.check_count,
            ).astype(np.int64)
            outgoing_negative = (
                adjusted[graph.edge_check].astype(bool)
                ^ ((negative_counts[graph.edge_check] & 1) != 0)
                ^ (incoming < 0.0)
            )
            check_messages[active_edges] = np.where(
                outgoing_negative[active_edges],
                -outgoing_magnitude[active_edges],
                outgoing_magnitude[active_edges],
            )
        else:
            for check in range(graph.check_count):
                edges = graph.check_edges(check)
                active = edges[active_edges[edges]]
                if not active.size:
                    continue
                if clip is None:
                    raise ValueError("sum-product BP requires a finite clip")
                tanh_values = np.tanh(np.clip(incoming[active], -clip, clip) / 2.0)
                for local_index, edge in enumerate(active):
                    others = np.delete(tanh_values, local_index)
                    product = float(np.prod(others)) if others.size else 1.0
                    if adjusted[check]:
                        product *= -1.0
                    bounded = float(np.clip(product, -1.0 + epsilon, 1.0 - epsilon))
                    check_messages[edge] = float(np.clip(2.0 * np.arctanh(bounded), -clip, clip))

        posterior = prior + np.bincount(
            graph.edge_var,
            weights=check_messages,
            minlength=graph.variable_count,
        )
        posterior[masked] = 0.0
        traces.append(posterior.copy())
        hard = ((posterior <= 0.0) if update_rule == "min_sum" else (posterior < 0.0)) & ~masked
        hard_flips += hard != previous_hard
        previous_hard = hard
        observed[:] = (
            np.bincount(
                graph.edge_check,
                weights=hard[graph.edge_var],
                minlength=graph.check_count,
            ).astype(np.int64)
            & 1
        ).astype(np.uint8)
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
        next_messages = raw_next if clip is None else np.clip(raw_next, -clip, clip)
        next_messages[masked[graph.edge_var]] = 0.0
        message_flips[active_edges] += (
            np.signbit(next_messages[active_edges]) != np.signbit(incoming[active_edges])
        )
        incoming = next_messages

    trace = np.stack(traces)
    scores = literature_marginal_scores(trace)
    residual = observed != adjusted
    posterior_sign = np.sign(trace[-1])
    residual_edges = active_edges & residual[graph.edge_check]
    unsatisfied = np.bincount(
        graph.edge_var,
        weights=residual_edges,
        minlength=graph.variable_count,
    )
    disagreement = np.bincount(
        graph.edge_var,
        weights=residual_edges * np.maximum(
            0.0,
            -posterior_sign[graph.edge_var] * check_messages,
        ),
        minlength=graph.variable_count,
    )
    numerator = (
        0.5 * _normalized(unsatisfied)
        + 0.3 * _normalized(disagreement)
        + 0.2 * _normalized(hard_flips.astype(np.float64))
    )
    reliability = _normalized(np.abs(trace[-1]))
    flip_sum = np.bincount(
        graph.edge_var,
        weights=message_flips * active_edges,
        minlength=graph.variable_count,
    )
    active_degree = np.bincount(
        graph.edge_var,
        weights=active_edges,
        minlength=graph.variable_count,
    )
    variable_message_flips = np.divide(
        flip_sum,
        active_degree,
        out=np.zeros(graph.variable_count, dtype=np.float64),
        where=active_degree > 0.0,
    )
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


def _continue_binary_beam_search(
    graph: PreparedGraph,
    target: NDArray[np.uint8],
    prior: NDArray[np.float64],
    seed: _MaskedRun,
    *,
    selector: str,
    support_mask: NDArray[np.bool_],
    config: BeamSearchConfig,
) -> BeamSearchResult:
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

    for round_index in range(1, config.max_rounds + 1):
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
                    iterations=config.iterations_per_round,
                    clip=config.clip,
                    update_rule=config.update_rule,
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
        paths = next_paths[: config.beam_width]
        terminal_fixed = paths[0].fixed

    return BeamSearchResult(
        selector,
        False,
        None,
        config.max_rounds,
        branches_evaluated,
        selected_events,
        selected_support_events,
        terminal_fixed,
    )


def _root_run(
    graph: PreparedGraph,
    target: NDArray[np.uint8],
    config: BeamSearchConfig,
) -> tuple[NDArray[np.float64], _MaskedRun]:
    prior = binary_channel_llr(config.error_rate, graph.variable_count)
    if config.update_rule == "min_sum":
        scale = float(np.max(np.abs(prior)))
        if scale > 0.0:
            prior = prior / scale
    return prior, _masked_bp(
        graph,
        target,
        prior,
        fixed=(),
        initial_messages=None,
        iterations=config.initial_iterations,
        clip=config.clip,
        update_rule=config.update_rule,
    )


def run_prepared_binary_beam_search(
    graph: PreparedGraph,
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
    target = binary_matrix(syndrome, ndim=1)
    if target.shape != (graph.check_count,):
        raise ValueError("syndrome does not match the check matrix")
    support_indices = np.asarray(oracle_support, dtype=np.int64)
    if support_indices.ndim != 1 or np.any(support_indices < 0) or np.any(support_indices >= graph.variable_count):
        raise ValueError("oracle_support contains an invalid variable")
    support_mask = np.zeros(graph.variable_count, dtype=bool)
    support_mask[support_indices] = True
    prior, seed = _root_run(graph, target, resolved)
    return _continue_binary_beam_search(
        graph,
        target,
        prior,
        seed,
        selector=selector,
        support_mask=support_mask,
        config=resolved,
    )


def run_prepared_binary_beam_search_many(
    graph: PreparedGraph,
    syndrome: object,
    *,
    selectors: tuple[str, ...],
    config: BeamSearchConfig,
) -> tuple[BeamSearchResult, dict[str, BeamSearchResult], dict[str, float]]:
    """Run BP once, then compare selectors from the identical root state."""
    if not selectors or len(set(selectors)) != len(selectors):
        raise ValueError("selectors must be nonempty and unique")
    if any(selector == "support_oracle" for selector in selectors):
        raise ValueError("shared-root comparisons do not support oracle branching")
    target = binary_matrix(syndrome, ndim=1)
    if target.shape != (graph.check_count,):
        raise ValueError("syndrome does not match the prepared graph")
    root_started = time.perf_counter()
    prior, seed = _root_run(graph, target, config)
    root_seconds = time.perf_counter() - root_started
    bp = BeamSearchResult(
        selector="bp30",
        syndrome_success=seed.success,
        correction=seed.correction,
        rounds_completed=0,
        branches_evaluated=0,
        selected_event_count=0,
        selected_support_events=0,
        terminal_fixed=(),
    )
    support_mask = np.zeros(graph.variable_count, dtype=bool)
    results: dict[str, BeamSearchResult] = {}
    timings = {"bp30": root_seconds}
    for selector in selectors:
        started = time.perf_counter()
        results[selector] = _continue_binary_beam_search(
            graph,
            target,
            prior,
            seed,
            selector=selector,
            support_mask=support_mask,
            config=config,
        )
        timings[selector] = root_seconds + (time.perf_counter() - started)
    return bp, results, timings


def run_binary_beam_search(
    check_matrix: object,
    syndrome: object,
    *,
    selector: str,
    oracle_support: object = (),
    config: BeamSearchConfig | None = None,
) -> BeamSearchResult:
    """Prepare a binary Tanner graph and run configurable masked-BP beam search."""
    return run_prepared_binary_beam_search(
        prepare_binary_graph(check_matrix),
        syndrome,
        selector=selector,
        oracle_support=oracle_support,
        config=config,
    )


def run_prepared_binary_bp(
    graph: PreparedGraph,
    syndrome: object,
    *,
    config: BeamSearchConfig,
) -> BeamSearchResult:
    """Run only the initial BP stage of a beam configuration."""
    target = binary_matrix(syndrome, ndim=1)
    if target.shape != (graph.check_count,):
        raise ValueError("syndrome does not match the prepared graph")
    prior = binary_channel_llr(config.error_rate, graph.variable_count)
    if config.update_rule == "min_sum":
        scale = float(np.max(np.abs(prior)))
        if scale > 0.0:
            prior = prior / scale
    run = _masked_bp(
        graph,
        target,
        prior,
        fixed=(),
        initial_messages=None,
        iterations=config.initial_iterations,
        clip=config.clip,
        update_rule=config.update_rule,
    )
    return BeamSearchResult(
        selector="bp30",
        syndrome_success=run.success,
        correction=run.correction,
        rounds_completed=0,
        branches_evaluated=0,
        selected_event_count=0,
        selected_support_events=0,
        terminal_fixed=(),
    )
