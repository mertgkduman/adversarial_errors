import numpy as np

from adversarial_errors.algebra import (
    css_logicals,
    gf2_nullspace,
    gf2_rank,
    in_row_space,
    pauli_syndrome,
)


def test_gf2_rank_nullspace_and_membership() -> None:
    matrix = np.array([[1, 1, 0], [0, 1, 1], [1, 0, 1]], dtype=np.uint8)
    assert gf2_rank(matrix) == 2
    null = gf2_nullspace(matrix)
    assert null.shape == (1, 3)
    assert np.all((matrix @ null.T) % 2 == 0)
    assert in_row_space(np.array([1, 0, 1], dtype=np.uint8), matrix)
    assert not in_row_space(np.array([1, 1, 1], dtype=np.uint8), matrix)


def test_pauli_syndrome_uses_i_x_z_y_encoding() -> None:
    checks = np.array([[1, 1], [2, 2]], dtype=np.uint8)
    assert pauli_syndrome(checks, np.array([2, 0], dtype=np.uint8)).tolist() == [1, 0]
    assert pauli_syndrome(checks, np.array([1, 0], dtype=np.uint8)).tolist() == [0, 1]


def test_css_logicals_are_paired() -> None:
    h = np.array([[1, 1, 1, 1]], dtype=np.uint8)
    logical_x, logical_z = css_logicals(h, h)
    assert logical_x.shape == (2, 4)
    assert np.array_equal((logical_x @ logical_z.T) % 2, np.eye(2, dtype=np.uint8))

