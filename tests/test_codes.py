import numpy as np
import pytest

from adversarial_errors.codes import bb_code, color_code, standard_suite, surface_code


@pytest.mark.parametrize(
    ("factory", "n", "k", "weights"),
    [
        (lambda: surface_code(3), 18, 2, {4}),
        (lambda: color_code(3), 7, 1, {4}),
        (lambda: color_code(5), 19, 1, {4, 6}),
        (lambda: bb_code(72), 72, 12, {6}),
        (lambda: bb_code(144), 144, 12, {6}),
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

