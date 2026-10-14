---
spike: 002b
idea: diagnostic-beam-transfer
name: archived-failure-replay
type: comparison
validates: "Given known paper-policy failures reconstructed from deterministic IID seeds, when all selectors replay the identical hard errors with terminal-path capture, then structured selector transfer can be measured without relying on uniform supports."
verdict: VALIDATED
related: [001, 002a]
tags: [beam, hard-errors, replay, comparison]
---

# Spike 002b: Archived Failure Replay

## What This Validates

Reconstruct deterministic physical errors on which signed LLR failed in the suppression campaign, then rerun every selector while retaining terminal fixed-variable paths. This tests whether failure-conditioned replay exposes selector transfer hidden by balanced uniform supports.

## Research

| Approach | Pros | Cons | Status |
|---|---|---|---|
| Uniform supports at known failure weights | Independent of prior outcomes | Misses rare structured trapping supports | Spike 002a |
| Reconstruct failures from stored RNG seeds | Targets real decoder failures and preserves exact reproducibility | Failure-conditioned; not an IID rate estimate | Chosen |

Six failures per observed physical weight are replayed when available. The result is a mechanism-discovery challenge set, not an unbiased decoder-performance estimate.

## How to Run

```bash
PYTHONPATH=.:src .venv/bin/python .planning/spikes/002-b-archived-failure-replay/run.py
PYTHONPATH=.:src .venv/bin/python .planning/spikes/002-b-archived-failure-replay/verify.py
```

## What to Expect

Every replayed support matches its archived physical error weight. Full per-selector terminal paths, branch counts, logical outcomes, and rescue/regression summaries are written beside an interactive HTML table.

## Observability

`events.json` records archive extraction, per-code replay counts, runtime, and final row totals.

## Investigation Trail

- Created after Spike 002a found zero LP-Tanner failures despite sampling the full archived failure-weight range.
- Reconstructed 198 exact signed-LLR failures from their stored channel rate and RNG seed, spanning seven codes and 1,188 selector runs.
- Compared terminal fixed-variable paths in addition to logical outcomes. Every alternative changed the path on all replayed BB-108, coprime BB-126, GB-254, LP Tanner-1054, and T1-126 failures, yet most of those path changes did not rescue the error.

## Results

**Verdict: VALIDATED.** Exact archived-failure replay is a reproducible and materially more sensitive way to expose structured hard supports than uniform-by-weight sampling. It is a discovery tool, not an unbiased performance estimate.

| Code | Replayed signed failures | Best alternative | Remaining failures | Rescues | Regressions observable? |
|---|---:|---|---:|---:|---|
| BB-108 | 27 | Message sign / uncertainty×instability | 25 | 2 | No; selected on signed failures |
| Color d=3 | 7 | Tie | 7 | 0 | No |
| Coprime BB-126 | 30 | Tie | 30 | 0 | No |
| GB-254 | 34 | Tie | 34 | 0 | No |
| LP Tanner-1054 | 55 | Tie | 55 | 0 | No |
| T1-126 | 26 | Uncertainty×instability | 25 | 1 | No |
| 4D toric L=2 | 19 | Hard flips / rewinding | 15 | 4 | No |

The replay confirms that a different ordering can traverse a different beam path without improving decoding: coprime BB-126, GB-254, and LP Tanner-1054 changed all 119 alternative-policy paths and rescued none. That is the strongest negative result of this spike.

BB-108 is the cleanest new transfer candidate because message sign changes improve both the balanced screen (+2 net) and failure replay (2 rescues). T1's single uncertainty-instability rescue is only a weak lead. The 4D-toric replay is conditioned on signed failures, so hard flips and rewinding appear best there; it does not overturn the balanced-screen and IID evidence favoring message sign changes because regressions cannot be measured in this selected sample.

### Comparison decision

Spike 002b is the preferred mechanism-discovery variant for rare structured failures, while Spike 002a remains required for regression measurement. A selector advances only when both views are interpreted together. The promoted set is:

- 4D toric: message sign changes as the primary selector; rewinding as a secondary mechanism probe.
- BB-108: message sign changes.
- T1-126: uncertainty×instability as a low-confidence exploratory candidate.

No selector is promoted for color d=3, coprime BB-126, GB-254, or LP Tanner-1054 from path disagreement alone.
