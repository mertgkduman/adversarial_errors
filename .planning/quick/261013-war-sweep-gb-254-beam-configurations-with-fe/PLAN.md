---
quick_id: 261013-war
status: in_progress
description: Sweep GB-254 beam configurations with fewer root iterations and wider beams to distinguish message-sign changes from signed LLR accumulation
---

# GB-254 Earlier-Branching, Wider-Beam Sweep

## Goal

Determine whether moving the GB-254 branch point earlier and widening the beam separates the paper signed-LLR-accumulation policy from the GB-254-leading message-sign-change policy, then report the selected configuration's low-rate decoding performance.

## Tasks

- [ ] Build a deterministic, paired GB-254 challenge set and sweep shorter pre-branch BP windows with wider beams while holding all other decoder settings fixed.
- [ ] Select the configuration by a predeclared policy-discordance rule and validate any event-driven safe-weight shortcut exhaustively.
- [ ] Run paired low-rate campaigns at 0.1%, 0.25%, and 0.5% until both policies have at least 50 logical errors, with identical sampled errors.
- [ ] Add configuration, screening, validation, and low-rate results to a dedicated report subtab and regenerate the offline HTML.
- [ ] Verify calculations, tests, report rendering, and artifact hashes; record the outcome in SUMMARY.md.

## Scientific controls

- The two policies receive exactly the same error and syndrome on every comparison.
- Only `initial_iterations` and `beam_width` vary in the architecture sweep; update rule, per-round iterations, round cap, and path-pruning score remain fixed.
- Screening results are labeled as a balanced challenge-set comparison, not an iid logical-error-rate estimate.
- Low-rate estimates use iid Bernoulli errors, and skipped low weights are allowed only after exhaustive validation under the selected configuration.
