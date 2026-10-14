---
name: spike-findings-adversarial_errors
description: Implementation blueprint from spike experiments. Requirements, proven patterns, and verified knowledge for building diagnostic-to-beam transfer experiments in adversarial_errors. Auto-loaded during implementation work.
---

<context>
## Project: adversarial_errors

### diagnostic-beam-transfer

Determine when a diagnostic that localizes half-stabilizer degeneracy also improves the branch-variable ordering of a finite-width quantum BP beam decoder, and turn the result into a code-, noise-, and architecture-aware transfer map.

Spike sessions wrapped: 2026-10-14
</context>

<requirements>
## Requirements

- Compare every promising code-specific rule against signed LLR accumulation on identical paired errors.
- Keep branch-variable selection separate from signed-LLR path pruning so the selector remains the controlled variable.
- Distinguish diagnostic localization, branch opportunity, path disagreement, and logical-outcome improvement rather than treating them as one signal.
- Run confirmation rates in the error-suppression regime and descend from the largest qualified rate.
- Stratify selector outcomes by physical-error weight and syndrome class whenever stored evidence permits it.
- Test 4D toric L=3 as a scale control for the strong L=2 result.
- Treat adversarial and balanced challenge-set gains as mechanism evidence; promote a selector only after a fresh paired IID confirmation curve under the target channel.
- Use paired rescue/regression counts and an exact paired test as the primary selector-comparison endpoint.
</requirements>

<findings_index>
## Feature Areas

| Area | Reference | Key Finding |
|------|-----------|-------------|
| Transfer gating | `references/transfer-gating.md` | Diagnostic margin is insufficient; branch exposure, path divergence, and paired outcomes form the promotion gate. |
| Structured challenge screening | `references/structured-challenge-screening.md` | Balanced supports and exact failure replay are complementary mechanism probes, but neither estimates IID performance. |
| Paired IID confirmation | `references/paired-iid-confirmation.md` | A fresh paired suppression-regime curve is mandatory because challenge winners can reverse under IID noise. |

## Source Files

Original spike READMEs and executable/verification scripts are preserved in `sources/` for complete reference.
</findings_index>

<metadata>
## Processed Spikes

- 001-branch-opportunity-transfer-gate
- 002-a-balanced-uniform-selector-screen
- 002-b-archived-failure-replay
- 003-4d-toric-l3-scale-control
- 004-paired-rate-curve-confirmation
</metadata>
