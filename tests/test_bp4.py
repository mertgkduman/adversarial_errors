import numpy as np
import pytest

from adversarial_errors.bp4 import BP4Config, depolarizing_log_prior, run_bp4
from adversarial_errors.codes import surface_code
from adversarial_errors.pairs import make_adversarial_pair


def test_bp4_retains_normalized_four_state_beliefs() -> None:
    code = surface_code(3)
    pair = make_adversarial_pair(code, sector="x")
    result = run_bp4(code.pauli_checks, pair.syndrome if False else np.zeros(code.pauli_checks.shape[0], dtype=np.uint8), config=BP4Config(iterations=4))
    assert result.trace is not None and result.trace.shape == (4, code.n, 4)
    assert np.allclose(np.exp(result.trace).sum(axis=2), 1.0)
    assert result.final_state.iteration == 4


def test_bp4_fixed_cap_and_modes_are_update_equivalent() -> None:
    checks = np.array([[1, 1]], dtype=np.uint8)
    syndrome = np.array([0], dtype=np.uint8)
    results = [
        run_bp4(checks, syndrome, error_rate=0.1, config=BP4Config(iterations=5, trace_mode=mode))
        for mode in ("off", "aggregate", "full")
    ]
    assert results[0].first_syndrome_match == 1
    for result in results[1:]:
        assert np.array_equal(result.final_snapshot.hard_decision, results[0].final_snapshot.hard_decision)
        assert np.allclose(result.final_state.variable_to_check, results[0].final_state.variable_to_check)


def test_bp4_explicit_prior_and_budget() -> None:
    checks = np.array([[2, 2, 2]], dtype=np.uint8)
    prior = depolarizing_log_prior(0.05, 3)
    result = run_bp4(checks, [1], log_prior=prior, config=BP4Config(iterations=2))
    assert result.config_hash
    with pytest.raises(MemoryError):
        run_bp4(checks, [0], config=BP4Config(iterations=2, max_trace_bytes=1))

