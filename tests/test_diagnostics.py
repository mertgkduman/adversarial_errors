import numpy as np

from adversarial_errors.diagnostics import (
    bp4_projections,
    diagnose_scalar_trace,
    rank_support_score,
    tail_score_vectors,
)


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
