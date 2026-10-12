---
quick_id: 261011-whb
status: complete
description: Add mean absolute over time diagnostics as report columns for binary BP and BP4
---

# Mean-absolute-over-time diagnostic

1. Extend scalar diagnostics with the per-variable temporal mean of absolute beliefs and a support-level mean, with regression tests that distinguish it from the absolute temporal mean.
2. Recompute the new binary and BP4 values from retained traces in the reviewed snapshot, and add clearly labeled columns to summary, locality, support, and per-qubit tables.
3. Rebuild and export the portable report, verify the new columns and responsive layout in the existing browser view, and record completion in GSD state.
