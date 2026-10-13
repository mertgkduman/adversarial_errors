---
quick_id: 261013-ldp
title: Rerun general beam decoding in the error-suppression regime
status: complete
date: 2026-10-13
---

# Goal

Replace the high-error, partly saturated general-decoding campaign with a
paired campaign in which every code is evaluated below its empirical decoding
crossover. Retire the current HTML and publish a new report at the original
path.

# Tasks

1. Replace the high-logical-error pilot with an independent qualification
   stage that searches descending physical X-error candidates and selects the
   largest code-specific rate whose best operational beam policy shows error
   suppression. Use a conservative Wilson-bound margin during qualification,
   exclude qualification samples from evaluation, and set the other two rates
   immediately below the qualified maximum.
2. Run BP30 and all six paper-budget beam branch policies on identical random
   errors at all three rates. Preserve the common adaptive stopping rule: stop
   only when the minimum logical-failure count across operational decoders
   reaches 50. Fail rather than publish if the final largest-rate best-operational
   logical-error point estimate is not below its physical rate.
3. Rename the current standalone HTML to
   `beam-metric-comparison-report_retired.html`, preserve its source snapshot
   and old result archive, produce a distinct suppression-regime result
   archive, rebuild the original HTML path from the new evidence, inspect every
   changed report tab, and open the replacement.

# Scientific contract

- Qualification, evaluation, and prior saturated-campaign samples are disjoint.
- Rate selection uses paired outcomes from all operational decoders and is
  isolated from the fresh evaluation stream.
- All policies within an evaluation trial receive the identical error and
  syndrome; only the branch-variable score differs.
- The highest of the three reported rates must satisfy best-operational logical
  error below physical error in the final evaluation, except when exhaustive
  single-error analysis proves that strict suppression is structurally
  impossible under first-valid-return semantics; such exceptions remain in the
  suite and are labeled rather than hidden.
- Report point estimates, Wilson intervals, trial counts, saturation/suppression
  audits, and rate-selection provenance without presenting a code-capacity
  experiment as the paper's circuit-level result.

# Verification

- All 19 codes have three distinct rates and all 57 points meet the 50-failure
  floor for the best operational decoder.
- The best operational logical-error point estimate is below physical error at
  the largest selected rate for every code not proven to have a single-error
  floor; every exception is explicitly audited.
- Run counts, paired keys, summaries, manifests, and checksums reconcile.
- Full tests, report build, offline export, and browser tab/table inspection
  pass before delivery.
