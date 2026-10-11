# Project Research Summary

**Project:** Adversarial Errors in Quantum BP Decoding
**Domain:** Instrumented quantum error-correction decoder experiments
**Researched:** 2026-10-11
**Confidence:** HIGH overall; MEDIUM until the 72-qubit code label is resolved

## Executive Summary

Build this as an auditable Python package with owned, iteration-steppable binary BP and BP4 kernels. Third-party libraries are useful construction and final-output oracles, but the key requirement—complete marginal history at every iteration—needs a public state/step/snapshot architecture. The sibling `affine_decoder` already establishes the right shape: strict immutable configs and results, deterministic prepared Tanner graphs, fixed numerical policies, trace budgets, complete snapshots, and a separation between operational decoder facts and scientific outcome classification.

The scientific experiment must validate its premise per run. A half-stabilizer error and its complement have identical syndrome and differ by a stabilizer, but equal posterior additionally depends on the channel prior. Under a uniform BSC or depolarizing channel, equal-weight complementary halves satisfy the intended symmetry; biased or nonuniform cases require an explicit prior-ratio check. Diagnostic runs should execute a fixed number of iterations with early stopping disabled, retain raw binary LLRs or four-state BP4 beliefs, and compute declared tail-window averages, deviations, sign flips, period-two amplitude, and entropy afterward.

The main research risk is code identity. Primary and independent sources consistently identify the IBM 72-qubit BB code paired with the gross code as `[[72,12,6]]`, not `[[72,6,12]]`. The project must not silently substitute it. The requirements need either an authoritative `[[72,6,12]]` matrix/recipe or confirmation that the intended target is `[[72,12,6]]`.

## Key Findings

### Recommended Stack

Use Python 3.13.15 with uv 0.12.21, NumPy 2.5.3, SciPy 1.18.1, and Pydantic 2.13.5 to align with the validated local BP4 reference. Use qldpc 0.4.1 and galois 0.4.11 as construction/algebra oracles and ldpc 2.4.1 as a binary BP final-output oracle. Use Matplotlib 3.11.2 for a small fixed figure set. Begin with JSON manifests plus compressed NPZ traces; add PyArrow only for larger campaigns.

### Expected Features

**Must have:**
- authenticated code recipes/matrices and exact algebraic validation;
- canonical half/complement generation and analytical posterior-equality records;
- fixed-iteration binary BP and BP4 with one posterior snapshot per iteration;
- raw full BP4 beliefs plus named scalar projections;
- tail averages, absolute LLRs, deviations, sign flips, oscillation measures, and entropy;
- equivalence-aware outcome classification and reproducible artifacts;
- experiments across surface, color, the resolved 72-qubit target, and `[[144,12,12]]`.

**Should have after the baseline:**
- exhaustive small-check half enumeration;
- alternate schedules, min-sum, damping, and memory BP as controlled interventions;
- immutable campaign shards and Parquet aggregation.

**Defer:**
- odd-weight stabilizers;
- circuit-level noise;
- BP post-processing and neural decoders;
- acceleration before profiling.

### Architecture Approach

Major components are validated code artifacts, adversarial-pair construction, prepared Tanner graphs, separate binary BP/BP4 state machines, pure diagnostic projections, equivalence-aware outcomes, and immutable experiment artifacts. The decoder kernel emits native beliefs; analysis code owns averaging and interpretation. This keeps instrumentation from changing numerics and makes new diagnostics possible without rerunning when the authoritative raw trace is retained.

### Critical Pitfalls

1. **Unverified equal posterior** — calculate the channel log-prior ratio for every pair.
2. **Premature early stopping** — execute a fixed iteration cap for diagnostic runs.
3. **Wrong BP4 scalar reduction** — keep full `I/X/Z/Y` beliefs and name every derived contrast.
4. **Syndrome match counted as success** — classify residuals in the stabilizer/logical quotient.
5. **72-qubit code substitution** — resolve `[[72,6,12]]` versus standard `[[72,12,6]]` before implementation.

## Implications for Roadmap

### Phase 1: Code and Adversarial-Pair Foundation
**Rationale:** Every later trace is meaningless without correct matrices, conventions, and pair equivalence.
**Delivers:** Package skeleton, GF(2)/Pauli algebra, validated surface/color/BB artifacts, half generator, prior-equality checks, and provenance hashes.
**Avoids:** Mislabeled codes, invalid commutation, unequal-prior pairs, and complement double counting.

### Phase 2: Traced Binary BP and BP4
**Rationale:** Both decoders must share lifecycle semantics before their behavior is compared.
**Delivers:** Prepared graphs, immutable iteration states, product-sum parallel updates, fixed-cap decode, snapshots, trace budgets, numerical event reporting, and golden/differential tests.
**Avoids:** Instrumentation drift, early-stop truncation, hidden library defaults, and invalid scalar-only BP4 retention.

### Phase 3: Diagnostics and Cross-Code Experiments
**Rationale:** Derived measures should consume stable, verified trace contracts.
**Delivers:** Windowed averages/deviations, oscillation metrics, equivalence-aware outcomes, CLI runner, artifacts, plots, and the requested cross-code experiment matrix.
**Avoids:** Cherry-picked windows, syndrome-only success, incomplete provenance, and plot-only results.

### Phase Ordering Rationale

- Algebra and code identity are prerequisites for both decoder inputs and outcome classification.
- Decoder state machines must exist before averages and deviations can be defined against authoritative traces.
- Cross-code campaigns come last so identical decoder/diagnostic contracts are applied everywhere.

### Research Flags

- **Phase 1:** Resolve the exact 72-qubit target and authoritative matrix source before implementing that artifact.
- **Phase 2:** The architecture is well established locally; no broad research is needed, but equations and sign conventions require golden tests.
- **Phase 3:** Predeclare comparison grids and averaging windows before interpreting output.

## Confidence Assessment

| Area | Confidence | Notes |
|------|------------|-------|
| Stack | HIGH | Current official package metadata and validated local environment agree. |
| Features | HIGH | Directly derived from the stated experiment and decoder observability needs. |
| Architecture | HIGH | Grounded in the working local `affine_decoder` BP4 architecture. |
| Pitfalls | HIGH | Algebraic and instrumentation risks are testable and domain-specific. |
| 72-qubit code identity | LOW | No primary evidence found for `[[72,6,12]]`; strong evidence exists for `[[72,12,6]]`. |

**Overall confidence:** HIGH with one blocking code-identity clarification.

### Gaps to Address

- **72-qubit target:** obtain an authoritative `[[72,6,12]]` construction/matrix or confirm the intended IBM `[[72,12,6]]` code.
- **Color family breadth:** start with the Steane `[[7,1,3]]` color code and add a larger triangular color-code recipe if cross-size color scaling is required in v1.
- **BP4 projection naming:** lock exact formulas and sign conventions in requirements/tests before producing figures.

## Sources

### Primary (HIGH confidence)

- Local `../affine_decoder` source and tests — BP4 state/step/snapshot, diagnostic, replay, and artifact architecture.
- [Bravyi et al. bivariate-bicycle repository](https://github.com/sbravyi/BivariateBicycleCodes) — IBM BB code construction and gross-code materials.
- [qLDPC documentation](https://qldpc.readthedocs.io/library_map.html) — code construction and CSS matrix interfaces.
- [LDPC BP documentation](https://software.roffe.eu/ldpc/ldpc/bp_decoder.html) — binary BP schedules, methods, and final LLR API.
- [Exploiting degeneracy in BP decoding](https://www.nature.com/articles/s41534-022-00623-2) — quaternary BP/MBP motivation and degeneracy behavior.

### Secondary (MEDIUM confidence)

- [Independent BB construction audit](https://github.com/05oz/certify/blob/main/INDEPENDENT-VERIFICATION.md) — reconstructed IBM BB matrices, ranks, and code parameters.

---
*Research completed: 2026-10-11*
*Ready for roadmap: after resolving the 72-qubit code identity*
