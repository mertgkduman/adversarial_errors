import numpy as np

from adversarial_errors.algebra import binary_syndrome
from adversarial_errors.beam import (
    BeamSearchConfig,
    run_binary_beam_search,
    run_prepared_binary_bp,
    run_prepared_binary_beam_search,
    run_prepared_binary_beam_search_many,
)
from adversarial_errors.codes import surface_code
from adversarial_errors.diagnostics import LITERATURE_SCORE_DIRECTIONS
from adversarial_errors.graph import prepare_binary_graph
from adversarial_errors.pairs import make_adversarial_pair


def test_masked_beam_returns_a_syndrome_valid_correction() -> None:
    code = surface_code(3)
    pair = make_adversarial_pair(
        code,
        sector="x",
        stabilizer_index=0,
        selection="exhaustive",
        selection_index=0,
        error_rate=0.05,
    )
    support = pair.first_support + pair.complement_support
    config = BeamSearchConfig(
        initial_iterations=6,
        iterations_per_round=4,
        max_rounds=3,
        beam_width=4,
    )
    result = run_binary_beam_search(
        code.hz,
        pair.syndrome,
        selector="signed_llr_accumulation",
        oracle_support=support,
        config=config,
    )
    assert result.syndrome_success
    assert result.correction is not None
    assert np.array_equal(binary_syndrome(code.hz, result.correction), pair.syndrome)
    assert result.branches_evaluated >= 1
    assert result.selected_support_events <= result.selected_event_count


def test_every_branch_selector_is_deterministic() -> None:
    code = surface_code(3)
    pair = make_adversarial_pair(
        code,
        sector="x",
        stabilizer_index=0,
        selection="exhaustive",
        selection_index=0,
        error_rate=0.05,
    )
    support = pair.first_support + pair.complement_support
    config = BeamSearchConfig(
        initial_iterations=6,
        iterations_per_round=4,
        max_rounds=2,
        beam_width=2,
    )
    for selector in (*LITERATURE_SCORE_DIRECTIONS, "support_oracle"):
        first = run_binary_beam_search(
            code.hz,
            pair.syndrome,
            selector=selector,
            oracle_support=support,
            config=config,
        )
        second = run_binary_beam_search(
            code.hz,
            pair.syndrome,
            selector=selector,
            oracle_support=support,
            config=config,
        )
        assert first.syndrome_success == second.syndrome_success
        assert first.terminal_fixed == second.terminal_fixed
        assert first.branches_evaluated == second.branches_evaluated
        if first.correction is not None:
            assert np.array_equal(first.correction, second.correction)


def test_unknown_selector_is_rejected_after_root_bp_failure() -> None:
    code = surface_code(3)
    pair = make_adversarial_pair(
        code,
        sector="x",
        stabilizer_index=0,
        selection="exhaustive",
        selection_index=0,
        error_rate=0.05,
    )
    try:
        run_binary_beam_search(
            code.hz,
            pair.syndrome,
            selector="not-a-metric",
            config=BeamSearchConfig(initial_iterations=4, iterations_per_round=2),
        )
    except ValueError as error:
        assert "unknown beam branch selector" in str(error)
    else:
        raise AssertionError("unknown selector should be rejected")


def test_paper_beam8_configuration_matches_published_table() -> None:
    config = BeamSearchConfig.paper_beam8(0.075)
    assert config.initial_iterations == 30
    assert config.iterations_per_round == 20
    assert config.max_rounds == 10
    assert config.beam_width == 8
    assert config.update_rule == "min_sum"
    assert config.clip is None


def test_min_sum_uses_paper_zero_llr_hard_decision() -> None:
    graph = prepare_binary_graph(np.ones((1, 3), dtype=np.uint8))
    result = run_prepared_binary_bp(
        graph,
        np.array([1], dtype=np.uint8),
        config=BeamSearchConfig(
            initial_iterations=2,
            iterations_per_round=2,
            max_rounds=1,
            beam_width=1,
            error_rate=0.1,
            clip=None,
            update_rule="min_sum",
        ),
    )
    assert result.syndrome_success
    assert np.array_equal(result.correction, np.ones(3, dtype=np.uint8))


def test_shared_root_policy_run_matches_independent_beam_runs() -> None:
    code = surface_code(3)
    error = np.zeros(code.n, dtype=np.uint8)
    error[[0, 1, 4]] = 1
    syndrome = binary_syndrome(code.hz, error)
    graph = prepare_binary_graph(code.hz)
    config = BeamSearchConfig.paper_beam8(0.11)
    selectors = ("signed_llr_accumulation", "hard_decision_flip_count")
    bp, shared, timings = run_prepared_binary_beam_search_many(
        graph,
        syndrome,
        selectors=selectors,
        config=config,
    )
    independent_bp = run_prepared_binary_bp(graph, syndrome, config=config)
    assert bp.syndrome_success == independent_bp.syndrome_success
    assert set(timings) == {"bp30", *selectors}
    assert all(value >= 0.0 for value in timings.values())
    for selector in selectors:
        independent = run_prepared_binary_beam_search(
            graph,
            syndrome,
            selector=selector,
            config=config,
        )
        assert shared[selector].syndrome_success == independent.syndrome_success
        assert shared[selector].terminal_fixed == independent.terminal_fixed
        assert shared[selector].branches_evaluated == independent.branches_evaluated
        if independent.correction is not None:
            assert np.array_equal(shared[selector].correction, independent.correction)


def test_uniform_min_sum_is_invariant_to_sub_half_channel_rate() -> None:
    code = surface_code(3)
    error = np.zeros(code.n, dtype=np.uint8)
    error[[0, 1, 4]] = 1
    syndrome = binary_syndrome(code.hz, error)
    graph = prepare_binary_graph(code.hz)
    results = []
    for error_rate in (0.01, 0.05, 0.2):
        result = run_prepared_binary_beam_search(
            graph,
            syndrome,
            selector="signed_llr_accumulation",
            config=BeamSearchConfig.paper_beam8(error_rate),
        )
        results.append(result)
    reference = results[0]
    for result in results[1:]:
        assert result.syndrome_success == reference.syndrome_success
        assert result.terminal_fixed == reference.terminal_fixed
        assert result.branches_evaluated == reference.branches_evaluated
        if reference.correction is not None:
            assert np.array_equal(result.correction, reference.correction)
