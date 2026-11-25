import sys
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("bp_registry")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))

from adversarial_errors.codes import color_code
from adversarial_errors.degeneracy import PosteriorOracle
from adversarial_errors.exact_degeneracy_cases import collect_exact_pairs
from run_exact_near_ties import point_prior, prepare_pair
from trace_exact_degeneracy import factorized_pair_log_odds, pair_probability_from_log_odds


def test_product_prior_similarity_equals_exhaustive_coset_gap():
    code = color_code()
    oracle = PosteriorOracle(code, "x_bsc")
    for candidate in collect_exact_pairs(code, count=3, seed=14):
        pair = prepare_pair(code, candidate)
        representatives = oracle.exact_representatives(pair["first"])
        for desired in (.3512345, .74934565, .99997):
            prior, gap = point_prior(pair, .06, desired)
            ranked = np.sort(representatives @ prior)
            assert np.isclose(ranked[1]-ranked[0], gap, rtol=1e-10, atol=1e-13)
            assert np.isclose(np.exp(-gap), desired, rtol=0, atol=2e-15)


def test_pair_belief_odds_cancel_shared_large_terms_before_normalizing():
    pair = (np.array([1, 1, 0], dtype=np.uint8), np.array([1, 0, 1], dtype=np.uint8))
    binary = np.array([1e16, 1., 2.])
    quaternary = np.column_stack((np.zeros(3), -binary, -binary, -binary))
    for beliefs, pauli in ((binary, False), (quaternary, True)):
        odds = factorized_pair_log_odds(beliefs, pair, pauli)
        assert odds == 1.
        np.testing.assert_allclose(pair_probability_from_log_odds(odds),
                                   [1/(1+np.exp(-1.)), 1/(1+np.exp(1.))])
