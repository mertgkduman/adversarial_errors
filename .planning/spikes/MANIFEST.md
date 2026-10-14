# Spike Manifest

## Ideas

### diagnostic-beam-transfer
Determine when a diagnostic that localizes half-stabilizer degeneracy also improves the branch-variable ordering of a finite-width quantum BP beam decoder, and turn the result into a code-, noise-, and architecture-aware transfer map.

**Requirements:**

- Compare every promising code-specific rule against signed LLR accumulation on identical paired errors.
- Keep branch-variable selection separate from signed-LLR path pruning so the selector remains the controlled variable.
- Distinguish diagnostic localization, branch opportunity, path disagreement, and logical-outcome improvement rather than treating them as one signal.
- Run confirmation rates in the error-suppression regime and descend from the largest qualified rate.
- Stratify selector outcomes by physical-error weight and syndrome class whenever stored evidence permits it.
- Test 4D toric L=3 as a scale control for the strong L=2 result.

## Spikes

| # | Idea | Name | Type | Validates | Verdict | Tags |
|---|------|------|------|-----------|---------|------|
| 001 | diagnostic-beam-transfer | Branch-opportunity transfer gate | standard | Given every existing code and promising diagnostic, when diagnostic margin, root-exit frequency, selector disagreement, and outcome divergence are combined, then pairs capable of benefiting from a selector change can be identified. | VALIDATED | beam, diagnostics, gating |
| 002 | diagnostic-beam-transfer | Balanced low-weight selector screen | comparison | Given viable code–metric pairs, when all selectors decode identical errors stratified by weight and syndrome class, then outcome differences reveal which diagnostic transfers and why. | PENDING | beam, low-weight, comparison |
| 003 | diagnostic-beam-transfer | 4D-toric L=3 scale control | standard | Given the strong L=2 message-sign result, when the same mechanism is tested on L=3 challenge errors, then a family effect can be distinguished from a small-lattice artifact. | PENDING | toric, scaling, beam |
| 004 | diagnostic-beam-transfer | Paired rate-curve confirmation design | standard | Given selectors surviving the challenge screen, when independent paired IID streams descend through the suppression regime, then winner consistency can be confirmed with adequate failures and discordant outcomes. | PENDING | iid, rates, confirmation |
