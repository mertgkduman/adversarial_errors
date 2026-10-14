---
spike: 001
idea: diagnostic-beam-transfer
name: branch-opportunity-transfer-gate
type: standard
validates: "Given every existing code and promising diagnostic, when diagnostic margin, branch exposure, selector disagreement, and logical-outcome divergence are combined, then pairs capable of benefiting from a selector change can be identified."
verdict: VALIDATED
related: []
tags: [beam, diagnostics, gating]
---

# Spike 001: Branch-Opportunity Transfer Gate

## What This Validates

Given the complete suppression-regime campaign and the half-stabilizer literature-diagnostic summaries, determine whether a cheap evidence gate can distinguish codes where a branch selector has no opportunity to matter from codes with observed branch or logical-outcome sensitivity.

## Research

This is a project-internal data integration question, so no external dependency research is required. The spike uses only archived, reviewed project evidence.

| Approach | Evidence | Pros | Cons | Status |
|---|---|---|---|---|
| Logical outcomes only | General suppression campaign | Directly measures decoder quality | Misses latent selector sensitivity when outcomes tie | Included |
| Branch exposure only | `branches_evaluated` | Detects whether a selector is invoked | Activation alone does not imply path sensitivity | Included |
| Branch/correction disagreement | Paired branch counts and correction weights | Detects operational divergence without storing full paths | Correction weight is only a path proxy | Included with limitation |
| Full terminal-path comparison | Masked-variable sequences | Strongest direct path evidence | Not retained by the earlier general campaign | Deferred to Spike 002 |

**Chosen approach:** combine diagnostic margin, active-search exposure, branch-count differences, correction-weight differences, and paired logical rescues/regressions. Treat terminal-path evidence as unavailable rather than fabricating it.

## How to Run

```bash
PYTHONPATH=src .venv/bin/python .planning/spikes/001-branch-opportunity-transfer-gate/analyze.py
```

## What to Expect

The script writes a code-level CSV, a JSON summary, and an interactive HTML transfer-gate table. Each code is classified as control, root-limited, latent-path-sensitive, observed-positive-transfer, observed-negative-transfer, or no-observed-transfer.

## Observability

`events.json` records input discovery, row counts, code-level classifications, runtime, and errors with ISO timestamps. The HTML includes the reviewed metrics and gate rationale.

## Investigation Trail

- The earlier general archive does not retain terminal masked-variable sequences. The spike therefore uses branch-count and returned-correction-weight disagreement as explicitly labeled path proxies.
- The first implementation looked only in the original literature-diagnostics directory. Seven extended-suite codes therefore had missing diagnostic fields. The analyzer now resolves both diagnostic archives, and verification rejects missing values for every non-paper leader.
- Classification initially labeled X-cube as a paper-leader control before considering branch exposure. Reordering the gate exposed the more important fact: its selector is never invoked on the archived IID population.

## Results

**VALIDATED.** The gate scanned all 9,387,560 archived run rows and classified all 19 codes with internally reconciled paired evidence.

- **Observed positive transfer:** 4D toric L=2 and LP Tanner-1054.
- **Observed negative transfer:** BB-108, coprime BB-126, and T1-126.
- **Latent path sensitivity:** color d=3 changes branch counts and returned correction weights on all 149 active trials, but logical outcomes tie.
- **No observed transfer:** GB-254 activates search on 150 trials but shows no retained branch-count, correction-weight, or logical difference under the paper architecture.
- **Root-limited:** X-cube L=3 has zero active searches; branch-selector choice cannot affect those archived outcomes.
- Eleven codes use signed LLR itself as the diagnostic leader and remain controls rather than alternative-selector candidates.

The diagnostic gap alone is not a sufficient promotion criterion. LP Tanner has a 97.1-point strict-recovery advantage but only one archived rescue; BB-108 has a 10-point strict-recovery advantage yet 32 regressions and no rescues. Branch opportunity and paired outcomes must therefore gate the expensive experiments.
