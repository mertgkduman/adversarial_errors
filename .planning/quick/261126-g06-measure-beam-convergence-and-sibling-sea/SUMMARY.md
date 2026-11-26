---
status: complete
completed: 2026-11-26
---

# Measure Beam convergence and sibling search tradeoffs

Executed 58,368 fresh shots on 11 codes, 49,152 independent-seed shots for surface and BB72, 10,752 annotated IID replays, and 293 constructed exact ties at code capacity. The 79 run manifests account for the full planned denominators. The surface and Steane populations were also integrated exhaustively three times, once per noise rate. The output includes 12,165 standard trajectory records and 1,613 intermediate-split continuations.

The bounded frontier had a similar pooled error-rate gain to the complete remaining frontier while using less work. Exact surface results support a depth-gated frontier. BB72's opposite-root improvement repeats on the independent seed. The normalized surface counterexample quantifies a drop in logical class mass even though the second physical correction is lighter.

Checks passed on 32 targeted tests and 20 scalar/compiled differential draws. Verified caps, monotone continuation evidence, raw and trace denominators, exact mass closure, and related class labels.

- `7571322` preserves the deterministic logical bases while reusing incremental elimination.
- `072431b` records the experiment runners, report, and tables.
- Bulk evidence lives in `/work/mg551/adversarial_errors/beam-convergence-261126`.
