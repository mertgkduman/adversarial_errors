# Requirements: Adversarial Errors in Quantum BP Decoding

**Defined:** 2026-10-11
**Core Value:** Make the half-stabilizer ambiguity directly observable through reproducible per-iteration marginal traces and quantitative diagnostics.

## v1 Requirements

### Code Artifacts

- [x] **CODE-01**: Researcher can import CSS or phase-free Pauli check matrices and receive validation of their alphabet, dimensions, commutation, ranks, encoded dimension, logical basis, and canonical hashes.
- [x] **CODE-02**: Researcher can generate validated surface-code instances at configurable supported sizes.
- [x] **CODE-03**: Researcher can generate validated triangular color-code instances including the Steane code and at least one larger instance.
- [ ] **CODE-04**: Researcher can generate the canonical bivariate-bicycle `[[72,12,6]]` and gross `[[144,12,12]]` codes from versioned, authenticated recipes.

### Adversarial Pairs

- [x] **PAIR-01**: Researcher can list eligible nonzero even-weight stabilizer generators and construct an error on exactly half of a selected support together with its complementary half.
- [ ] **PAIR-02**: Researcher can enumerate or sample half-stabilizer pairs without double-counting a half and its complement as independent pairs.
- [x] **PAIR-03**: Every generated pair records machine-checked evidence that its members have equal syndrome, differ by the selected stabilizer, have the declared weights, and are stabilizer-equivalent.
- [x] **PAIR-04**: Every generated pair records the analytical channel log-prior ratio and is labeled equal-posterior only when that ratio meets the configured tolerance.
- [ ] **PAIR-05**: Researcher can choose deterministic, seeded-random, or exhaustive-small-check pair selection and reproduce the selected pair from recorded parameters.

### Binary BP

- [x] **BINA-01**: Researcher can run pure product-sum binary BP independently on the relevant CSS X and Z sectors under configurable binary-symmetric or explicit per-bit priors.
- [x] **BINA-02**: A binary BP run executes a configured fixed number of parallel-schedule iterations while recording the first syndrome-match iteration without stopping early.
- [x] **BINA-03**: A binary BP run retains the posterior LLR for every bit after every completed iteration using a documented sign convention.

### BP4

- [ ] **BP4-01**: Researcher can run pure quaternary BP under configurable depolarizing or explicit per-qubit `I/X/Z/Y` priors.
- [ ] **BP4-02**: A BP4 run executes a configured fixed number of parallel-schedule iterations while recording the first syndrome-match iteration without stopping early.
- [ ] **BP4-03**: A BP4 run retains complete `I/X/Z/Y` posterior log weights for every qubit after every completed iteration.

### Decoder Integrity

- [ ] **DECO-01**: Binary BP and BP4 expose deterministic prepared-graph, immutable iteration-state, single-step, snapshot, and full-run interfaces.
- [ ] **DECO-02**: Decoder results distinguish operational facts from scientific outcome classification and authenticate the graph and resolved configuration used.
- [ ] **DECO-03**: Full-trace runs enforce a deterministic preflight memory budget and record numerical clipping or nonfinite events without changing decoder updates.
- [ ] **DECO-04**: Enabling or disabling retained diagnostics does not change the decoder's final state or hard decision for the same inputs.

### Diagnostics

- [x] **DIAG-01**: Researcher can configure an iteration window and compute per-bit/qubit time averages, mean absolute averaged LLR or contrast, and support-level aggregates for both members of an adversarial pair.
- [x] **DIAG-02**: Researcher can inspect per-iteration deviations from the selected average, including RMS deviation, maximum deviation, sign-flip count, and period-two amplitude.
- [ ] **DIAG-03**: BP4 diagnostics provide explicitly named local identity-versus-stabilizer-Pauli contrast, any-error LLR, and Pauli entropy while preserving the full four-state beliefs as authoritative.
- [ ] **DIAG-04**: Each run classifies the residual as exact representative match, stabilizer-equivalent success, logical failure, syndrome failure, or iteration-limit outcome.
- [ ] **DIAG-05**: Researcher can compare raw and support-normalized diagnostic metrics across surface, color, `[[72,12,6]]`, and `[[144,12,12]]` experiments.

### Experiment Interface and Reproducibility

- [x] **EXPR-01**: Researcher can validate, execute, and summarize single or batch experiments from a command-line interface and resolved TOML configuration.
- [ ] **EXPR-02**: Every run records code and matrix identities, stabilizer identity, half/complement supports, channel parameters, decoder settings, iteration window, seed, software versions, Git state, and artifact hashes.
- [ ] **EXPR-03**: Every run can export a strict JSON manifest, compressed NPZ trace arrays, tabular summaries, and a fixed set of provenance-linked diagnostic figures.
- [ ] **EXPR-04**: Researcher can reproduce a run from its resolved manifest and obtain identical discrete results and numerically equivalent trace/summary values under the locked environment.
- [ ] **EXPR-05**: The package includes algebraic, property, hand-derived golden-update, third-party differential, deterministic replay, and end-to-end tests covering both decoders and all code families.

## v2 Requirements

### Decoder Interventions

- **DECV2-01**: Researcher can compare product-sum with min-sum, damping, serial schedules, and memory BP under otherwise identical runs.
- **DECV2-02**: Researcher can add OSD/LSD or degeneracy-aware post-processing as separately labeled controls.

### Campaign Scale

- **CAMP-01**: Researcher can distribute immutable run shards across processes or scheduler jobs and aggregate them with Parquet/DuckDB.
- **CAMP-02**: Researcher can profile and select validated accelerated CPU/GPU decoder backends.

### Extended Noise and Codes

- **EXTD-01**: Researcher can construct and study adversarial errors for odd-weight stabilizer codes.
- **EXTD-02**: Researcher can run phenomenological and circuit-level repeated-syndrome experiments.

## Phase 17 research requirements

- **TAN-01**: Enumerate and verify bounded CSS sector structures and balanced generator splits.
- **TAN-02**: Compare finite-horizon binary SPA and BP4 dynamics on selected structures, inducing subsets, and matched controls.
- **TAN-03**: Replay archived depolarizing cohorts and report structural coverage with operational hard-event denominators.

## Out of Scope

| Feature | Reason |
|---------|--------|
| Odd-weight stabilizer experiments in v1 | Even-weight half/complement symmetry must establish the baseline first. |
| Circuit-level hardware noise in v1 | It confounds the clean posterior-symmetry experiment with measurement and scheduling effects. |
| OSD/LSD fallback in primary results | Post-processing masks the bit-wise marginalization behavior under study. |
| Neural or learned decoders | The project focuses on BP and BP4 failure behavior. |
| Production GUI | Python API, CLI, structured artifacts, and static figures are sufficient for the research workflow. |
| Performance optimization before profiling | Correctness and trace semantics must be stable before acceleration. |

## Traceability

Which phases cover which requirements. Updated during roadmap creation.

| Requirement | Phase | Status |
|-------------|-------|--------|
| CODE-01 | Phase 1 | Complete |
| CODE-02 | Phase 1 | Complete |
| CODE-03 | Phase 1 | Complete |
| CODE-04 | Phase 2 | Pending |
| PAIR-01 | Phase 1 | Complete |
| PAIR-02 | Phase 3 | Pending |
| PAIR-03 | Phase 1 | Complete |
| PAIR-04 | Phase 1 | Complete |
| PAIR-05 | Phase 3 | Pending |
| BINA-01 | Phase 1 | Complete |
| BINA-02 | Phase 1 | Complete |
| BINA-03 | Phase 1 | Complete |
| BP4-01 | Phase 2 | Pending |
| BP4-02 | Phase 2 | Pending |
| BP4-03 | Phase 2 | Pending |
| DECO-01 | Phase 2 | Pending |
| DECO-02 | Phase 2 | Pending |
| DECO-03 | Phase 2 | Pending |
| DECO-04 | Phase 2 | Pending |
| DIAG-01 | Phase 1 | Complete |
| DIAG-02 | Phase 1 | Complete |
| DIAG-03 | Phase 2 | Pending |
| DIAG-04 | Phase 3 | Pending |
| DIAG-05 | Phase 3 | Pending |
| EXPR-01 | Phase 1 | Complete |
| EXPR-02 | Phase 3 | Pending |
| EXPR-03 | Phase 3 | Pending |
| EXPR-04 | Phase 3 | Pending |
| EXPR-05 | Phase 3 | Pending |
| TAN-01 | Phase 17 | Complete |
| TAN-02 | Phase 17 | Complete |
| TAN-03 | Phase 17 | Complete |

**Coverage:**

- v1 requirements: 29 total
- Mapped to phases: 29
- Unmapped: 0 ✓

---
*Requirements defined: 2026-10-11*
*Last updated: 2026-10-11 after roadmap traceability mapping*
