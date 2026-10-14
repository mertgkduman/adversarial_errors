from __future__ import annotations

from scripts.run_toric4d_policy_consistency import (
    LEADER_POLICY,
    PAPER_POLICY,
    RATES,
    _paired_summary,
)


def _row(trial: int, policy: str, failed: bool, branches: int, path: str) -> dict[str, object]:
    return {
        "trial": trial,
        "policy": policy,
        "logical_failure": failed,
        "branches_evaluated": branches,
        "terminal_fixed": path,
    }


def test_requested_rate_curve_descends_from_existing_points() -> None:
    assert RATES[:3] == (0.005, 0.0045, 0.004)
    assert RATES[-1] == 0.001
    assert all(left > right for left, right in zip(RATES, RATES[1:]))


def test_paired_summary_includes_proven_safe_joint_successes() -> None:
    rows = [
        _row(2, PAPER_POLICY, True, 4, "a"),
        _row(2, LEADER_POLICY, False, 2, "b"),
        _row(5, PAPER_POLICY, False, 2, "c"),
        _row(5, LEADER_POLICY, True, 2, "d"),
        _row(8, PAPER_POLICY, True, 0, "e"),
        _row(8, LEADER_POLICY, True, 0, "e"),
    ]
    summary = _paired_summary(
        rows,
        rate_index=0,
        error_rate=0.005,
        trials=20,
        safe_skipped_trials=17,
        decoded_candidate_trials=3,
    )
    assert summary["leader_rescues"] == 1
    assert summary["leader_regressions"] == 1
    assert summary["both_fail"] == 1
    assert summary["both_succeed"] == 17
    assert summary["discordant_outcomes"] == 2
    assert summary["active_searches"] == 2
    assert summary["terminal_path_differences"] == 2
