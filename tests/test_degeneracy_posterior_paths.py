"""Verify physical and effective path normalizations with small independent sums."""

import numpy as np
import pytest

pytest.importorskip("bp_registry")

from adversarial_errors.codes import color_code
from adversarial_errors.degeneracy_posterior_paths import event_posteriors


def test_branch_conditioning_uses_original_mass():
    code = color_code(3)
    zero = np.zeros(code.n, dtype=np.uint8)
    stabilizer = code.hx[0]
    candidates = np.vstack((zero, stabilizer))
    index = int(np.flatnonzero(stabilizer)[0])
    p = .1
    result = event_posteriors(
        candidates, zero, code, "x_bsc", p, "beam", "x",
        {"fixed": [(index, 1)], "candidate": stabilizer},
    )
    ratio = (p / (1 - p)) ** np.count_nonzero(stabilizer)
    assert np.isclose(result["retained_original_mass"], ratio / (1 + ratio))
    assert np.isclose(result["original_top_probability"], 1 / (1 + ratio))
    assert result["conditioned_top_probability"] == 1
    assert result["proposal_probability"] == 1
    assert result["all_original_leaders_displaced"]


def test_tilt_only_changes_the_effective_law():
    code = color_code(3)
    zero = np.zeros(code.n, dtype=np.uint8)
    stabilizer = code.hx[0]
    candidates = np.vstack((zero, stabilizer))
    offsets = np.zeros(code.n)
    offsets[np.flatnonzero(stabilizer)[0]] = -20
    result = event_posteriors(
        candidates, zero, code, "x_bsc", .1, "priortilt", "x",
        {"offsets": offsets, "candidate": stabilizer},
    )
    assert result["retained_original_mass"] == 1
    assert np.isclose(result["original_gap"], 4 * np.log(9))
    assert np.isclose(result["conditioned_gap"], 20 - 4 * np.log(9))
    assert result["conditioned_leader"] != result["original_leader"]
