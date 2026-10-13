---
quick_id: 261013-ldp
status: complete
completed: 2026-10-13
implementation_commits:
  - e84c1cd
  - 0f65085
---

# Suppression-regime general beam campaign

## Result

Retired the saturated high-noise report and ran a fresh 19-code random-X campaign below each code's empirical crossover. Independent qualification errors selected a conservative maximum rate, evaluation used disjoint paired errors at three nearby rates, and every code-rate stream continued until the best operational decoder accumulated at least 50 logical failures.

All 19 largest-rate points have logical error below physical error for both the best decoder and the paper signed-LLR policy. Across all 57 points, 56 suppress; the lone exception is the lowest color-d3 point, consistent with an exhaustively verified one-single-qubit failure floor. The largest color-d3 point still suppresses as requested.

The paper signed-LLR selector is the best fixed policy with 0.717761% macro logical error. The per-code half-stabilizer-trained policy has 0.723068%, with 35 paired rescues and 73 regressions against paper (two-sided sign-test p=0.00032584). The diagnostic leader therefore does not transfer into improved general beam decoding in this corrected regime.

## Artifacts and verification

- 1,173,445 paired errors and 9,387,560 policy rows across 57 code-rate points.
- All archive hashes, row counts, paired keys, shared-error invariants, and eight-policy membership checks pass.
- All 72 tests pass; compileall, snapshot assertions, report build, offline export, and `git diff --check` pass.
- Browser inspection confirmed the overview, all 57 suppression-audit rows, all 222 qualification attempts, and the deterministic trial audit sample.
- Replacement report: `results/beam-metric-comparison-report.html`.
- Retired report: `results/beam-metric-comparison-report_retired.html`.
- Complete raw archive: `results/general_beam_performance_suppression/`.

