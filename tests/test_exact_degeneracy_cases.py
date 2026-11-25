import itertools

import numpy as np

from adversarial_errors.codes import color_code, surface_code
from adversarial_errors.exact_degeneracy_cases import BinaryLowWeightIndex, PauliLowWeightIndex, collect_exact_pairs


def test_signature_search_against_exhaustive_small_space():
    code = color_code()
    index = BinaryLowWeightIndex(code)
    errors = np.asarray(list(itertools.product((0, 1), repeat=code.n)), dtype=np.uint8)
    for error in errors:
        signature = index.signature(error)
        actual = min(np.count_nonzero(candidate) for candidate in errors
                     if index.signature(candidate) == signature)
        for threshold in (1, 2, 3, 4):
            assert index.has_weight_below(signature, threshold) == (actual < threshold)


def test_tied_cases_have_equal_class_and_are_global_minima():
    code = surface_code(3)
    index = BinaryLowWeightIndex(code)
    cases = collect_exact_pairs(code, count=8, seed=3)
    assert len(cases) >= 4
    for case in cases:
        first, second = case["first"], case["second"]
        np.testing.assert_array_equal(first ^ second, case["stabilizer"])
        assert index.signature(first) == index.signature(second)
        assert np.count_nonzero(first) == np.count_nonzero(second) == case["weight"]
        assert not index.has_weight_below(index.signature(first), case["weight"])


def test_pauli_lookup_respects_distinct_qubits_and_complete_low_weights():
    code = color_code()
    index = PauliLowWeightIndex(code)
    minima = {}
    for error in itertools.product(range(4), repeat=code.n):
        vector = np.asarray(error, dtype=np.uint8)
        signature = index.signature(vector)
        minima[signature] = min(minima.get(signature, code.n), np.count_nonzero(vector))
    for signature, weight in minima.items():
        for threshold in range(1,5):
            assert index.has_weight_below(signature, threshold) == (weight < threshold)
