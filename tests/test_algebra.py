import numpy as np
import pytest

from adversarial_errors.algebra import (
    css_logicals,
    gf2_nullspace,
    gf2_rank,
    gf2_row_basis,
    in_row_space,
    phase_free_pauli_matrix,
    pauli_syndrome,
    quotient_basis,
    stable_array_hash,
)
from adversarial_errors.models import CSSCode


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


def test_incremental_quotient_basis_preserves_ordered_rank_test() -> None:
    rng = np.random.default_rng(261126)
    for width in range(1, 11):
        for subspace_rows in (0, 1, 3, width + 2):
            space = rng.integers(0, 2, (width + 1, width), dtype=np.uint8)
            subspace = rng.integers(0, 2, (subspace_rows, width), dtype=np.uint8)
            current = gf2_row_basis(subspace)
            rank = len(current)
            expected = []
            for candidate in gf2_row_basis(space):
                trial = np.vstack((current, candidate))
                next_rank = gf2_rank(trial)
                if next_rank > rank:
                    expected.append(candidate)
                    current, rank = trial, next_rank
            np.testing.assert_array_equal(
                quotient_basis(space, subspace), np.asarray(expected, dtype=np.uint8).reshape(-1, width)
            )


def test_css_logicals_are_paired() -> None:
    h = np.array([[1, 1, 1, 1]], dtype=np.uint8)
    logical_x, logical_z = css_logicals(h, h)
    assert logical_x.shape == (2, 4)
    assert np.array_equal((logical_x @ logical_z.T) % 2, np.eye(2, dtype=np.uint8))


def test_css_code_imports_phase_free_pauli_checks_with_owned_invariants() -> None:
    checks = np.array([[1, 1, 1, 1], [2, 2, 2, 2]], dtype=np.int64)
    imported = CSSCode.from_pauli_checks("imported", checks, metadata={"source": "test"})
    direct = CSSCode(
        "direct",
        hx=np.array([[1, 1, 1, 1]], dtype=np.uint8),
        hz=np.array([[1, 1, 1, 1]], dtype=np.uint8),
        metadata={"source": "test"},
    )

    assert np.array_equal(imported.hx, direct.hx)
    assert np.array_equal(imported.hz, direct.hz)
    assert (imported.rank_x, imported.rank_z, imported.k) == (direct.rank_x, direct.rank_z, direct.k)
    assert np.array_equal(imported.logical_x, direct.logical_x)
    assert np.array_equal(imported.logical_z, direct.logical_z)
    assert imported.canonical_hash == direct.canonical_hash
    checks[:] = 0
    assert imported.hx.tolist() == [[1, 1, 1, 1]]
    with pytest.raises(ValueError):
        imported.hx[0, 0] = 0
    with pytest.raises(ValueError):
        imported.logical_x[0, 0] = 0


@pytest.mark.parametrize(
    ("checks", "message"),
    [
        (np.array([-1, 0], dtype=np.int64), "2-dimensional"),
        (np.array([[-1, 0]], dtype=np.int64), "I=0"),
        (np.array([[256, 0]], dtype=np.int64), "I=0"),
        (np.array([[1.5, 0.0]], dtype=np.float64), "integer"),
    ],
)
def test_phase_free_pauli_matrix_rejects_invalid_original_values(checks: np.ndarray, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        phase_free_pauli_matrix(checks)


@pytest.mark.parametrize(
    ("checks", "message"),
    [
        (np.empty((1, 0), dtype=np.int64), "positive width"),
        (np.array([[0, 0]], dtype=np.int64), "identity"),
        (np.array([[3, 0]], dtype=np.int64), "Y"),
        (np.array([[1, 2]], dtype=np.int64), "mixed"),
        (np.array([[1, 1, 0], [2, 0, 2]], dtype=np.int64), "commute"),
    ],
)
def test_css_code_rejects_non_css_phase_free_checks(checks: np.ndarray, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        CSSCode.from_pauli_checks("invalid", checks)


def test_canonical_hash_tracks_css_row_spaces_without_changing_matrix_hash() -> None:
    hx = np.array([[1, 1, 1, 1], [1, 1, 0, 0]], dtype=np.uint8)
    hz = np.array([[1, 1, 1, 1], [0, 0, 1, 1]], dtype=np.uint8)
    redundant_hx = np.vstack([hx[::-1], hx[0] ^ hx[1]])
    redundant_hz = np.vstack([hz[1], hz[0], hz[0] ^ hz[1]])
    first = CSSCode("first-name", hx=hx, hz=hz)
    alias = CSSCode("alias", hx=redundant_hx, hz=redundant_hz)

    assert first.canonical_hash == alias.canonical_hash
    assert first.matrix_hash != alias.matrix_hash
    assert first.matrix_hash == stable_array_hash(first.hx, first.hz, labels=("css-code-v1", "first-name"))
    assert first.validation_record()["canonical_hash"] == first.canonical_hash
