# Roadmap: Adversarial Errors in Quantum BP Decoding

## Overview

The v1 roadmap delivers the experiment vertically: first a complete binary-BP path from validated surface/color codes through adversarial-pair construction to iteration-averaged diagnostics; then the same observable path for BP4 and the two bivariate-bicycle codes; finally reproducible batch comparison, equivalence-aware outcomes, durable artifacts, and comprehensive verification across the full code suite.

## Phases

**Phase Numbering:**

- Integer phases 1–3 cover the release. Phases 4–17 cover degeneracy research.
- Decimal phases: Urgent insertions, if required

- [ ] **Phase 1: Binary Adversarial Trace MVP** - Run a half-stabilizer experiment end to end on validated surface and color codes with binary BP and quantitative trace diagnostics.
- [ ] **Phase 2: BP4 and Bivariate-Bicycle Slice** - Add full four-state BP4 traces and the canonical `[[72,12,6]]` and `[[144,12,12]]` code artifacts.
- [ ] **Phase 3: Reproducible Cross-Code Campaigns** - Batch, classify, replay, export, and compare adversarial behavior across all target code families.
- [x] **Phase 4: Code-capacity degeneracy catalogue and BP overlap** - Generate syndrome and logical-class gap evidence and compare canonical BP variants.
- [x] **Phase 5: Conditioned posteriors along decoder paths** - Measure how beam, aSCED, and PriorTilt affect the leading posterior representatives.
- [x] **Phase 6: Degeneracy channel evaluation and research report** - Verify the cutoff sweeps, paired outcomes, and ranked catalogue.
- [x] **Phase 7: Exact degeneracy-breaking trajectory expansion** - Certify and trace several exact breaks per code and decoder. (completed 2026-11-24)
- [x] **Phase 8: High-resolution posterior-similarity rates** - Publish arbitrary interval queries for verified code-capacity populations. (completed 2026-11-24)

- [x] **Phase 9: Code-capacity size scaling of the degeneracy channel**

- [x] **Phase 10: Decoder intervention symmetry** — Score localization, actual intervention trajectories and finite-horizon response on stabilizer states and encoded codes.

- [x] **Phase 11: Degeneracy cutoff and decoding difficulty** — Validate monotonicity and homogeneity of a posterior-defined channel.

- [x] **Phase 12: Tune decoders and reassess failure criteria**

- [x] **Phase 13: Independent marginal consistency and native intervention difficulty**

- [x] **Phase 14: Replayable depolarizing stress channels**

- [x] **Phase 15: Short min-sum and baseline-first physical-error stress channels**

- [x] **Phase 16: Public research results and GitHub Pages**

- [x] **Phase 17: QLDPC trapping and absorbing sets** (completed 2026-12-03)

## Phase Details

### Phase 1: Binary Adversarial Trace MVP

**Goal:** A researcher can generate or import a validated surface/color code, construct a proven equal-posterior half-stabilizer pair, run fixed-iteration binary BP, and inspect averaged LLR/deviation diagnostics from the CLI.
**Mode:** mvp
**Depends on:** Nothing (first phase)
**Requirements:** CODE-01, CODE-02, CODE-03, PAIR-01, PAIR-03, PAIR-04, BINA-01, BINA-02, BINA-03, DIAG-01, DIAG-02, EXPR-01
**Success Criteria** (what must be TRUE):

  1. Researcher can validate imported matrices and generate supported surface and triangular color codes with recomputed commutation, ranks, encoded dimension, logical basis, and stable hashes.
  2. Researcher can select an even-weight stabilizer and obtain a half/complement pair whose syndrome, stabilizer equivalence, weight, and BSC prior equality are machine-verified.
  3. Researcher can run product-sum binary BP for an exact iteration count and inspect every posterior bit LLR even if a hard decision matched the syndrome earlier.
  4. Researcher can use the CLI to view a configured-window average, mean absolute averaged LLR, deviations, sign flips, and period-two amplitude for both pair members.

**Plans:** 2/2 plans executed

Plans:
**Wave 1**

- [x] 01-01-PLAN.md — Prove the installed binary CLI tracer and add strict phase-free import with additive canonical identity.

**Wave 2** *(blocked on Wave 1 completion)*

- [x] 01-02-PLAN.md — Complete immutable pair provenance and seal requirement-level acceptance evidence.

### Phase 2: BP4 and Bivariate-Bicycle Slice

**Goal:** A researcher can run the same fixed-iteration adversarial experiment with authoritative four-state BP4 beliefs on validated `[[72,12,6]]` and `[[144,12,12]]` codes.
**Mode:** mvp
**Depends on:** Phase 1
**Requirements:** CODE-04, BP4-01, BP4-02, BP4-03, DECO-01, DECO-02, DECO-03, DECO-04, DIAG-03
**Success Criteria** (what must be TRUE):

  1. Researcher can construct both BB codes from versioned recipes and verify canonical matrices, CSS commutation, ranks, encoded dimensions, even check weights, and source hashes.
  2. Researcher can execute BP4 one immutable transition at a time or as a fixed-cap run and retain complete `I/X/Z/Y` posterior log weights after every iteration.
  3. Binary BP and BP4 authenticate their graph/config identities, enforce trace budgets, and produce identical final states across off, aggregate, and full-trace diagnostic retention modes.
  4. Researcher can inspect named identity-versus-stabilizer-Pauli, any-error, and entropy projections without losing the underlying four-state beliefs.

**Plans:** 2 plans

Plans:

- [ ] 02-01: Add authenticated BB recipes and adapt the `affine_decoder` prepared-graph/state/step BP4 architecture.
- [ ] 02-02: Complete BP4 trace integrity, projections, memory budgets, and cross-mode golden tests.

### Phase 3: Reproducible Cross-Code Campaigns

**Goal:** A researcher can execute and replay comparable adversarial-pair batches across every v1 code family and obtain equivalence-aware, analysis-ready results and figures.
**Mode:** mvp
**Depends on:** Phase 2
**Requirements:** PAIR-02, PAIR-05, DIAG-04, DIAG-05, EXPR-02, EXPR-03, EXPR-04, EXPR-05
**Success Criteria** (what must be TRUE):

  1. Researcher can deterministically enumerate or sample canonical half/complement pairs without double counting and reproduce each selection from its manifest.
  2. Every run distinguishes exact representative match, stabilizer-equivalent success, logical failure, syndrome failure, and iteration-limit behavior.
  3. Researcher can run a common experiment matrix across surface, color, `[[72,12,6]]`, and `[[144,12,12]]` codes and compare raw plus support-normalized diagnostics.
  4. Each batch produces provenance-complete JSON manifests, compressed traces, tabular summaries, and fixed figures that can be regenerated from the locked environment.
  5. Algebraic, property, golden-update, differential, replay, and end-to-end tests pass for both decoders and all code families.

**Plans:** 2 plans

Plans:

- [ ] 03-01: Implement canonical pair sampling, equivalence-aware outcomes, manifests, trace/table storage, and deterministic replay.
- [ ] 03-02: Build cross-code batch orchestration, comparison figures, comprehensive tests, and the baseline experiment suite.

## Progress

**Execution Order:**
The release sequence is 1 → 2 → 3. Phases 4–17 are research phases.

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Binary Adversarial Trace MVP | 2/2 | In Progress|  |
| 2. BP4 and Bivariate-Bicycle Slice | 0/2 | Not started | - |
| 3. Reproducible Cross-Code Campaigns | 0/2 | Not started | - |
| 4. Code-capacity degeneracy catalogue and BP overlap | 1/1 | Complete | 2026-11-24 |
| 5. Conditioned posteriors along decoder paths | 1/1 | Complete | 2026-11-24 |
| 6. Degeneracy channel evaluation and research report | 1/1 | Complete | 2026-11-24 |
| 7. Exact degeneracy-breaking trajectory expansion | 1/1 | Complete    | 2026-11-24 |
| 8. High-resolution posterior-similarity rates | 1/1 | Complete    | 2026-11-24 |

### Phase 4: Code-capacity degeneracy catalogue and BP overlap

**Goal:** Build an auditable syndrome and logical-class catalogue with exact gaps where certified and explicit bounded evidence elsewhere. Compare canonical BP and Q-BP with disjoint tuning and confirmation streams.
**Depends on:** Existing code-capacity toolkit and canonical kernel
**Plans:** 1/1 plans complete

- [x] 04-01-PLAN.md — Establish the noise model and oracle identities, run common-error BP comparisons, and independently check the exact catalogue and stopping semantics.

### Phase 5: Conditioned posteriors along decoder paths

**Goal:** Measure physical posterior changes after beam pins and aSCED virtual parity assignments, and effective model changes under PriorTilt offsets.
**Depends on:** Phase 4
**Plans:** 1/1 plans complete

- [x] 05-01-PLAN.md — Record canonical controller events and original validity. Match branch, virtual parity and tilt state to explicit posterior events.

### Phase 6: Degeneracy channel evaluation and research report

**Goal:** Publish ranked syndrome records and threshold sweeps with held-out overlap and failure risk. Report what mechanisms do across cutoffs and quantify evidence limits.
**Depends on:** Phase 5
**Plans:** 1/1 plans complete

- [x] 06-01-PLAN.md — Run the code-capacity campaign, verify disjoint streams and denominators, and produce tables, figures and the study report.

### Phase 7: Exact degeneracy-breaking trajectory expansion

**Goal:** Generate distinct exact tied leaders on every prior code, then record plain and tuned BP/Q-BP trajectories and conditional Beam, aSCED, and PriorTilt path probabilities.
**Depends on:** Phase 6
**Plans:** 1/1 plans complete

- [x] 07-01-PLAN.md — Collect, verify and publish the requested extension.

### Phase 8: High-resolution posterior-similarity rates

**Goal:** Measure dense IID rate-mixture evidence plus a continuously graded exact near-tie challenge, and build an arbitrary interval query with sample counts, separate failure classes and identification bounds.
**Depends on:** Phases 6 and 7
**Plans:** 1/1 plans complete

- [x] 08-01-PLAN.md — Collect, verify and publish the requested extension.

### Phase 9: Code-capacity size scaling of the degeneracy channel

**Goal:** Measure and invert the true-class similarity distribution across increasing code sizes under IID X noise.

**Plans:** 1/1 complete. [Analysis plan](phases/09-code-capacity-size-scaling/09-PLAN.md) · [Verified results](../results/degeneracy-size/REPORT.md)

### Phase 10: Decoder intervention symmetry

**Goal:** Localize ambiguous qubits, isolate separating score directions, and measure finite-horizon response in five canonical controllers.

**Plans:** 1/1 complete. [Plan](phases/10-decoder-intervention-symmetry/10-PLAN.md) · [Study](../results/intervention-symmetry/REPORT.md) · [Verification](phases/10-decoder-intervention-symmetry/10-VERIFICATION.md)

### Phase 11: Degeneracy cutoff and decoding difficulty

**Goal:** Define a normalized channel with a measurable marginal-consistency cutoff. Evaluate ordering, within-cutoff heterogeneity and serial intervention depth across stabilizer states and encoded codes.

**Plans:** 1/1 complete. [Plan](phases/11-degeneracy-cutoff/11-PLAN.md) · [Study](../results/degeneracy-cutoff/REPORT.md) · [Verification](phases/11-degeneracy-cutoff/11-VERIFICATION.md)

### Phase 12: Tune decoders and reassess failure criteria

1/1 plan complete. [Plan](phases/12-tuned-cutoff/12-PLAN.md) · [Results](../results/tuned-cutoff/REPORT.md) · [Verification](phases/12-tuned-cutoff/12-VERIFICATION.md)

### Phase 13. Independent marginal consistency and native intervention difficulty

1/1 plan complete. [Phase plan](phases/13-phase-consistency/13-PLAN.md) · [Research report](../results/phase-consistency/REPORT.md) · [Verification](phases/13-phase-consistency/13-VERIFICATION.md)

### Phase 14. Replayable depolarizing stress channels

1/1 plan complete. [Plan](phases/14-depolarizing-stress/14-PLAN.md) · [Results](../results/depol-stress/REPORT.md) · [Verification](phases/14-depolarizing-stress/14-VERIFICATION.md)

### Phase 15. Short min-sum and baseline-first physical-error stress channels

1/1 plan complete. [Plan](phases/15-short-minsum-cascade/15-PLAN.md) · [Report](../results/short-ms/REPORT.md) · [Verification](phases/15-short-minsum-cascade/15-VERIFICATION.md)

### Phase 16. Public research results and GitHub Pages

1/1 plan complete. [Plan](phases/16-public-research-report/16-PLAN.md) · [Verification](phases/16-public-research-report/16-VERIFICATION.md) · [Published report](https://mertgkduman.github.io/adversarial_errors/)

### Phase 17: QLDPC trapping and absorbing sets

**Goal:** Catalogue bounded CSS Tanner absorbing sets and generator splits, measure full-graph binary BP and BP4 trajectories, and quantify their overlap with operational stress draws.

**Requirements:** TAN-01, TAN-02, TAN-03
**Depends on:** Phase 14
**Plans:** 3/3 plans complete

- [x] 17-01-PLAN.md — Exact structural enumeration and independent graph fixtures.
- [x] 17-02-PLAN.md — Inducing subsets, matched controls, and full decoder traces.
- [x] 17-03-PLAN.md — Verified archive overlap and research findings.

[Spike](spikes/005-qldpc-tanner-sets/README.md) · [Report](../results/tanner-sets/REPORT.md) · [Verification](phases/17-qldpc-trapping-and-absorbing-sets/17-VERIFICATION.md)
