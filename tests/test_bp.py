import numpy as np
import pytest

from adversarial_errors.bp import BinaryBPConfig, binary_channel_llr, run_binary_bp


def test_single_parity_adversarial_belief_is_zero_after_one_iteration() -> None:
    checks = np.array([[1, 1]], dtype=np.uint8)
    result = run_binary_bp(checks, [1], error_rate=0.1, config=BinaryBPConfig(iterations=1))
    assert result.trace is not None
    assert np.allclose(result.trace[0], 0.0, atol=1e-12)
    assert result.final_state.iteration == 1


def test_binary_fixed_cap_does_not_stop_on_syndrome_match() -> None:
    checks = np.array([[1, 1]], dtype=np.uint8)
    result = run_binary_bp(checks, [0], error_rate=0.1, config=BinaryBPConfig(iterations=5))
    assert result.first_syndrome_match == 1
    assert result.final_state.iteration == 5
    assert result.trace is not None and result.trace.shape == (5, 2)


def test_binary_trace_modes_leave_final_state_unchanged() -> None:
    checks = np.array([[1, 1, 0], [0, 1, 1]], dtype=np.uint8)
    results = [
        run_binary_bp(checks, [1, 0], error_rate=0.08, config=BinaryBPConfig(iterations=6, trace_mode=mode))
        for mode in ("off", "aggregate", "full")
    ]
    for result in results[1:]:
        assert np.array_equal(result.final_snapshot.hard_decision, results[0].final_snapshot.hard_decision)
        assert np.allclose(result.final_state.variable_to_check, results[0].final_state.variable_to_check)
    assert results[0].trace is None
    assert results[1].posterior_mean is not None
    assert results[2].trace is not None


def test_binary_trace_budget_is_preflighted() -> None:
    with pytest.raises(MemoryError):
        run_binary_bp(np.ones((1, 4), dtype=np.uint8), [0], config=BinaryBPConfig(iterations=10, max_trace_bytes=1))


def test_binary_explicit_prior() -> None:
    prior = binary_channel_llr(0.2, 3)
    result = run_binary_bp(np.array([[1, 1, 1]], dtype=np.uint8), [1], channel_llr=prior)
    assert result.final_snapshot.posterior_llr.shape == (3,)


def test_binary_damping_is_validated_and_zero_preserves_trace() -> None:
    checks = np.array([[1, 1, 0], [0, 1, 1]], dtype=np.uint8)
    default = run_binary_bp(checks, [1, 0], config=BinaryBPConfig(iterations=5))
    explicit_zero = run_binary_bp(checks, [1, 0], config=BinaryBPConfig(iterations=5, damping=0.0))
    damped = run_binary_bp(checks, [1, 0], config=BinaryBPConfig(iterations=5, damping=0.5))
    assert np.array_equal(default.trace, explicit_zero.trace)
    assert not np.allclose(default.trace, damped.trace)
    with pytest.raises(ValueError, match="damping"):
        BinaryBPConfig(damping=1.0)
