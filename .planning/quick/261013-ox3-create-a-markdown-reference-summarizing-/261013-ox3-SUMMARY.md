---
quick_id: 261013-ox3
title: Summarize implemented diagnostic metrics
status: complete
date: 2026-10-13
commit: fedcc3c
---

# Summary

Created `DIAGNOSTIC_METRICS.md` as the project-wide reference for diagnostic
quantities used in the half-stabilizer experiments.

## Delivered

- Defined the direct marginal-trace metrics and distinguished
  `abs(mean(LLR))` from `mean(abs(LLR))`.
- Documented binary and BP4 scalar projections, including stabilizer-local
  contrast, sector LLRs, identity-versus-any-error LLR, and Pauli entropy.
- Recorded all six literature-derived dynamics scores with formulas, ranking
  direction, adaptation notes, and source links.
- Described the fixed six-component diagnostic vector and its label-free rank
  fusion.
- Separated operational diagnostics from ground-truth evaluation measures:
  directed/retention AUROC, precision at support size, strict separation,
  separation margin, and beam support-hit rate.
- Included affine probability-space averaging and interpretation limitations.

## Verification

- Cross-checked formulas and directions against `diagnostics.py`, `batch.py`,
  `beam.py`, and the completed experiment records.
- Confirmed the Markdown is nonempty and `git diff --check` passes.

## Commit

- `fedcc3c` — `docs: summarize diagnostic metrics`
