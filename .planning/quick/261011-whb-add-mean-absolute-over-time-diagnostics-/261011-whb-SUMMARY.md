---
quick_id: 261011-whb
status: complete
completed: 2026-10-11
implementation_commits:
  - 8df98e5
  - 6b053d6
---

# Mean-absolute-over-time diagnostic

## Outcome

Added the order-sensitive diagnostic requested by the user. The toolkit and report now retain both `mean_q(abs(mean_t(value)))`, labeled `|time mean|`, and `mean_q(mean_t(abs(value)))`, labeled `mean |value|`, for binary BP and BP4.

## Delivered

- Added immutable per-variable `temporal_mean_absolute` arrays and support-level `mean_averaged_abs_llr`/`sum_averaged_abs_llr` metrics to scalar diagnostics.
- Added regression coverage proving that an alternating `+2/-2` trace has zero `|time mean|` and `mean |value| = 2`.
- Recomputed the new support and per-qubit values from all retained NPZ traces without rerunning or altering the original campaigns.
- Added `Tail mean |value|` to the cross-code, color progression, locality, control, and support tables.
- Added binary mean `|LLR|`, BP4 mean `|contrast|`, and BP4 any-error mean `|LLR|` columns to every per-qubit marginal table.
- Added explanatory labels and summary prose distinguishing cancellation from genuinely small beliefs.

## Notable result

- Surface d=7 BP4 has `|time mean| = 0.000305` but `mean |contrast| = 0.555758`, exposing a nearly perfect sign-canceling two-cycle.
- The stable boundary-color split has equal values for the two metrics, confirming a persistent same-sign bias rather than cancellation.
- Gross-code binary BP has `|time mean| = 0.115484` but `mean |LLR| = 25.763401`.

## Verification

- `./.venv/bin/pytest -q` — 36 passed.
- Verified the inequality `mean |value| >= |time mean|` for all 228 support rows and all 3,118 per-qubit rows for binary, BP4 contrast, and BP4 any-error fields.
- Source-backed report build and 74.7 MB offline export succeeded.
- Verified new summary, support, and per-qubit columns in the live browser; the completed 319 px view has no document-level horizontal overflow.

## Commits

- `8df98e5` — scalar diagnostic and regression coverage.
- `6b053d6` — reviewed snapshot, report columns, explanatory copy, and portable HTML.
