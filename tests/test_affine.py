import numpy as np

from adversarial_errors.affine import (
    average_binary_marginals,
    build_affine_check_members,
    run_affine_binary_ensemble,
)
from adversarial_errors.algebra import gf2_rank
from adversarial_errors.bp import BinaryBPConfig


def test_affine_members_are_distinct_rank_raising_splitters() -> None:
    checks = np.array([[1, 1, 0, 0], [0, 0, 1, 1]], dtype=np.uint8)
    stabilizer = np.array([1, 1, 0, 0], dtype=np.uint8)
    members = build_affine_check_members(checks, stabilizer, seed=17)

    assert len(members) == 2
    assert members[0].matrix_hash != members[1].matrix_hash
    assert not np.array_equal(members[0].splitter_rows, members[1].splitter_rows)
    for member in members:
        assert gf2_rank(member.augmented_checks) == gf2_rank(checks) + 1
        assert int((member.splitter_rows @ stabilizer)[0] & 1) == 1


def test_marginal_average_is_probability_average_not_llr_average() -> None:
    member_llrs = np.array([[[0.0]], [[2.0]]])
    probabilities, llrs = average_binary_marginals(member_llrs)

    expected_probability = (0.5 + 1.0 / (1.0 + np.exp(2.0))) / 2.0
    assert np.allclose(probabilities, expected_probability)
    assert np.allclose(llrs, np.log((1.0 - expected_probability) / expected_probability))
    assert not np.allclose(llrs, member_llrs.mean(axis=0))


def test_affine_ensemble_conditions_virtual_syndromes_and_replays() -> None:
    checks = np.array([[1, 1, 0, 0], [0, 0, 1, 1]], dtype=np.uint8)
    stabilizer = np.array([1, 1, 0, 0], dtype=np.uint8)
    error = np.array([1, 0, 0, 0], dtype=np.uint8)
    config = BinaryBPConfig(iterations=4, trace_mode="full")

    first = run_affine_binary_ensemble(
        checks, [1, 0], error, stabilizer, config=config, seed=9
    )
    replay = run_affine_binary_ensemble(
        checks, [1, 0], error, stabilizer, config=config, seed=9
    )
    complement = run_affine_binary_ensemble(
        checks, [1, 0], error ^ stabilizer, stabilizer, config=config, seed=9
    )

    assert first.posterior_llr_trace.shape == (4, 4)
    assert first.marginal_probability_trace.shape == (4, 4)
    assert np.array_equal(first.posterior_llr_trace, replay.posterior_llr_trace)
    assert first.config_hash == replay.config_hash
    for left, right in zip(first.member_virtual_syndromes, complement.member_virtual_syndromes, strict=True):
        assert np.array_equal(left ^ right, np.ones_like(left))
