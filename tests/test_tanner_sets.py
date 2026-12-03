from itertools import combinations

import numpy as np
import pytest

from adversarial_errors.codes import bb_code, color_code, surface_code
from adversarial_errors.tanner_sets import TannerSector, generator_splits


def brute_connected(checks, support):
    reached = {support[0]}
    while True:
        enlarged = reached | {
            v for v in support
            if any(np.any(checks[:, v] & checks[:, u]) for u in reached)
        }
        if enlarged == reached:
            return len(reached) == len(support)
        reached = enlarged


@pytest.mark.parametrize("code", [surface_code(3), color_code(3)])
def test_enumeration_matches_brute_force_and_profile_definitions(code):
    for checks in (code.hx, code.hz):
        graph = TannerSector(checks)
        expected = {
            support
            for size in range(1, 5)
            for support in combinations(range(code.n), size)
            if brute_connected(checks, support)
        }
        actual = list(graph.connected_supports(4))
        assert len(actual) == len(set(actual))
        assert set(actual) == expected
        assert actual == list(graph.connected_supports(4))
        for support in actual:
            profile = graph.profile(support)
            degree = checks[:, support].sum(axis=1)
            odd = np.flatnonzero(degree % 2)
            even_votes = checks[:, support][(degree > 0) & (degree % 2 == 0)].sum(axis=0)
            odd_votes = checks[:, support][degree % 2 == 1].sum(axis=0)
            assert profile.odd_checks == tuple(odd)
            assert profile.absorbing == bool(np.all(even_votes > odd_votes))
            assert profile.elementary == bool(np.all(degree <= 2))
            assert profile.connected


def test_components_and_outside_fully_absorbing_criterion():
    checks = np.array([[1, 1, 0, 0], [1, 1, 1, 0], [0, 0, 1, 1], [0, 0, 1, 1]])
    graph = TannerSector(checks)
    assert graph.components((0, 3)) == ((0,), (3,))
    assert not graph.profile((0, 3)).connected
    assert graph.profile((0, 1)).absorbing
    assert graph.profile((0, 1)).fully_absorbing
    outside_odd = TannerSector([[1, 1, 0], [1, 1, 0], [1, 0, 1]])
    assert outside_odd.profile((0, 1)).absorbing
    assert not outside_odd.profile((0, 1)).fully_absorbing


def test_validation_and_zero_degree_variable():
    graph = TannerSector([[1, 1, 0], [1, 1, 0]])
    assert graph.profile((0, 1)).absorbing
    assert not graph.profile((0, 1)).fully_absorbing
    assert not graph.profile((2,)).absorbing
    for support in ((), (0, 0), (-1,), (3,), (True,), (1.2,)):
        with pytest.raises(ValueError):
            graph.profile(support)
    for limit in (0, -1, 1.5, True):
        with pytest.raises(ValueError):
            list(graph.connected_supports(limit))
    with pytest.raises(ValueError):
        TannerSector([[0, 2]])


def test_isomorphism_respects_odd_checks_and_multiplicity():
    graph = TannerSector([[1, 0, 1, 0], [0, 1, 0, 1], [1, 1, 1, 1]])
    assert graph.isomorphic_halves((0, 1), (2, 3))
    assert graph.isomorphic_halves((0, 1), (3, 2))
    assert not graph.isomorphic_halves((0,), (1,))
    assert not graph.isomorphic_halves((0, 1), (1, 2))
    # Same odd-check set, but a different number of even-degree checks.
    asymmetric = TannerSector([[1, 1, 1, 1], [1, 1, 0, 0]])
    assert asymmetric.profile((0, 1)).odd_checks == asymmetric.profile((2, 3)).odd_checks
    assert not asymmetric.isomorphic_halves((0, 1), (2, 3))


@pytest.mark.parametrize("size,expected_count", [(72, 72), (144, 144)])
def test_bicycle_elementary_33_fixture(size, expected_count):
    code = bb_code(size)
    graph = TannerSector(code.hz)
    count = 0
    for support in graph.connected_supports(3):
        if len(support) == 3:
            profile = graph.profile(support)
            count += profile.absorbing and profile.elementary and len(profile.odd_checks) == 3
    assert count == expected_count


@pytest.mark.parametrize("sector", ["x", "z"])
def test_generator_splits_are_complete_and_have_equal_syndrome(sector):
    code = color_code(3)
    checks = code.hz if sector == "x" else code.hx
    generators = code.hx if sector == "x" else code.hz
    splits = list(generator_splits(code, sector))
    expected = sum(len(list(combinations(np.flatnonzero(row), int(row.sum()) // 2))) // 2
                   for row in generators if row.sum() and row.sum() % 2 == 0)
    assert len(splits) == expected
    graph = TannerSector(checks)
    for split in splits:
        assert split.first < split.second
        assert set(split.first).isdisjoint(split.second)
        assert set(split.first) | set(split.second) == set(np.flatnonzero(generators[split.generator_index]))
        assert graph.profile(split.first).odd_checks == graph.profile(split.second).odd_checks
        assert split.both_absorbing == (graph.profile(split.first).absorbing and graph.profile(split.second).absorbing)
        assert split.symmetric == graph.isomorphic_halves(split.first, split.second)
