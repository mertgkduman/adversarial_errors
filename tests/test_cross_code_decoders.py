import numpy as np
import pytest
from hypothesis import given, strategies as st

from adversarial_errors.algebra import pauli_syndrome
from adversarial_errors.bp import BinaryBPConfig, run_binary_bp
from adversarial_errors.bp4 import BP4Config, pauli_syndrome_from_graph, run_bp4
from adversarial_errors.codes import named_code
from adversarial_errors.graph import prepare_pauli_graph
from adversarial_errors.pairs import make_adversarial_pair


@pytest.mark.parametrize(
    ("name", "distance"),
    [("surface", 3), ("color", 3), ("bb72", None), ("gross", None)],
)
def test_both_decoders_execute_on_every_code_family(name: str, distance: int | None) -> None:
    code = named_code(name, distance)
    pair = make_adversarial_pair(code, sector="x")
    binary = run_binary_bp(code.hz, pair.syndrome, config=BinaryBPConfig(iterations=2))
    full_syndrome = pauli_syndrome(code.pauli_checks, pair.first)
    bp4 = run_bp4(code.pauli_checks, full_syndrome, config=BP4Config(iterations=2))
    assert binary.trace is not None and binary.trace.shape == (2, code.n)
    assert bp4.trace is not None and bp4.trace.shape == (2, code.n, 4)


@given(error_rate=st.floats(min_value=1e-4, max_value=0.49, allow_nan=False, allow_infinity=False))
def test_two_bit_half_check_has_zero_first_iteration_llr(error_rate: float) -> None:
    result = run_binary_bp(
        np.array([[1, 1]], dtype=np.uint8),
        [1],
        error_rate=error_rate,
        config=BinaryBPConfig(iterations=1),
    )
    assert result.trace is not None
    assert np.allclose(result.trace[0], 0.0, atol=1e-10)


def test_prepared_graph_syndrome_matches_dense_pauli_algebra() -> None:
    code = named_code("bb72")
    graph = prepare_pauli_graph(code.pauli_checks)
    rng = np.random.default_rng(92)
    for _ in range(8):
        error = rng.integers(0, 4, size=code.n, dtype=np.uint8)
        assert np.array_equal(pauli_syndrome_from_graph(graph, error), pauli_syndrome(code.pauli_checks, error))
