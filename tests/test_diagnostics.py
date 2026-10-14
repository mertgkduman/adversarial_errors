import numpy as np

from adversarial_errors.diagnostics import (
    bp4_projections,
    bp4_sector_llr,
    build_marginal_diagnostic_vector,
    diagnose_scalar_trace,
    evaluate_top_one_support,
    literature_marginal_scores,
    marginal_dynamics_features,
    rank_support_score,
    tail_score_vectors,
)


def test_literature_marginal_scores_follow_source_definitions() -> None:
    trace = np.zeros((10, 2), dtype=np.float64)
    trace[:, 0] = 2.0
    trace[-2:, 1] = [np.log(3.0), -np.log(3.0)]
    scores = literature_marginal_scores(trace)
    assert np.allclose(scores["signed_llr_accumulation"], [20.0, 0.0])
    assert np.allclose(scores["probability_variation_tail20"], [0.0, 0.5])
    assert np.allclose(scores["uncertainty_instability_tail20"], [0.0, 0.125])
    assert not scores["probability_variation_tail20"].flags.writeable


def test_literature_marginal_scores_require_two_iterations() -> None:
    with np.testing.assert_raises(ValueError):
        literature_marginal_scores(np.zeros((1, 3)))


def test_scalar_diagnostics_detect_period_two_zero_average() -> None:
    trace = np.array([[2.0, -2.0], [-2.0, 2.0], [2.0, -2.0], [-2.0, 2.0]])
    diagnostics = diagnose_scalar_trace(trace, first_support=[0], complement_support=[1], window=4)
    assert np.allclose(diagnostics.temporal_mean, 0.0)
    assert np.allclose(diagnostics.temporal_mean_absolute, 2.0)
    assert np.allclose(diagnostics.period_two_amplitude, 2.0)
    assert diagnostics.sign_flips.tolist() == [3, 3]
    assert diagnostics.support_metrics["first"]["mean_abs_averaged_llr"] == 0.0
    assert diagnostics.support_metrics["first"]["mean_averaged_abs_llr"] == 2.0


def test_bp4_projections_have_named_meaning() -> None:
    probabilities = np.array([[[0.7, 0.1, 0.1, 0.1], [0.4, 0.2, 0.3, 0.1]]])
    projected = bp4_projections(np.log(probabilities), np.array([1, 2], dtype=np.uint8))
    assert np.allclose(projected["identity_vs_stabilizer_pauli"], [[np.log(7), np.log(4 / 3)]])
    assert np.allclose(projected["identity_vs_any_error_llr"], [[np.log(7 / 3), np.log(2 / 3)]])
    assert np.all(projected["pauli_entropy"] > 0)


def test_bp4_sector_llr_marginalizes_the_binary_component() -> None:
    probabilities = np.array([[[0.4, 0.3, 0.2, 0.1], [0.1, 0.2, 0.3, 0.4]]])
    trace = np.log(probabilities)
    assert np.allclose(bp4_sector_llr(trace, "x"), [[np.log(1.5), np.log(2 / 3)]])
    assert np.allclose(bp4_sector_llr(trace, "z"), [[np.log(7 / 3), np.log(3 / 7)]])


def test_tail_score_ranking_detects_exact_period_two_support() -> None:
    trace = np.array(
        [
            [3.0, 2.0, 0.1, 0.2],
            [-3.0, -2.0, 0.1, 0.2],
            [3.0, 2.0, 0.1, 0.2],
            [-3.0, -2.0, 0.1, 0.2],
        ]
    )
    scores = tail_score_vectors(trace, window=4)
    ranking = rank_support_score(scores["rms_deviation"], [0, 1])
    assert ranking.strict_separation
    assert ranking.precision_at_support_size == 1.0
    assert ranking.auroc == 1.0
    assert ranking.top_indices == (0, 1)
    assert np.allclose(scores["abs_time_mean"], [0.0, 0.0, 0.1, 0.2])


def test_support_ranking_ties_receive_half_credit() -> None:
    ranking = rank_support_score([1.0, 1.0, 0.0, 0.0], [0, 2])
    assert ranking.precision_at_support_size == 0.5
    assert ranking.auroc == 0.5
    assert not ranking.strict_separation


def test_top_one_support_reports_index_and_tie_interpretations() -> None:
    result = evaluate_top_one_support([2.0, 1.0, 2.0, 0.0], [2, 3])
    assert result.first_index == 0
    assert not result.deterministic_hit
    assert result.tied_first_indices == (0, 2)
    assert result.tied_first_size == 2
    assert result.tied_support_size == 1
    assert result.any_tied_hit
    assert not result.all_tied_hit
    assert result.fractional_tie_hit == 0.5
    assert result.chance_hit_rate == 0.5


def test_top_one_support_rejects_invalid_inputs() -> None:
    with np.testing.assert_raises(ValueError):
        evaluate_top_one_support([], [0])
    with np.testing.assert_raises(ValueError):
        evaluate_top_one_support([1.0], [1])
    with np.testing.assert_raises(ValueError):
        evaluate_top_one_support([1.0], [0], tolerance=-1.0)


def test_marginal_vector_encodes_period_two_support_without_labels() -> None:
    trace = np.array(
        [
            [4.0, 3.0, 0.4, 0.2],
            [-4.0, -3.0, 0.4, 0.2],
            [4.0, 3.0, 0.4, 0.2],
            [-4.0, -3.0, 0.4, 0.2],
            [4.0, 3.0, 0.4, 0.2],
            [-4.0, -3.0, 0.4, 0.2],
        ]
    )
    features = marginal_dynamics_features(trace, window=6)
    assert np.allclose(features["sign_flip_rate"], [1.0, 1.0, 0.0, 0.0])
    assert np.allclose(features["lag_two_residual"], 0.0)

    vector = build_marginal_diagnostic_vector(trace, window=6)
    assert vector.feature_names == (
        "abs_time_mean",
        "mean_absolute",
        "rms_deviation",
        "period_two_amplitude",
        "sign_flip_rate",
        "lag_two_residual",
    )
    assert vector.raw.shape == (4, 6)
    assert vector.directed_percentiles.shape == (4, 6)
    assert vector.group_scores.shape == (4, 3)
    assert rank_support_score(vector.composite, [0, 1]).strict_separation
    assert not vector.raw.flags.writeable
    assert not vector.composite.flags.writeable


def test_marginal_vector_uses_tie_aware_unit_interval_ranks() -> None:
    trace = np.ones((6, 3), dtype=np.float64)
    vector = build_marginal_diagnostic_vector(trace, window=6)
    assert np.allclose(vector.directed_percentiles, 0.5)
    assert np.allclose(vector.group_scores, 0.5)
    assert np.allclose(vector.composite, 0.5)
