# Adversarial Errors in Quantum BP Decoding

## What This Is

Adversarial Errors is a Python research toolkit for constructing half-stabilizer errors in quantum error-correcting codes and measuring how belief-propagation decoders behave on the resulting posterior degeneracy. It provides reproducible experiments across surface codes, color codes, the canonical bivariate-bicycle `[[72,12,6]]` code, and the gross `[[144,12,12]]` code, with both binary CSS-sector BP and quaternary BP4 decoding.

## Core Value

Make the half-stabilizer ambiguity directly observable through reproducible per-iteration marginal traces and quantitative diagnostics.

## Requirements

### Validated

(None yet — ship to validate)

### Active

- [ ] Represent and validate the target quantum codes, including even-weight stabilizer checks.
- [ ] Construct complementary errors by splitting a stabilizer support into equal halves.
- [ ] Run binary BP independently on CSS X/Z sectors under a configurable binary symmetric channel.
- [ ] Run BP4 under a configurable depolarizing channel while retaining quaternary posterior information.
- [ ] Trace bit/qubit marginals or LLRs at every decoder iteration.
- [ ] Compute moving or fixed-window iteration averages and deviations for each adversarial half and its complement.
- [ ] Compare adversarial behavior across surface, color, `[[72,12,6]]`, and `[[144,12,12]]` code families.
- [ ] Export reproducible, analysis-ready experiment records and summary diagnostics.

### Out of Scope

- Odd-weight stabilizer codes — explicitly deferred until the even-weight experiments establish a baseline.
- Hardware execution and device-specific calibration — this project studies decoder behavior through classical simulation.
- Neural or learned decoders — v1 isolates bit-wise BP and BP4 behavior.
- A production graphical interface — v1 prioritizes a Python API, CLI, structured outputs, and research plots.

## Context

For an even-weight stabilizer, an error supported on exactly half of that stabilizer and the complementary half differ by the stabilizer itself. They therefore represent the same syndrome and logical equivalence class and can have the same posterior under a symmetric channel. Bit-wise marginalization can obscure that global equivalence: beliefs may oscillate, settle near zero LLR, or otherwise fail to identify either representative even when the total coset probability is meaningful.

The project will generate these adversarial pairs deliberately, decode them, and preserve the complete iteration history instead of retaining only a final hard decision. Primary diagnostics include the absolute LLR after averaging over a configurable set of iterations, deviations around that average, convergence or oscillation measures, syndrome satisfaction, and decoder success at the equivalence-class level. Experiments begin with even-weight stabilizers across several code families; odd-weight constructions are a later research stage.

The intended users are researchers investigating quantum LDPC decoding, degeneracy, and failure modes of bit-wise marginal decoders. Runs must be deterministic from recorded seeds and parameters so figures and tables can be regenerated.

## Constraints

- **Language**: Python — supports scientific iteration, sparse linear algebra, notebooks, plotting, and reusable command-line experiments.
- **Decoder models**: Both binary CSS-sector BP and quaternary BP4 are required in v1 — conclusions should not depend on only one posterior factorization.
- **Initial code suite**: Surface codes, color codes, the canonical bivariate-bicycle `[[72,12,6]]` code, and the gross `[[144,12,12]]` code — comparisons across all four are part of v1.
- **Code inputs**: Ship built-in generators/data for the named codes and accept external binary symplectic or CSS check matrices for extension.
- **Reproducibility**: Every result records code parameters, stabilizer identity, chosen half, complement, channel parameters, decoder configuration, iteration count, and random seed.
- **Scientific validity**: Verify commutation, dimensions, stabilizer membership, syndrome equivalence, and complement equivalence before interpreting decoder traces.

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Build a Python research toolkit rather than a notebook-only prototype | Reusable code, testing, batch execution, and custom matrix import are required across multiple code families | — Pending |
| Include all four even-weight code families in v1 | Cross-code comparison is a primary research objective, not a later enhancement | — Pending |
| Support binary BP and BP4 | The adversarial effect should be studied under both CSS-sector and joint Pauli marginalization | — Pending |
| Preserve per-iteration beliefs | Final decoder outputs alone cannot reveal oscillation, averaging behavior, or deviations | — Pending |
| Defer odd-weight stabilizer codes | Even-weight half/complement pairs provide the clean baseline experiment | — Pending |

## Evolution

This document evolves at phase transitions and milestone boundaries.

**After each phase transition**:
1. Requirements invalidated? → Move to Out of Scope with reason
2. Requirements validated? → Move to Validated with phase reference
3. New requirements emerged? → Add to Active
4. Decisions to log? → Add to Key Decisions
5. "What This Is" still accurate? → Update if drifted

**After each milestone**:
1. Full review of all sections
2. Core Value check — still the right priority?
3. Audit Out of Scope — reasons still valid?
4. Update Context with current state

---
*Last updated: 2026-10-11 after initialization*
