# Architecture Research

**Domain:** Auditable, iteration-instrumented quantum decoding experiments
**Researched:** 2026-10-11
**Confidence:** HIGH

## Standard Architecture

### System Overview

```text
Code sources/recipes -> canonical code artifact -> adversarial pair
                                                     |
Channel config --------------------------------------+
                                                     v
                                      prepared Tanner graph
                                         /          \
                              binary BP runner     BP4 runner
                                         \          /
                                          trace snapshots
                                                |
                                    diagnostic projections
                                                |
                              run manifest + arrays + figures
```

### Component Responsibilities

| Component | Responsibility | Typical Implementation |
|-----------|----------------|------------------------|
| `codes` | Build/import matrices; validate commutation, ranks, parameters, even weights, hashes. | Immutable `CodeArtifact` with sparse CSS and phase-free Pauli views. |
| `adversarial` | Select a stabilizer and construct canonical half/complement pairs. | `AdversarialPair` plus equality/precondition proof record. |
| `graphs` | Normalize sparse matrices into deterministic edge layouts. | CSR boundary, then contiguous pointer/index arrays. |
| `decoders.binary` | Product-sum binary BP state, step, and fixed-iteration decode. | Immutable LLR state and `BinaryIterationSnapshot`. |
| `decoders.bp4` | Four-Pauli BP state, step, and fixed-iteration decode. | Architecture adapted from `affine_decoder`. |
| `diagnostics` | Project raw beliefs and compute average/deviation/oscillation metrics. | Pure functions over trace arrays and pair metadata. |
| `experiments` | Resolve configs, execute deterministic runs, classify outcomes. | Strict Pydantic models and a single-run service. |
| `artifacts` | Persist manifest, trace, summary, and provenance atomically. | JSON + compressed NPZ initially; CSV/Parquet aggregate. |
| `cli` | Validate/list/run/summarize/plot. | Thin argparse or Typer-free stdlib CLI over service APIs. |

## Recommended Project Structure

```text
src/adversarial_errors/
├── algebra.py
├── codes/
│   ├── models.py
│   ├── surface.py
│   ├── color.py
│   ├── bivariate_bicycle.py
│   └── artifacts.py
├── adversarial/
│   ├── models.py
│   └── halves.py
├── decoders/
│   ├── common.py
│   ├── binary.py
│   ├── bp4.py
│   └── models.py
├── diagnostics/
│   ├── projections.py
│   ├── windows.py
│   └── models.py
├── experiments/
│   ├── config.py
│   ├── runner.py
│   └── outcomes.py
├── artifacts.py
└── cli.py
tests/
├── algebra/
├── codes/
├── adversarial/
├── decoders/
├── diagnostics/
└── integration/
codes/recipes/
experiments/
```

### Structure Rationale

- Decoder kernels do not know about plots or experiment storage.
- Diagnostics consume public snapshots, so mathematical claims can be tested independently of message updates.
- Code recipes and canonical artifacts are separate: a recipe is provenance; the artifact is validated content.
- Binary BP and BP4 share lifecycle contracts but keep different message mathematics explicit.

## Architectural Patterns

### Prepared Graph + Immutable Iteration State

Normalize once, then update flat message arrays. Each step validates graph identity and requires iteration `t+1` from state `t`. This is the key `affine_decoder` pattern to preserve.

### Operational Result vs Scientific Outcome

A decoder result reports iterations, stop reason, posterior beliefs, hard decision, and syndrome facts. A separate outcome classifier uses the original error, correction, stabilizer row space, and logical operators to decide representative match, stabilizer equivalence, or logical failure.

### Raw Trace First, Derived Diagnostics Second

Snapshots retain native beliefs:

- binary: posterior LLR per bit;
- BP4: normalized or shift-invariant `I/X/Z/Y` log weights per qubit;
- both: correction, computed syndrome, syndrome-match flag, and numerical events.

Diagnostics derive support-specific time series without mutating the trace. For a stabilizer row `s` and pair `(e, e+s)`:

- binary directional LLR: `log P(E_j=0) - log P(E_j=1)`;
- BP4 local contrast: `log P(I_j) - log P((s_j)_j)` on stabilizer support;
- BP4 any-error LLR and Pauli entropy as secondary projections;
- tail mean, mean absolute tail mean, RMS/max deviation, sign-flip count, and lag-2 residual.

The full four-state BP4 beliefs remain authoritative; scalar projections are named derived views.

### Content-Addressed Scientific Inputs

Every code artifact and resolved experiment config receives a canonical hash. Runs record the code hash, stabilizer index and row hash, half support, complement support, channel, decoder config, seed, software lock hash, and Git state.

## Data Flow

1. Resolve a code recipe or imported matrix into canonical `H_X`, `H_Z`, Pauli checks, logical basis, validation ledger, and hash.
2. Filter stabilizer generators by nonzero even weight; choose a row and half support using a recorded policy/seed.
3. Construct the complement by multiplying/XORing with the selected stabilizer and prove equal syndrome and stabilizer equivalence.
4. Compute analytical channel prior log-probabilities for both representatives. Mark the run adversarial only when the equality tolerance is met.
5. Prepare the decoder graph and initialize priors.
6. Execute exactly `T` transitions even if a hard decision matches the syndrome; retain first-match iteration separately.
7. Persist raw snapshots, then calculate windowed diagnostics and outcome classification.
8. Aggregate across halves, stabilizers, seeds, channels, decoders, and code families.

## Scaling Considerations

| Scale | Architecture Adjustments |
|-------|--------------------------|
| One pair, <=144 qubits | Full in-memory trace and JSON/NPZ output. |
| Hundreds of pair runs | Reuse prepared graphs, stream one run at a time, write immutable shards. |
| Large sweeps | Add process-level parallelism and Parquet aggregation; avoid nested decoder threads. |
| Very long traces | Use selected posterior projections or chunked arrays after validating they preserve required diagnostics. |

The first bottleneck is trace retention (`O(T(E+n))` for message-complete BP4 snapshots), not matrix construction. Enforce an explicit trace budget before the run, as `affine_decoder` does.

## Anti-Patterns

### Embedding Diagnostics in Message Updates

This makes observability change decoder semantics and prevents independent testing. Emit a complete immutable snapshot; compute diagnostics afterward.

### Treating Syndrome Match as Decoder Success

Many corrections share a syndrome. Classify success in the stabilizer/logical quotient, not by syndrome alone.

### Comparing Unauthenticated Code Labels

`[[n,k,d]]` text is not a matrix identity. Persist recipes, construction conventions, canonical matrix hashes, recomputed ranks, and distance evidence status.

## Integration Points

| Boundary | Communication | Notes |
|----------|---------------|-------|
| `qldpc` -> `codes` | Oracle-only conversion to NumPy/SciPy matrices | Cross-check owned constructors; pin pre-1.0 API. |
| `ldpc` -> decoder tests | Differential final-output cases | Match product-sum, parallel schedule, priors, and caps exactly. |
| `affine_decoder` -> BP4 design | Architectural and algorithm reference | No runtime sibling-path dependency. |
| CLI -> experiment runner | Validated resolved config | CLI must not contain scientific logic. |

## Sources

- Local `affine_decoder` decoder contracts and tests — authoritative workspace reference for BP4 structure.
- [qLDPC common workflows](https://qldpc.readthedocs.io/library_map.html) — CSS matrix and surface-code interfaces.
- [Bravyi et al. BB-code repository](https://github.com/sbravyi/BivariateBicycleCodes) — canonical bivariate-bicycle construction materials.
- [LDPC BP API](https://software.roffe.eu/ldpc/ldpc/bp_decoder.html) — baseline binary BP interface and schedules.

---
*Architecture research for: adversarial quantum BP experiments*
*Researched: 2026-10-11*
