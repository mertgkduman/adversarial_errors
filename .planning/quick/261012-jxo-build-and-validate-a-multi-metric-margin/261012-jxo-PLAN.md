---
quick_id: 261012-jxo
title: Build and validate a multi-metric marginal-dynamics support vector
status: complete
created: 2026-10-12
---

# Goal

Determine which marginal-dynamics statistic retains the most stabilizer-support information, then build a fixed, interpretable per-qubit diagnostic vector and an equal-weight rank-fusion score without fitting weights on the evaluated examples.

# Diagnostic contract

- Candidate components: low absolute time-mean LLR, high RMS deviation, high period-two amplitude, high sign-flip rate, and low lag-two residual.
- Information-retention audit: tie-aware AUROC in both orientations, reported as `max(AUROC, 1-AUROC)` only to measure whether a scalar contains support information. Operational score directions remain fixed from the physical interpretation above.
- Composite: convert each directed component to a within-trace percentile rank and average the five ranks. This prevents units or clipping scale from dominating and uses no fitted weights.
- Populations: the seven existing primary code examples and all 720 retained Gross configurations.
- Windows: six-iteration tail as primary; all 20 iterations as a sensitivity check.
- Validation target: known full stabilizer support. This oracle label is used only to evaluate the diagnostic, not to construct its per-qubit features.

# Tasks

- [x] Add reusable feature-vector and rank-fusion diagnostics with unit tests.
- [x] Evaluate scalar information retention and the vector across existing codes and the Gross sweep.
- [x] Build and execute an inspectable notebook/HTML analysis with per-code and Gross results.
- [x] State which metric retained the most information, where the vector helps, and the remaining detector caveats.

# Verification

- Feature directions and percentile ranks have exact synthetic tests.
- All retained traces reconcile to their supports and finite feature matrices.
- Notebook executes top-to-bottom with no error outputs.
- Consequential aggregate results are independently recomputed from saved evaluation rows.
