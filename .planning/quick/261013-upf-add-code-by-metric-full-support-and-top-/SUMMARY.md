---
quick_id: 261013-upf
title: Add code-by-metric full-support and top-one recovery grids
status: complete
completed: 2026-10-13
---

# Summary

Added a new **Recovery grids** subtab under **Literature diagnostics** in the primary HTML report.

## Delivered

- Four code-by-metric grids: strict full-support recovery and deterministic leading-qubit recovery, each for binary BP and BP4.
- Six literature diagnostics as rows and the 19 common X-sector codes as columns.
- Every displayed success rate uses exactly three digits after the decimal point.
- Wide tables scroll horizontally while the metric-name column remains fixed.
- The snapshot generator now joins full-support summaries with `results/top1_support/top1_by_code.csv`, validates matching keys and denominators, and records a 228-row reviewed query with definitions and provenance.
- Rebuilt `results/html-report-snapshot.json` and the portable `results/adversarial-errors-report.html`.

## Population

The grids intentionally use the like-for-like population shared by both exhaustive campaigns: 58,236 canonical X-sector half-stabilizer errors across 19 codes, six literature diagnostics, and two decoder factorizations. Candidate-only Z-sector cases and marginal-vector metrics are excluded because strict full-support results were not produced at the same complete 19-code grain.

## Verification

- Reconciled all 228 joined rows: 19 codes × 6 metrics × 2 decoders.
- Checked bounds, code/metric coverage, denominator equality, and representative Gross/color-code values against the source files.
- Data-app build and portable offline export completed successfully.
- Rendered verification passed for tab navigation, all four grids, three-decimal percentages, horizontal overflow, and final completed build status.
- Project test suite passed: `./.venv/bin/python -m pytest -q` (exit 0).

## Preview

`http://127.0.0.1:4173/?view=1&revision=recovery-grids-final`
