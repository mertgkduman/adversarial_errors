import itertools
import math

import numpy as np
import pytest

from adversarial_errors.codes import color_code, surface_code
from adversarial_errors.degeneracy import PosteriorOracle
from adversarial_errors.pairs import make_adversarial_pair


def test_steane_exact_classes_match_independent_enumeration():
    code = color_code(3)
    pair = make_adversarial_pair(code, sector="x", error_rate=0.05)
    oracle = PosteriorOracle(code, "x_bsc")
    result = oracle.analyze(pair.first, 0.05)
    assert result["gap_exact"] and result["gap"] == 0
    assert result["true_class_mass"] == pytest.approx(0.1355)
    assert result["top_class_mass"] == pytest.approx(0.8645)
    np.testing.assert_equal(len(oracle.exact_representatives(pair.first)), 8)
    candidates = np.array(list(itertools.product((0, 1), repeat=code.n)), dtype=np.uint8)
    syndrome = code.hz @ pair.first % 2
    valid = candidates[np.all((candidates @ code.hz.T) % 2 == syndrome, axis=1)]
    weights = np.count_nonzero(valid, axis=1)
    norm = sum(0.05 ** int(w) * 0.95 ** (code.n - int(w)) for w in weights)
    members = oracle.exact_representatives(pair.first)
    mass = sum(0.05 ** int(w) * 0.95 ** (code.n - int(w)) for w in np.count_nonzero(members, axis=1))
    assert result["true_class_mass"] == pytest.approx(mass / norm)


def test_zero_syndrome_and_large_search_certification():
    code = surface_code(3)
    exact = PosteriorOracle(code, "depolarizing")
    error = np.zeros(code.n, dtype=np.uint8)
    value = exact.analyze(error, 0.05)
    assert value["gap_exact"]
    assert value["best_weight"] == 0
    assert value["gap"] == pytest.approx(value["reference_weight"] * math.log(0.95 / (0.05 / 3)))
    approx = PosteriorOracle(code, "depolarizing", max_exact_rank=1)
    value = approx.analyze(error, 0.05)
    assert not value["gap_exact"] and value["true_class_mass"] is None
    assert approx.exact_representatives(error) is None


def test_bounded_index_certifies_low_weight_pair_for_both_channels():
    code = color_code(3)
    pair = make_adversarial_pair(code, sector="x", error_rate=0.05)
    for channel in ("x_bsc", "depolarizing"):
        oracle = PosteriorOracle(code, channel, max_exact_rank=1)
        full = PosteriorOracle(code, channel)
        actual = oracle.analyze(pair.first, 0.05)
        expected = full.analyze(pair.first, 0.05)
        assert actual["gap_exact"]
        assert actual["gap"] == pytest.approx(expected["gap"])
        assert (actual["best_weight"], actual["second_weight"]) == (2, 2)
        witnesses = oracle.candidate_representatives(pair.first)
        assert any(np.array_equal(row, pair.complement) for row in witnesses)


def test_targeted_weight_three_matches_exhaustive_oracle():
    code = surface_code(3)
    error = np.zeros(code.n, dtype=np.uint8)
    error[[0, 1, 2]] = 1
    for channel in ("x_bsc", "depolarizing"):
        exact = PosteriorOracle(code, channel).analyze(error, 0.05)
        bounded = PosteriorOracle(code, channel, max_exact_rank=1).analyze(error, 0.05)
        assert exact["second_weight"] == 3
        assert bounded["gap_exact"]
        assert (bounded["best_weight"], bounded["second_weight"]) == (exact["best_weight"], exact["second_weight"])
        assert bounded["gap"] == pytest.approx(exact["gap"])


def test_uncertified_witnesses_and_gap_bounds():
    code = color_code(3)
    pair = make_adversarial_pair(code, sector="x", error_rate=0.05)
    oracle = PosteriorOracle(code, "x_bsc", max_exact_rank=1)
    # Simulate the index being unavailable because its candidate cap was exceeded.
    oracle._low_weight_index = False
    result = oracle.analyze(pair.first, 0.05)
    assert result["second_weight"] == 2
    assert not result["gap_exact"]
    assert result["complete_weight_layer"] is None
    assert result["weight_gap_lower"] == 0
    assert result["weight_gap_upper"] == 2

    bounded = PosteriorOracle(code, "x_bsc", max_exact_rank=1)
    exact = PosteriorOracle(code, "x_bsc")
    for pattern in itertools.product((0, 1), repeat=code.n):
        witness = bounded.analyze(pattern, 0.05)
        true = exact.analyze(pattern, 0.05)
        delta = true["second_weight"] - true["best_weight"]
        assert witness["weight_gap_lower"] <= delta <= witness["weight_gap_upper"]
        if witness["gap_exact"]:
            assert witness["weight_gap_lower"] == witness["weight_gap_upper"] == delta
