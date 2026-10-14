---
quick_id: 261014-0pn
status: complete
implementation_commit: 80ccb1b
completed: 2026-10-14
---

# 4D Toric L=2 Beam-Policy Consistency — Summary

## Outcome

Message-sign-change branching beat signed-LLR-accumulation branching at every tested physical X-error rate from 0.50% down to 0.10% under the unchanged paper `beam8_230iters` architecture.

- 4,621,442 paired IID errors across nine independent rate streams.
- 475 message-sign rescues versus 211 regressions, for 264 net rescues.
- 69.242% message-sign wins among 686 discordant outcomes.
- Pooled descriptive paired exact p-value: 2.696e-24.
- Failure reduction ranges from 5.2% at 0.50% to 22.2% at 0.10%; it is positive at every rate but not monotone point-to-point.
- Per-rate sign tests are individually above 0.05 at 0.50%, 0.40%, and 0.35%; the remaining six rate points are below 0.05.

## Scientific controls

- Both selectors decoded identical errors and syndromes within each pair.
- Every rate stopped only after both policies had at least 200 logical failures.
- All 97 weight-0/1 errors were exhaustively proved successful under both policies before event-driven skipping.
- Every observed logical failure was syndrome-valid and differed by a nontrivial logical operator.
- Signed-LLR path pruning and every beam setting other than the branch-variable selector were fixed.

## Deliverables

- Reproducible runner: `scripts/run_toric4d_policy_consistency.py`
- Complete artifact archive: `results/toric4d_policy_consistency/`
- Dedicated first report tab with result narrative, trend chart, exact rate table, policy intervals, and validation evidence.
- Updated portable report: `results/beam-metric-comparison-report.html`

## Verification

- All five archived artifact hashes and byte counts match `_COMPLETE.json`.
- 61,579 explicit candidate pairs and all paired rescue/regression counts reconcile from `runs.csv.gz`.
- Trial totals reconcile as proven-safe skips plus decoded candidates at every rate.
- Full project test suite passed: 82 tests.
- Data-app authored content build passed; normal-width live preview and offline export were inspected.

## Interpretation

For 4D toric L=2, the half-stabilizer diagnostic leader does transfer to better general beam-decoding performance across this rate range. This remains code- and architecture-specific evidence, not a universal rule connecting support recovery to beam performance.
