from __future__ import annotations

from scripts.run_gb254_beam_architecture_sweep import _selection_key, _summarize_paired_rows


def _row(sample: int, policy: str, failed: bool, path: str, branches: int) -> dict[str, object]:
    return {
        "sample_index": sample,
        "policy": policy,
        "logical_failure": failed,
        "terminal_fixed": path,
        "branches_evaluated": branches,
    }


def test_paired_screen_summary_counts_policy_separation() -> None:
    rows = [
        _row(0, "signed_llr_accumulation", False, "a", 2),
        _row(0, "message_sign_changes", True, "b", 4),
        _row(1, "signed_llr_accumulation", True, "c", 8),
        _row(1, "message_sign_changes", False, "d", 8),
        _row(2, "signed_llr_accumulation", True, "e", 0),
        _row(2, "message_sign_changes", True, "e", 0),
    ]
    summary = _summarize_paired_rows(rows)
    assert summary["leader_rescues"] == 1
    assert summary["leader_regressions"] == 1
    assert summary["discordant_outcomes"] == 2
    assert summary["both_fail"] == 1
    assert summary["terminal_path_differences"] == 2
    assert summary["branch_count_differences"] == 1
    assert summary["active_searches"] == 2


def test_selection_prefers_outcome_separation_before_width() -> None:
    narrower = {
        "discordant_outcomes": 2,
        "terminal_path_differences": 10,
        "beam_width": 16,
        "initial_iterations": 2,
    }
    wider = {
        "discordant_outcomes": 1,
        "terminal_path_differences": 20,
        "beam_width": 32,
        "initial_iterations": 2,
    }
    assert _selection_key(narrower) > _selection_key(wider)


def test_selection_tie_breaks_toward_wider_earlier_search() -> None:
    earlier = {
        "discordant_outcomes": 1,
        "terminal_path_differences": 20,
        "beam_width": 32,
        "initial_iterations": 2,
    }
    later = {**earlier, "initial_iterations": 4}
    narrower = {**earlier, "beam_width": 16}
    assert _selection_key(earlier) > _selection_key(later)
    assert _selection_key(earlier) > _selection_key(narrower)
