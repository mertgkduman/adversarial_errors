# Pitfalls Research

**Domain:** Adversarial quantum BP/BP4 experiments
**Researched:** 2026-10-11
**Confidence:** HIGH, except the 72-qubit target identity is unresolved

## Critical Pitfalls

### 1. Assuming equal weight always means equal posterior

**What goes wrong:** A half and complement are called adversarial under a biased, nonuniform, or Pauli-asymmetric channel even though their priors differ.

**How to avoid:** Calculate both representative log priors from the resolved channel. Require syndrome equality, stabilizer equivalence, equal support size, and near-zero prior log-ratio before assigning the `equal_posterior_pair` label.

**Warning signs:** Results change when halves are swapped; per-qubit channel probabilities differ on the stabilizer support.

**Phase to address:** Code/adversarial foundation.

### 2. Stopping before the diagnostic window exists

**What goes wrong:** Early BP syndrome convergence produces one or two snapshots, making iteration averaging meaningless and biasing comparisons by trace length.

**How to avoid:** Disable early stopping for diagnostic runs. Record first syndrome match as an event while executing the fixed cap.

**Warning signs:** Tail windows are truncated or different across pair members/codes.

**Phase to address:** Decoder tracing.

### 3. Collapsing BP4 beliefs to the wrong scalar

**What goes wrong:** A scalar LLR hides redistribution among X, Y, and Z or uses a contrast unrelated to the selected stabilizer's local Pauli.

**How to avoid:** Retain full four-log-weight posteriors. Name every projection and report at least local identity-vs-stabilizer-Pauli contrast, any-error LLR, and entropy.

**Warning signs:** A “near-zero LLR” coexists with a highly concentrated but different Pauli posterior.

**Phase to address:** Decoder tracing and diagnostics.

### 4. Mistaking syndrome success for logical success

**What goes wrong:** Any syndrome-consistent correction is counted as success, including corrections differing from the true error by a logical operator.

**How to avoid:** Compute residual `error * correction`, verify stabilizer-row-space membership, and classify logical failures separately.

**Warning signs:** Reported success is 100% whenever BP matches the syndrome.

**Phase to address:** Algebra foundation and experiment runner.

### 5. Mislabeled target code

**What goes wrong:** Experiments intended for `[[72,6,12]]` silently use the well-known IBM BB `[[72,12,6]]` code.

**Why it happens:** The standard BB family pairs `[[72,12,6]]` with the gross `[[144,12,12]]`; searches and primary constructions consistently identify that code, not `[[72,6,12]]`.

**How to avoid:** Require a primary recipe/matrix for `[[72,6,12]]` or explicit user confirmation that `[[72,12,6]]` was intended. Recompute `n`, `k`, ranks, and distance-evidence status from the actual matrix.

**Warning signs:** Rank calculation gives `k=12`; recipe uses `(l,m)=(6,6)` and the Bravyi polynomials.

**Phase to address:** Before finalizing requirements or implementing the code suite.

### 6. Double-counting complementary halves

**What goes wrong:** A half and its complement are sampled as two independent cases, biasing aggregate statistics.

**How to avoid:** Canonicalize each unordered pair by lexicographic support or combination rank; record which representative was injected.

**Warning signs:** Counts equal twice `binomial(w,w/2)/2` for one stabilizer.

**Phase to address:** Adversarial generator.

### 7. Letting instrumentation alter numerics

**What goes wrong:** Trace mode uses different update order, clipping, copies, or precision from aggregate/off modes.

**How to avoid:** Produce one normalized internal event/state stream and project diagnostics afterward. Differentially test all modes for identical final operational results.

**Warning signs:** Decoder outcome changes when `full_trace` is enabled.

**Phase to address:** Decoder tracing.

## Technical Debt Patterns

| Shortcut | Immediate Benefit | Long-term Cost | When Acceptable |
|----------|-------------------|----------------|-----------------|
| Dense matrices everywhere | Easy prototype | Wasteful repeated message updates and awkward scaling | Tiny algebra tests only. |
| Mutable decoder object | Less model code | Hidden state leaks between paired runs | Never at public experiment boundary. |
| Store only plots | Fast visual feedback | No recomputation or audit | Never for a scientific result. |
| Trust library defaults | Short config | Irreproducible schedule/method changes | Never. |
| Claim exact distance from a label | Simple metadata | Scientifically unsupported code identity | Never; retain evidence status. |

## Integration Gotchas

| Integration | Common Mistake | Correct Approach |
|-------------|----------------|------------------|
| `ldpc.BpDecoder` | Compare its final LLR to a different schedule or min-sum implementation. | Use product-sum, parallel schedule, same priors, same cap, and explicit sign convention. |
| qldpc | Treat generated code name as source authentication. | Canonicalize matrices and validate/hash independently. |
| `affine_decoder` | Add a runtime path import to sibling source. | Adapt stable architecture into this package and retain independent tests/contracts. |
| NPZ/JSON artifacts | Write directly to final path. | Write temporary file, fsync where appropriate, then atomically replace. |

## Performance Traps

| Trap | Symptoms | Prevention | When It Breaks |
|------|----------|------------|----------------|
| Complete edge-message trace for every campaign run | Memory spikes and slow serialization | Default to posterior-only scientific traces; enable message-complete replay traces selectively. | Hundreds of iterations/runs. |
| Rebuilding Tanner graph per half | Construction dominates runtime | Cache immutable prepared graph by matrix hash. | Large half enumeration. |
| Nested process and OpenMP parallelism | Oversubscription | One parallel layer; record thread variables. | Multi-core campaigns. |
| Full half enumeration for high-weight checks | Combinatorial explosion | Sample canonical pairs with recorded seeds and report sampling fraction. | Moderate/high check weight. |

## Scientific Integrity Mistakes

| Mistake | Risk | Prevention |
|---------|------|------------|
| Tune averaging window after viewing outcomes | Cherry-picked evidence | Predeclare window policy in resolved config and run manifest. |
| Aggregate only successful decodes | Survivorship bias | Retain all valid runs and classify outcomes explicitly. |
| Compare code families at different hidden settings | Invalid conclusions | Emit resolved configs and normalized metrics alongside raw values. |
| Call a sourced distance “verified” | Overstated evidence | Distinguish reported, witnessed upper bound, bounded lower bound, and exact proof. |

## "Looks Done But Isn't" Checklist

- [ ] **Adversarial pair:** verify both errors have the same syndrome and differ by the recorded stabilizer.
- [ ] **Equal posterior:** verify analytical channel prior equality rather than assuming it.
- [ ] **BP/BP4 trace:** verify one authoritative posterior snapshot per requested iteration.
- [ ] **Average diagnostic:** record window start/end and retain raw values used to compute it.
- [ ] **Decoder success:** test stabilizer equivalence and logical residual, not syndrome alone.
- [ ] **Code identity:** recompute ranks/`k`, validate commutation, and hash canonical matrices.
- [ ] **Reproducibility:** rerun the same manifest and obtain byte-stable summaries within specified float encoding.

## Recovery Strategies

| Pitfall | Recovery Cost | Recovery Steps |
|---------|---------------|----------------|
| Wrong 72-qubit code | MEDIUM | Quarantine results, replace recipe/matrix, regenerate hashes, rerun all affected experiments. |
| Wrong BP4 projection | LOW | Recompute diagnostics from retained four-state traces. |
| Early-stopped traces | MEDIUM | Rerun with fixed cap; the missing iterations cannot be reconstructed. |
| Unauthenticated matrix | MEDIUM | Locate primary source, bind raw/canonical hashes, validate conventions and ranks. |
| Instrumentation changed numerics | HIGH | Unify kernel path and repeat all traced campaigns. |

## Pitfall-to-Phase Mapping

| Pitfall | Prevention Phase | Verification |
|---------|------------------|--------------|
| Equal-posterior assumption | Foundation | Property tests over channels and complementary pairs. |
| Mislabeled code | Foundation | Recipe/matrix provenance and exact rank assertions. |
| Early stopping | Decoder tracing | Trace length always equals configured cap. |
| Wrong BP4 scalar | Diagnostics | Golden four-probability projection tests. |
| Logical misclassification | Experiment pipeline | Exhaustive small-code quotient tests. |
| Instrumentation drift | Decoder tracing | Off/aggregate/full-trace final-state equivalence tests. |

## Sources

- Local `affine_decoder` contracts and trace tests — instrumentation identity, budgets, graph/config authentication, replay.
- [Bravyi et al. bivariate-bicycle code repository](https://github.com/sbravyi/BivariateBicycleCodes) — standard `[[72,12,6]]` and `[[144,12,12]]` construction evidence.
- [Independent BB construction audit](https://github.com/05oz/certify/blob/main/INDEPENDENT-VERIFICATION.md) — reconstructed ranks and explicit warning that the 72-qubit IBM code is `[[72,12,6]]`.
- [Exploiting degeneracy in BP decoding](https://www.nature.com/articles/s41534-022-00623-2) — short cycles, degeneracy, and quaternary BP behavior.

---
*Pitfalls research for: adversarial quantum BP experiments*
*Researched: 2026-10-11*
