import numpy as np

from adversarial_errors.algebra import binary_syndrome
from adversarial_errors.beam import BeamSearchConfig, run_binary_beam_search
from adversarial_errors.codes import surface_code
from adversarial_errors.diagnostics import LITERATURE_SCORE_DIRECTIONS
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
