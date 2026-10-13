---
quick_id: 261013-1mh
title: Test whether half-stabilizer diagnostic leaders improve beam branching
status: complete
date: 2026-10-13
implementation_commit: 4a6fdb6
---

# Summary

Implemented a configurable masked-BP beam decoder, evaluated six literature
diagnostics plus a trained per-code policy and support oracle on a disjoint
held-out half-stabilizer population, and produced a separate reviewed HTML
report with complete code-level and run-level evidence.

## Result

- The diagnostic leader tied for best logical-then-syndrome success on 18 of
  19 codes.
- It remained best after using mean branch count as a tie-breaker on only 10 of
  19 codes.
- The trained-leader policy achieved 90.4% pooled logical success; uncertainty
  × instability was the best fixed metric at 93.5%.
- The 4D toric L=2 code was the decisive counterexample: message sign changes
  led support AUROC but reached 31.25% logical success, versus 100% for
  uncertainty × instability.
- Training support AUROC correlated moderately with logical success and had
  essentially no relationship with search effort.

## Artifacts

- `src/adversarial_errors/beam.py`
- `scripts/run_beam_metric_comparison.py`
- `scripts/build_beam_report_snapshot.py`
- `results/beam_metric_comparison/`
- `results/beam-metric-report-snapshot.json`
- `results/beam-metric-comparison-report.html`

## Verification

- 68 project tests passed.
- Targeted beam and diagnostic tests passed (12 tests).
- Result reconciliation passed: 19 codes, 291 held-out pairs, 2,328 unique
  policy runs, and 152 code-policy summaries.
- The split Data App build and 5.1 MB offline export completed successfully.
- Summary, metric comparison, methods, and the full run table were inspected in
  the browser; charts and tab navigation rendered correctly.
- Ruff was unavailable in the locked environment, so compileall and the full
  test suite were used for static/runtime verification.

## Commit

Implementation: `4a6fdb6` (`feat: compare diagnostics as beam branch selectors`)
