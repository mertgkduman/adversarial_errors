from __future__ import annotations

from scripts.run_exception_beam_performance import (
    CASES,
    _paired_summary,
    _two_sided_binomial,
)


def _row(trial: int, policy: str, failure: bool) -> dict[str, object]:
    return {
        "trial": trial,
        "policy": policy,
        "logical_failure": failure,
    }


def test_requested_exception_case_contract_is_fixed() -> None:
    assert CASES["x-cube-l3"]["leader"] == "hard_decision_flip_count"
    assert CASES["x-cube-l3"]["rates"] == (0.0005, 0.001, 0.002)
    assert CASES["x-cube-l3"]["safe_skip_max_weight"] == 1
    assert CASES["gb-254"]["leader"] == "message_sign_changes"
    assert CASES["gb-254"]["rates"] == (0.001, 0.0025, 0.005)
    assert CASES["gb-254"]["safe_skip_max_weight"] == 3


def test_paired_summary_counts_skipped_safe_trials_as_joint_successes() -> None:
    leader = "message_sign_changes"
    rows = [
        _row(4, "signed_llr_accumulation", True),
        _row(4, leader, False),
        _row(9, "signed_llr_accumulation", False),
        _row(9, leader, True),
        _row(12, "signed_llr_accumulation", True),
        _row(12, leader, True),
    ]
    summary = _paired_summary(
        rows,
        leader,
        code_id="gb-254",
        rate_index=0,
        error_rate=0.001,
        trials=20,
    )
    assert summary["leader_rescues"] == 1
    assert summary["leader_regressions"] == 1
    assert summary["both_fail"] == 1
    assert summary["both_succeed"] == 17
    assert summary["discordant_trials"] == 2
    assert summary["paired_exact_p_value"] == 1.0


def test_exact_sign_test_handles_no_discordance() -> None:
    assert _two_sided_binomial(0, 0) == 1.0
