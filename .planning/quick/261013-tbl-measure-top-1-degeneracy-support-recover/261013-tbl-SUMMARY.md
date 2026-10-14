---
quick_id: 261013-tbl
title: Measure top-1 degeneracy-support recovery
status: complete
date: 2026-10-13
commits:
  - 6b2f281
  - 6230bfb
---

# Summary

Implemented a tie-aware top-1 support evaluator and replayed every retained
exhaustive half-stabilizer population: 63,529 pairs across 22 code/sector cases
and 19 distinct codes, for binary BP and BP4.

## Main results

- Binary BP macro winner: 20-iteration sign-flip rate, 91.60% deterministic
  top-1 recovery and 92.16% with fractional tie credit.
- BP4 macro winner: message-sign changes, 90.96% deterministic and 90.97%
  fractional-tie recovery.
- Pair-weighted micro winner for both decoders: hard-decision flip count,
  reaching 96.40% for binary BP and 95.45% for BP4.
- At least one metric was perfect on 18 of 22 code/sector cases for each
  decoder. Color d=7/d=11 and X-cube remained the principal exceptions.
- The weaker one-branch target favors sign/message/hard-decision dynamics over
  RMS or the fixed composite vector, unlike complete-support recovery.

## Delivered

- Added `evaluate_top_one_support` with deterministic index-first, fractional,
  any-tied, all-tied, and chance-baseline measures.
- Added `scripts/run_top1_support_evaluation.py` for reproducible exhaustive
  replay and summary-only regeneration.
- Published aggregate CSV/JSON, manifest, completion hashes, and `RESULTS.md`
  under `results/top1_support/`.
- Extended `DIAGNOSTIC_METRICS.md` with the top-1 evaluation definition.

## Verification

- Full test suite: 74 passed.
- 1,144 expected aggregate rows: 22 cases × 2 decoders × 26 metric
  configurations.
- No tie-order, rate-bound, denominator, or artifact-integrity violations.
- `git diff --check` passed.

## Commits

- `6b2f281` — `feat: evaluate top-one support recovery`
- `6230bfb` — `results: publish top-one support campaign`
