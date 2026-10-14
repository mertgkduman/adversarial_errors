---
quick_id: 261014-0pn
status: complete
description: Run a high-statistics 4D toric L=2 message-sign versus signed-LLR consistency curve from 0.5 percent down to 0.1 percent and add it to the beam report
---

# 4D Toric L=2 Beam-Policy Consistency Curve

## Goal

Test whether the previously observed message-sign-change advantage over signed LLR accumulation on 4D toric L=2 persists across decreasing physical X-error rates under the unchanged paper-style beam architecture.

## Tasks

- [x] Run fresh paired iid streams at 0.5%, 0.45%, 0.4%, 0.35%, 0.3%, 0.25%, 0.2%, 0.15%, and 0.1%, stopping after both policies have at least 200 logical failures per rate.
- [x] Use exact event-driven sampling only after exhaustively proving all skipped weight-0 and weight-1 errors succeed for both policies.
- [x] Report per-rate failure counts, logical-error estimates, paired rescues/regressions, exact sign tests, and trend consistency.
- [x] Add a dedicated 4D-toric consistency subtab to the beam report and regenerate the portable HTML.
- [x] Verify summaries from archived rows, artifact hashes, tests, and rendered report content; record the outcome in SUMMARY.md.

## Scientific controls

- Both selectors decode the identical physical error and syndrome at every paired trial.
- Beam settings remain min-sum, 30 root iterations, 20 iterations per branch round, beam width 8, at most 10 rounds, first-valid return, warm starts, and signed-LLR path pruning.
- The new streams are independent of the earlier suppression campaign and use a common stopping rule for both policies.
- Rate-wise direction, effect size, and paired discordance are reported without pooling away reversals.
