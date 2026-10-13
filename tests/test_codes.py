import numpy as np
import pytest

from adversarial_errors.codes import (
    bb_code,
    b1_lifted_product_code,
    color_code,
    cyclic_hgp_code,
    four_dimensional_toric_code,
    generalized_bicycle_code,
    literature_candidate_suite,
    lp_tanner_code,
    standard_suite,
    surface_code,
    x_cube_code,
)


@pytest.mark.parametrize(
    ("factory", "n", "k", "weights"),
    [
        (lambda: surface_code(3), 18, 2, {4}),
        (lambda: color_code(3), 7, 1, {4}),
        (lambda: color_code(5), 19, 1, {4, 6}),
        (lambda: bb_code(72), 72, 12, {6}),
        (lambda: bb_code(144), 144, 12, {6}),
        (lambda: four_dimensional_toric_code(2), 96, 6, {6}),
    ],
)
def test_code_parameters(factory, n: int, k: int, weights: set[int]) -> None:
    code = factory()
    assert code.n == n
    assert code.k == k
    assert set(code.hx.sum(axis=1).astype(int)) == weights
    assert set(code.hz.sum(axis=1).astype(int)) == weights
    assert np.all((code.hx @ code.hz.T) % 2 == 0)
    assert code.validation_record()["all_checks_even"]
    assert code.logical_x.shape == (k, n)


def test_standard_suite_is_stable() -> None:
    first = standard_suite()
    second = standard_suite()
    assert [code.matrix_hash for code in first] == [code.matrix_hash for code in second]
    assert [code.n for code in first] == [18, 7, 72, 144]


def test_candidate_code_check_sectors_have_expected_weights() -> None:
    toric = four_dimensional_toric_code(2)
    assert toric.hx.shape == (64, 96)
    assert toric.hz.shape == (64, 96)
    assert np.all(toric.hx.sum(axis=1) == 6)
    assert np.all(toric.hz.sum(axis=1) == 6)

    xcube = x_cube_code(3)
    assert xcube.n == 81
    assert xcube.k == 15
    assert xcube.hx.shape == (27, 81)
    assert xcube.hz.shape == (81, 81)
    assert np.all(xcube.hx.sum(axis=1) == 12)
    assert np.all(xcube.hz.sum(axis=1) == 4)


def test_candidate_code_hashes_are_stable() -> None:
    assert four_dimensional_toric_code(2).matrix_hash == four_dimensional_toric_code(2).matrix_hash
    assert x_cube_code(3).matrix_hash == x_cube_code(3).matrix_hash


def test_b1_lifted_product_parameters_and_regular_weights() -> None:
    code = b1_lifted_product_code()
    assert code.n == 882
    assert code.k == 24
    assert code.hx.shape == (441, 882)
    assert code.hz.shape == (441, 882)
    assert np.all(code.hx.sum(axis=1) == 6)
    assert np.all(code.hz.sum(axis=1) == 6)
    assert np.all(code.hx.sum(axis=0) == 3)
    assert np.all(code.hz.sum(axis=0) == 3)
    assert np.all((code.hx @ code.hz.T) % 2 == 0)
    assert code.metadata["source"].endswith("ghpc_3_3_N882_K24")


@pytest.mark.parametrize(
    ("factory", "n", "k", "weight"),
    [
        (lambda: bb_code(90), 90, 8, 6),
        (lambda: bb_code(108), 108, 8, 6),
        (lambda: bb_code(288), 288, 12, 6),
        (cyclic_hgp_code, 450, 32, 6),
        (lambda: generalized_bicycle_code("t1"), 126, 12, 6),
        (lp_tanner_code, 1054, 140, 8),
        (lambda: generalized_bicycle_code("coprime-bb-126"), 126, 12, 6),
        (lambda: generalized_bicycle_code("coprime-bb-154"), 154, 6, 6),
        (lambda: generalized_bicycle_code("gb-254"), 254, 28, 10),
    ],
)
def test_literature_candidate_parameters(factory, n: int, k: int, weight: int) -> None:
    code = factory()
    assert (code.n, code.k) == (n, k)
    assert np.all(code.hx.sum(axis=1) == weight)
    assert np.all(code.hz.sum(axis=1) == weight)
    assert np.all((code.hx @ code.hz.T) % 2 == 0)
    assert code.validation_record()["all_checks_even"]


def test_literature_suite_excludes_shyps_and_is_stable() -> None:
    first = literature_candidate_suite()
    second = literature_candidate_suite()
    assert len(first) == 9
    assert all("shyps" not in code.name for code in first)
    assert [code.matrix_hash for code in first] == [code.matrix_hash for code in second]
