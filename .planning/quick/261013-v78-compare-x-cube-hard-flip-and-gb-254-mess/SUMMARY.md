---
quick_id: 261013-v78
title: Compare low-rate exception-code beam selectors
status: complete
completed: 2026-10-13
commit: fe04906
---

# Summary

Compared the code-specific half-stabilizer diagnostic leaders against signed LLR accumulation under paper-style beam search at the six requested low physical-error rates.

## Delivered

- X-cube L=3: hard-decision flip count versus signed LLR at 0.05%, 0.1%, and 0.2%.
- GB-254: message sign changes versus signed LLR at 0.1%, 0.25%, and 0.5%.
- Identical paired IID error streams and a common stopping rule requiring at least 50 logical failures for both policies at every point.
- Exact event-driven acceleration: all skipped low-weight strata were first exhaustively proved successful under both policies.
- Complete manifests, compressed decoded-candidate rows, policy summaries, paired summaries, Wilson intervals, failure-weight distributions, and artifact hashes in `results/exception_beam_performance/`.
- A new top-level **X-cube & GB-254** report tab with Overview, Policy results, and Methods & validation subtabs.

## Result

The alternatives did not outperform signed LLR accumulation. Across 307,071,143 paired IID errors, there were zero rescues, zero regressions, and zero discordant logical outcomes.

- X-cube L=3: all 150 logical failures were syndrome-valid wrong-logical-coset returns from initial BP. Beam branching never activated, so neither selector was consulted.
- GB-254: beam search activated on all 150 logical-failure trials, but both selectors exhausted the beam budget without a syndrome-valid correction and had identical branch counts.
- At the largest requested rates, observed L/P was 0.166528 for X-cube and 0.056158 for GB-254, so both were clearly in the error-suppression regime.

## Validation

- Exhaustively verified all 82 X-cube errors through weight 1 and all 2,731,390 GB-254 errors through weight 3 under both policies before event-driven skipping.
- Reconciled all 153,136 stored candidate-policy rows against the 12 policy summaries and six paired summaries.
- Verified artifact hashes in `_COMPLETE.json`.
- Focused beam/campaign tests passed (10 tests).
- Full project test suite passed (exit 0).
- Data-app build, subtab interaction checks, completed-state refresh, and portable offline export passed.

## Preview

`http://127.0.0.1:4174/?revision=exception-low-rate-final&view=1`
