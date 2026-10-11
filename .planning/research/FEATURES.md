# Feature Research

**Domain:** Instrumented quantum BP/BP4 decoder experiments
**Researched:** 2026-10-11
**Confidence:** HIGH

## Feature Landscape

### Table Stakes

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| Validated CSS/Pauli code representation | Every syndrome and equivalence claim depends on conventions and commutation. | HIGH | Preserve `H_X`, `H_Z`, phase-free Pauli checks, ranks, `k`, hashes, and source recipe. |
| Adversarial half/complement generator | This is the experiment's independent variable. | MEDIUM | Reject odd-weight checks; support deterministic/random/exhaustive halves with seed and combination rank. |
| Equal-posterior precondition check | Half/complement equality is not automatic for biased or nonuniform channels. | MEDIUM | Record syndrome equality, stabilizer difference, weights, and analytical prior log-ratio. |
| Iteration-steppable binary BP | Required to observe marginal dynamics in CSS sectors. | HIGH | Product-sum first; parallel schedule first; expose posterior LLR each iteration. |
| Iteration-steppable BP4 | Required to compare joint Pauli marginalization. | HIGH | Retain four Pauli log weights and derived contrasts each iteration. |
| Fixed-window diagnostics | The user explicitly wants averages over iterations and deviations. | MEDIUM | Tail mean, mean absolute LLR, RMS/max deviation, sign flips, period-two amplitude, entropy. |
| Reproducible run artifacts | Scientific results must be regenerable. | MEDIUM | Resolved config, hashes, seed, environment, trace arrays, summary JSON/CSV, plot metadata. |
| Equivalence-aware outcomes | A hard decision is not a scientific success criterion by itself. | HIGH | Distinguish syndrome match, exact representative, stabilizer-equivalent correction, logical failure, and iteration limit. |

### Differentiators

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| Paired trace overlays | Makes the posterior symmetry and decoder oscillation immediately visible. | LOW | Plot half and complement support aggregates together. |
| Multiple BP4 projections | Prevents conclusions from depending on one scalar reduction of a four-state belief. | MEDIUM | Record `log P(I)/P(P_j)`, any-error LLR, entropy, and full log weights. |
| Exhaustive half enumeration on small checks | Separates a single anecdotal split from a stabilizer-wide phenomenon. | MEDIUM | Canonicalize complement pairs to avoid double counting. |
| Cross-code normalized metrics | Enables fair comparison despite different check weights and iteration scales. | MEDIUM | Normalize support averages and deviations; retain raw values too. |
| Deterministic replay | Converts a suspicious trace into a compact regression case. | MEDIUM | Hash graph/config/error and replay a single iteration or full run. |

### Anti-Features

| Feature | Why Requested | Why Problematic | Alternative |
|---------|---------------|-----------------|-------------|
| OSD/LSD fallback in the primary experiment | Improves decoder success rates. | Masks the marginalization failure being studied. | Add only as a separately labeled control after pure BP/BP4 baselines. |
| Circuit-level noise in v1 | Feels more hardware realistic. | Confounds the clean equal-posterior construction with measurement history and detector modeling. | Begin with code-capacity BSC/depolarizing channels. |
| Automatic early stopping | Saves runtime. | Produces unequal trace lengths and can erase oscillatory behavior. | Fixed iteration runs; record first syndrome match without stopping. |
| Every possible plot | Convenient exploration. | Creates an unreviewable artifact surface. | Emit tidy data plus a small fixed diagnostic figure set. |

## Feature Dependencies

```text
Code recipe + validation
    -> stabilizer selection
        -> half/complement generation
            -> equal-posterior proof record
                -> traced BP / BP4 run
                    -> tail averages and deviations
                        -> cross-code comparison and plots

Prepared Tanner graph
    -> immutable decoder state
        -> one-step transition
            -> full trace
                -> deterministic replay
```

## MVP Definition

### Launch With (v1)

- [ ] Built-in surface, color, 72-qubit target, and `[[144,12,12]]` code artifacts with validation.
- [ ] Deterministic half/complement construction for every eligible even-weight generator.
- [ ] Pure product-sum binary BP and BP4 with full per-iteration posterior traces.
- [ ] BSC and depolarizing code-capacity experiments with fixed iteration counts.
- [ ] Tail-average, absolute-LLR, deviation, sign-flip, and two-cycle diagnostics.
- [ ] CLI batch runner, compact example configs, structured artifacts, and fixed plots.
- [ ] Tests proving syndrome/coset equivalence and hand-derived tiny-graph decoder updates.

### Add After Validation (v1.x)

- [ ] Min-sum, serial schedules, damping, and memory BP variants as controlled interventions.
- [ ] Exhaustive half enumeration and large parameter sweeps.
- [ ] Parquet/DuckDB campaign aggregation.
- [ ] Differential adapters for `ldpc` and additional BP4 implementations.

### Future Consideration (v2+)

- [ ] Odd-weight stabilizer adversarial constructions.
- [ ] Circuit-level/phenomenological noise and repeated-syndrome decoding.
- [ ] Post-processing decoders and degeneracy-aware alternatives.
- [ ] CPU JIT or GPU acceleration after profiling.

## Feature Prioritization Matrix

| Feature | User Value | Implementation Cost | Priority |
|---------|------------|---------------------|----------|
| Algebraically validated adversarial pairs | HIGH | MEDIUM | P1 |
| Full BP/BP4 iteration trace | HIGH | HIGH | P1 |
| Average/deviation diagnostics | HIGH | MEDIUM | P1 |
| All requested even-weight code targets | HIGH | HIGH | P1 |
| Replayable artifact model | HIGH | MEDIUM | P1 |
| Alternate schedules/damping | MEDIUM | MEDIUM | P2 |
| Large campaign storage | MEDIUM | MEDIUM | P2 |
| Odd-weight codes | HIGH later | HIGH | P3 |

## Sources

- User project specification and scope decisions from 2026-10-11.
- Local `affine_decoder` BP4 implementation and tests — iteration state, snapshot, trace, and diagnostic contracts.
- [Exploiting degeneracy in BP decoding](https://www.nature.com/articles/s41534-022-00623-2) — short-cycle/degeneracy failure context and quaternary BP variants.
- [LDPC BP decoder API](https://software.roffe.eu/ldpc/ldpc/bp_decoder.html) — baseline decoder features and final LLR access.

---
*Feature research for: adversarial quantum BP experiments*
*Researched: 2026-10-11*
