---
quick_id: 261012-uih
title: Add a literature diagnostics chapter across every tested code
status: complete
created: 2026-10-12
---

# Goal

Source-lock six recent BP-dynamics diagnostics, implement exact binary forms and clearly labeled BP4 CSS-sector adaptations, exhaustively evaluate every canonical half of every X stabilizer across all ten previously studied code instances, and add a comprehensive literature-diagnostics chapter to the existing HTML report.

# Source-locked diagnostics

- Beam Search reliability: `abs(sum_t L_i[t])`, expected low on ambiguous support.
- BP–Tesseract variation: mean absolute probability step over the final 20% of iterations.
- BP–Tesseract combined reliability gate: final posterior uncertainty times tail probability variation.
- Multistage Rewinding candidate score: published `M_i=N_i/(D_i+epsilon)` with `(c_U,c_E,c_O)=(0.5,0.3,0.2)`.
- MS-PI adaptation: count sign changes of variable-to-check messages and aggregate incident-edge counts per variable.
- BP-SF: hard-decision flip count, including the paper's initial all-zero decision.

# Tasks

- [x] Add tested marginal- and message-dynamics implementations for binary BP and BP4 sector projections, preserving existing decoder outputs when diagnostics are disabled.
- [x] Run an exhaustive X-sector campaign over surface d=3/d=7, color d=3/d=7/d=11, BB72, Gross144, 4D toric L=2, X-cube L=3, and B1; retain per-pair metric rows and code/decoder aggregates.
- [x] Extend the reviewed report snapshot and report app with a dedicated Literature diagnostics tab, source definitions, cross-code summary, comprehensive per-code subtabs, and honest exact-versus-adapted labeling.
- [x] Validate counts, recompute sampled metrics independently, run tests, build and visually inspect the report, open it, commit atomically, and update GSD state.

# Verification

- Pure diagnostic unit tests cover exact formulas, tail indexing, zero/tie behavior, and ranking direction.
- Batch instrumentation matches single-step traces and leaves legacy trace arrays unchanged.
- Every enumerated pair passes the existing half/complement proofs and contributes six metrics per decoder.
- Report aggregates reconcile to per-pair rows; all scores and AUROCs are finite.
- The report builds through the preserved Data App runtime and affected tabs render at desktop and narrow widths.
