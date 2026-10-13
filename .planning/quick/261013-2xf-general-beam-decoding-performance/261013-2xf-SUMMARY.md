---
quick_id: 261013-2xf
title: Compare paper-faithful beam branching policies under general random errors
status: complete
date: 2026-10-13
implementation_commit: d24a088
---

# Summary

Implemented the paper's min-sum `beam8_230iters` configuration, ran a paired
adaptive general-random-error campaign across all 19 codes, and added a General
decoding chapter with complete evidence to the existing standalone beam report.

## Result

- Evaluated 4,186 paired X-error instances at 57 code-specific rate points,
  producing 33,488 reported policy rows.
- Every code-rate stream stopped only after its lowest-failure operational
  decoder reached at least 50 logical failures; all 57 points passed.
- The half-stabilizer-trained policy recorded 33 paired rescues and 30 paired
  regressions versus the paper signed-LLR policy, a net gain of only three
  errors and exact paired sign-test p-value 0.801.
- Macro logical-error rates were 78.300% for signed LLR and 78.263% for the
  trained policy, a negligible 0.037-percentage-point difference.
- Signed LLR was the best fixed branch selector by macro logical-error rate.
- Eleven high-error operating points were saturated and are retained but
  explicitly marked as weak evidence for policy discrimination.

## Artifacts

- `src/adversarial_errors/beam.py`
- `scripts/run_general_beam_performance.py`
- `results/general_beam_performance/`
- `scripts/build_beam_report_snapshot.py`
- `results/beam-metric-report-snapshot.json`
- `results/beam-metric-comparison-report.html`

## Verification

- 71 project tests passed.
- Shared-root multi-policy runs exactly matched independent paper-beam runs in
  correction, branch count, and terminal path.
- Structural reconciliation passed: 19 codes, three distinct rates each, 57
  rate points, 4,186 paired errors, 33,488 unique trial-policy keys, and zero
  stopping violations.
- Python compile checks, `git diff --check`, and the protected Data App runtime
  integrity check passed.
- The 25 MB offline report was rebuilt and browser-inspected across Overview,
  By code & rate, All trials, and Methods subtabs. Exact large integer seeds
  are serialized as strings to avoid JavaScript precision loss.
- Ruff was unavailable in the locked environment.

## Commit

Implementation: `d24a088` (`feat: benchmark paper beam policies on random errors`)
