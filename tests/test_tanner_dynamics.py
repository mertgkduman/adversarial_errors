from itertools import combinations

import numpy as np
import pytest

from adversarial_errors.algebra import pauli_syndrome
from adversarial_errors.codes import named_code
from adversarial_errors.models import CSSCode
from scripts.study_tanner_sets import DECODERS, evaluate, hard_trace, logical_outcome, replay_marginals, study


@pytest.mark.parametrize("decoder", DECODERS)
def test_zero_syndrome_distinguishes_stabilizer_and_logical_absorbing_supports(decoder):
    code = named_code("surface")
    target = np.zeros(len(code.pauli_checks), dtype=np.uint8)
    words, _, first, _, _ = hard_trace(code, "x", target, decoder, .06, 6)
    assert first == 1
    for support, classification in [
        ((0, 3, 6), "valid_wrong_logical"),
        ((0, 1, 10, 16), "stabilizer_equivalent"),
    ]:
        error = np.zeros(code.n, dtype=np.uint8)
        error[list(support)] = 1
        np.testing.assert_array_equal(pauli_syndrome(code.pauli_checks, error), target)
        assert logical_outcome(code, error, words[0], True) == classification


def test_panel_covers_all_parent_subsets_and_reuses_syndrome_trajectories():
    result = study("color", .06, 6, 4, 3, 1, 17001)
    code = named_code("color")
    for sector, cell in result["sectors"].items():
        symbol = 1 if sector == "x" else 2
        for decoder in DECODERS:
            key = next(key for key in cell["trajectories"] if key.startswith(decoder))
            posterior, = replay_marginals(result, "color", sector, key).values()
            expected = (6, code.n) if decoder == "binary_spa" else (6, code.n, 4)
            assert np.asarray(posterior).shape == expected
        for parent in cell["parents"]:
            support = parent["support"]
            trials = parent["inducing_errors"]
            assert [trial["support"] for trial in trials] == [
                smaller for size in range(1, len(support) + 1) for smaller in combinations(support, size)
            ]
            for decoder in DECODERS:
                localized = [len(t["support"]) for t in trials if t["decoders"][decoder]["localized_never_match"]]
                minimum = min(localized, default=None)
                assert parent["localized_critical_number"][decoder] == minimum
                assert parent["localized_strength_at_critical"][decoder] == localized.count(minimum)
                for trial in trials:
                    evidence = trial["decoders"][decoder]
                    trajectory = cell["trajectories"][evidence["trajectory"]]
                    error = np.zeros(code.n, dtype=np.uint8)
                    error[list(trial["support"])] = symbol
                    assert trajectory["syndrome"] == np.flatnonzero(pauli_syndrome(code.pauli_checks, error)).tolist()
                    matches = [i for i, checks in enumerate(trajectory["residual_checks"], 1) if not checks]
                    assert evidence["first_match"] == min(matches, default=None)


def test_localization_can_span_both_stabilizer_halves():
    code = CSSCode("bell", [[1, 1]], [[1, 1]])
    error = np.array([1, 0], dtype=np.uint8)
    words = np.array([[0, 0], [1, 1]] * 3, dtype=np.uint8)
    target = pauli_syndrome(code.pauli_checks, error)
    checks = np.stack([pauli_syndrome(code.pauli_checks, word) ^ target for word in words])
    trajectory = words, checks, None, "", ""
    assert not evaluate(code, error, (0,), trajectory, 6)["localized_never_match"]
    union = evaluate(code, error, (0, 1), trajectory, 6)
    assert union["localized_never_match"]
    assert union["tail_hard_period"] == 2
