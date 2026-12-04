---
gsd_state_version: "1.0"
current_phase: 01
current_phase_name: Binary Adversarial Trace MVP
status: verifying
stopped_at: Degeneracy research phases 04–17 complete. Release Phase 01 awaits verification.
last_updated: "2026-12-03T20:27:07.113Z"
last_activity: 2026-12-03
last_activity_desc: Completed the QLDPC trapping and absorbing sets study
state_head: 43a7f201859588d9d2bd8a3f8386421f63c069c7
progress:
  total_phases: 17
  completed_phases: 14
  total_plans: 18
  completed_plans: 18
  percent: 82
---

# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-10-11)

**Core value:** Make the half-stabilizer ambiguity directly observable through reproducible per-iteration marginal traces and quantitative diagnostics.
**Current focus:** Phase 01 — Binary Adversarial Trace MVP

## Current Position

Phase: 01 — Binary Adversarial Trace MVP
Plan: 2 of 2 executed
Status: Ready for release verification
Last activity: 2026-12-03 — Completed the QLDPC trapping and absorbing sets study

Progress: [████████░░] 82%

## Completed Degeneracy Research

Phase 17 catalogued CSS Tanner absorbing sets, tested their inducing subsets and generator halves under binary SPA and BP4, and replayed 44,416 archived stress draws. [Report](../results/tanner-sets/REPORT.md) · [Verification](phases/17-qldpc-trapping-and-absorbing-sets/17-VERIFICATION.md)

Phase 16 published the theory, experiments and interactive code-rate results on [GitHub Pages](https://mertgkduman.github.io/adversarial_errors/). [Verification](phases/16-public-research-report/16-VERIFICATION.md)

Phase 15 trained short min-sum policies on twelve non-surface codes and tested baseline-first cascades on 54,272 independent primary and confirmation draws. [Report](../results/short-ms/REPORT.md) · [Verification](phases/15-short-minsum-cascade/15-VERIFICATION.md)

Phase 14 screened 53,632 replayable depolarizing or planted draws, tested five interventions and verified ideal-symmetry witnesses. [Report](../results/depol-stress/REPORT.md) · [Verification](phases/14-depolarizing-stress/14-VERIFICATION.md)

Phase 13 validated three product-belief consistency scores, calibrated erasure and balanced-module costs, and tested their relationship to native interventions. [Study](../results/phase-consistency/REPORT.md) · [Verification](phases/13-phase-consistency/13-VERIFICATION.md)

Phase 12 optimized decoder parameters separately for syndrome validity and logical success across nine families. [Report](../results/tuned-cutoff/REPORT.md) · [Tuned settings](../results/tuned-cutoff/refit.csv.gz)

Phase 11 tested posterior-defined difficulty, graph certificates and intervention depth in 14,264 observations. [Report](../results/degeneracy-cutoff/REPORT.md) · [Range queries](../results/degeneracy-cutoff/README.md)

Phase 09 measured 16 code sizes and proved the toric fixed-noise tie limit. [Results and plots](../results/degeneracy-size/REPORT.md) · [Proof](../results/degeneracy-size/THEORY.md)

The study covers ten codes, 159,744 IID shots, and 9,669 controller path events. [Findings](../results/degeneracy-channel/FINDINGS.md) · [Full report](../results/degeneracy-channel/report/REPORT.md)

The extension adds 580,608 homogeneous IID shots, 18,432 certified near-tie trials, and multiple exact physical tie separations for every code and decoder. [Extension findings](../results/degeneracy-resolution/FINDINGS.md) · [Trajectory report](../results/degeneracy-resolution/REPORT.md) · [Range query](../results/degeneracy-resolution/README.md)

## Performance Metrics

**Velocity:**

- Total plans completed: 8
- Average duration: —
- Total execution time: 0.0 hours

**By Phase:**

| Phase | Plans | Total | Avg/Plan |
|-------|-------|-------|----------|
| 4 | 1 | - | - |
| 5 | 1 | - | - |
| 6 | 1 | - | - |
| 7 | 1 | - | - |
| 8 | 1 | - | - |
| 17 | 3 | - | - |

**Recent Trend:** No execution data yet.
**Per-Plan Metrics:**

| Plan | Duration | Tasks | Files |
|------|----------|-------|-------|
| Phase 01 P01 | 9 min | 2 tasks | 7 files |
| Phase 01 P02 | 11 min | 2 tasks | 7 files |

## Accumulated Context

### Roadmap Evolution

- Phase 17 added and completed the QLDPC trapping and absorbing sets study.

### Decisions

Decisions are logged in PROJECT.md Key Decisions table.

- Use the canonical IBM BB `[[72,12,6]]` code; the originally supplied `[[72,6,12]]` parameters were transposed.
- Preserve full per-iteration beliefs for both binary BP and BP4.
- Diagnostic runs use fixed iteration counts rather than early stopping.
- Adapt the local `affine_decoder` BP4 architecture without a runtime sibling dependency.
- Average affine ensemble bit marginals in probability space, not by averaging LLRs.
- Treat planted-error virtual syndromes as an explicitly oracle-conditioned diagnostic until an operational path-selection rule is implemented.
- Treat scalar marginal diagnostics as code-, split-, and window-dependent; evaluate a diagnostic vector rather than assuming RMS is universal.
- Use fixed-direction within-trace percentile ranks and equal semantic-group fusion for the first marginal-dynamics vector; do not fit weights on the evaluated adversarial examples.
- Treat diagnostic direction and fusion as code-dependent: B1's full-window low absolute time-mean is perfect, while the fixed composite dilutes it because mean-absolute carries a reversed signal.
- Treat literature diagnostics as code- and factorization-dependent: hard-decision flips win most often, but signed accumulation and message-sign dynamics lead other families.
- Color d=3 reverses several literature-motivated directions; retain direction-free AUROC beside prescribed-direction AUROC rather than silently flipping the metric.
- Label BP4 message-level diagnostics as CSS-sector adaptations, and label the MS-PI per-qubit sign-change aggregate as an adaptation of its published update trigger.
- Keep literature-paper decoder tuning separate from this campaign's fixed experiment parameters; present it as source context rather than implying it was fitted here.
- Preserve every tied maximum in cross-code winner maps and keep relative winner status separate from absolute AUROC strength.
- Use rank-derived `[[1054,140,20]]` for the explicit symmetric LP Tanner matrix; its sector ranks do not support the earlier `[[1054,124,20]]` label.
- Retain complete iteration traces for a deterministic representative pair and aggregate diagnostics for every pair when exhaustive campaign scale makes full trace retention impractical.
- Use a disjoint pair-hash split when transferring support diagnostics into beam branching; support AUROC is a useful success signal but is not a search-efficiency objective.
- Keep the Beam Search Decoder signed-LLR path-pruning score fixed when comparing branch selectors so branch choice is the controlled variable.
- Treat the half-stabilizer-trained and paper signed-LLR branch policies as effectively tied on general random X errors: 33 paired rescues versus 30 regressions (p=0.801).
- Flag code-rate points with at least 98% best-decoder logical error as saturated; retain them for stopping-rule transparency but not as strong selector-discrimination evidence.
- Use the paper's exact min-sum `beam8_230iters` mechanics while labeling code-capacity X-noise results separately from circuit-level paper reproductions.
- Normalize uniform min-sum prior magnitude: below p=0.5 the common positive scale is mathematically decision-invariant, and normalization prevents floating-point cancellation from creating spurious rate dependence.
- Select suppression-regime rates on excluded paired errors using a 95% Wilson upper bound below 0.8 times physical error, then evaluate fresh errors at 0.8, 0.9, and 1.0 times the qualified maximum.
- Retire the saturated general-decoding campaign. In the 1,173,445-error suppression campaign, the paper signed-LLR selector beats the half-stabilizer-trained policy (35 rescues versus 73 regressions, p=0.00032584).
- Preserve color d=3 as a labeled structural exception: its lowest point does not suppress because every operational policy has one exhaustive single-error failure, while its largest requested point does suppress.
- Keep operational, label-free diagnostics separate from retrospective support-recovery evaluation metrics; explicitly distinguish RMS and mean-absolute lag-two residuals.
- Evaluate one-variable branch diagnostics with deterministic and fractional-tie top-1 support recovery, and report equal-case macro rates beside pair-weighted micro rates.
- For top-1 half-stabilizer support recovery, prefer full-window sign-flip rate for binary BP and message-sign changes for BP4 on a cross-code macro basis; hard-decision flips lead the pair-weighted micro comparison.
- Compare full-support and leading-qubit recovery on the common 19-code X-sector literature-diagnostic population; keep binary BP and BP4 in separate grids and use deterministic smallest-index tie-breaking for the leading qubit.
- Use exact event-driven IID sampling for extremely low-rate beam campaigns only after exhaustively proving that every skipped low-weight error succeeds under every compared policy.
- Do not infer beam-search gains from superior half-stabilizer support recovery alone: at the requested low rates X-cube exits with wrong-logical root corrections before branching, while GB-254 activates search but both signed LLR and message-sign selectors exhaust the beam budget identically.
- For GB-254, a two-iteration root exposes branch-policy differences that 30-, 8-, and 4-iteration roots hide; under a width-32 beam, signed LLR accumulation beats message-sign changes at all three requested low rates despite message-sign changes leading half-stabilizer support diagnosis.
- For 4D toric L=2 under paper beam8, message-sign branching beats signed LLR at all nine tested rates from 0.50% to 0.10% (475 rescues versus 211 regressions); diagnostic-to-decoder transfer remains code- and architecture-specific.
- [Phase 01]: Keep validate --suite intact while adding mutually exclusive validate --config through load_campaign_config. — Preserves the published CLI while making resolved TOML validation independently observable.
- [Phase 01]: Preserve name-sensitive matrix_hash and add a versioned canonical row-space hash. — Maintains manifest and replay compatibility while giving aliases and redundant generator presentations one content identity.
- [Phase 01]: Reject non-CSS Pauli rows before narrowing or CSS construction. — Fail-closed validation prevents Y, mixed-sector, identity-only, and invalid numeric inputs from being misrepresented as validated CSS codes.
- [Phase 01]: Keep pair_hash structural and unchanged by additive channel/tolerance provenance.
- [Phase 01]: Freeze pair proof metadata only after fail-closed validation and convert it to a plain dictionary only at JSON serialization boundaries.
- [Phase 01]: Treat later-phase BP4, BB/gross, affine, beam, and transfer suites as regression guards rather than Phase 1 acceptance evidence.

### Pending Todos

None yet.

### Blockers/Concerns

None.

### Quick Tasks Completed

| # | Description | Date | Commit | Directory |
|---|-------------|------|--------|-----------|
| 261011-h9q | Build the v1 adversarial quantum-error toolkit | 2026-10-11 | 0513387 | [261011-h9q](./quick/261011-h9q-build-the-v1-adversarial-quantum-error-t/) |
| 261011-jw4 | Run distance-7 surface and color half-stabilizer BP/BP4 experiments and add d3-vs-d7 results to the HTML report | 2026-10-11 | 9abcefd | [261011-jw4](./quick/261011-jw4-run-distance-7-surface-and-color-half-st/) |
| 261011-kjt | Run color-code distance-11 half-stabilizer BP/BP4 experiment and add d3-d7-d11 progression to the HTML report | 2026-10-11 | 53c5705 | [261011-kjt](./quick/261011-kjt-run-color-code-distance-11-half-stabiliz/) |
| 261011-vvb | Compare color d=11 boundary/interior stabilizers, half-splits, clipping, and damping across 60-iteration BP/BP4 runs | 2026-10-11 | cb2fb85 | [261011-vvb](./quick/261011-vvb-compare-boundary-and-interior-color-code/) |
| 261011-whb | Add mean absolute over time diagnostics as report columns for binary BP and BP4 | 2026-10-11 | 6b053d6 | [261011-whb](./quick/261011-whb-add-mean-absolute-over-time-diagnostics-/) |
| 261011-x1l | Implement a two-member affine binary BP ensemble and add its experiment results to the HTML report | 2026-10-11 | 56a2ded | [261011-x1l](./quick/261011-x1l-implement-a-two-member-affine-binary-bp-/) |
| 261012-0c7 | Move affine results into a dedicated report tab with nested code tabs | 2026-10-12 | 58665cd | [261012-0c7](./quick/261012-0c7-move-affine-results-into-a-dedicated-rep/) |
| 261012-ikv | Validate binary RMS as a support diagnostic across existing codes and all 720 Gross half-split configurations | 2026-10-12 | 23a9403 | [261012-ikv](./quick/261012-ikv-validate-binary-rms-as-a-degeneracy-supp/) |
| 261012-jxo | Build and validate a six-component marginal-dynamics support vector | 2026-10-12 | fd81894 | [261012-jxo](./quick/261012-jxo-build-and-validate-a-multi-metric-margin/) |
| 261012-qlc | Add B1 lifted-product code and run exhaustive half-stabilizer BP/BP4 experiment | 2026-10-12 | b8c5ab3 | [261012-qlc](./quick/261012-qlc-add-b1-lifted-product-code-and-run-exhau/) |
| 261012-uih | Evaluate six literature BP-dynamics diagnostics across every tested code | 2026-10-12 | ae5c1fb | [261012-uih](./quick/261012-uih-add-a-literature-diagnostics-chapter-and/) |
| 261012-v3d | Add per-metric literature diagnostic tabs with source settings and code context | 2026-10-12 | 5e425e3 | [261012-v3d](./quick/261012-v3d-add-one-literature-diagnostic-subtab-per/) |
| 261012-wcu | Add a tie-aware best-diagnostic-by-code map under Literature diagnostics | 2026-10-12 | 9bfcf77 | [261012-wcu](./quick/261012-wcu-add-a-best-diagnostic-by-code-map-subtab/) |
| 261013-090 | Add all verified even-weight literature codes except SHYPS | 2026-10-13 | 2965f6a | [261013-090](./quick/261013-090-add-all-verified-even-weight-literature-/) |
| 261013-1mh | Compare diagnostic leaders as beam branch selectors and build a separate report | 2026-10-13 | 4a6fdb6 | [261013-1mh](./quick/261013-1mh-compare-beam-search-performance-when-bra/) |
| 261013-2xf | Compare paper-faithful beam policies on general random errors and extend the report | 2026-10-13 | d24a088 | [261013-2xf](./quick/261013-2xf-general-beam-decoding-performance/) |
| 261013-ldp | Rerun general beam decoding in the error-suppression regime and retire the saturated report | 2026-10-13 | 0f65085 | [261013-ldp](./quick/261013-ldp-rerun-beam-policy-campaign-in-error-supp/) |
| 261013-ox3 | Create a Markdown reference summarizing every diagnostic metric implemented and used in the project | 2026-10-13 | fedcc3c | [261013-ox3](./quick/261013-ox3-create-a-markdown-reference-summarizing-/) |
| 261013-tbl | Measure top-1 degeneracy-support recovery for every diagnostic across exhaustive half-stabilizer experiments | 2026-10-13 | 6230bfb | [261013-tbl](./quick/261013-tbl-measure-top-1-degeneracy-support-recover/) |
| 261013-upf | Add code-by-metric full-support and leading-qubit recovery grids to the HTML report | 2026-10-13 | 87f63bc | [261013-upf](./quick/261013-upf-add-code-by-metric-full-support-and-top-/) |
| 261013-v78 | Compare low-rate X-cube and GB-254 beam selectors with 50 failures per policy and rate | 2026-10-13 | fe04906 | [261013-v78](./quick/261013-v78-compare-x-cube-hard-flip-and-gb-254-mess/) |
| 261013-war | Stress GB-254 branching with an earlier root and wider beam | 2026-10-13 | e7e4a74 | [261013-war](./quick/261013-war-sweep-gb-254-beam-configurations-with-fe/) |
| 261014-0pn | Validate 4D-toric message-sign beam advantage across nine decreasing error rates | 2026-10-14 | 80ccb1b | [261014-0pn](./quick/261014-0pn-run-a-high-statistics-4d-toric-l-2-messa/) |
| 261122-q0z | Push the repository to mertgkduman/adversarial_errors on GitHub with Git LFS reports | 2026-11-22 | 9c91329 | [261122-q0z](./quick/261122-q0z-push-repository-to-mertgkduman-adversari/) |
| 261125-j5y | Exhaustive controller mechanism pilot | 2026-11-25 | d2d9786 | [261125-j5y-exhaustive-controller-mechanism-pilot](./quick/261125-j5y-exhaustive-controller-mechanism-pilot/) |
| 261125-now | Scale physical and logical posterior comparisons | 2026-11-25 | dc4ab87 | [261125-now-scale-physical-and-logical-posterior-com](./quick/261125-now-scale-physical-and-logical-posterior-com/) |
| 261125-tbu | Replay BB72 Beam sibling branches | 2026-11-25 | fff21de | [261125-tbu-replay-bb72-beam-sibling-branches](./quick/261125-tbu-replay-bb72-beam-sibling-branches/) |
| 261126-g06 | Measure bounded Beam continuation and posterior changes | 2026-11-26 | 072431b | [261126-g06](./quick/261126-g06-measure-beam-convergence-and-sibling-sea/) |
| 261126-hwn | Compare native Beam solution quotas with branch-gated search | 2026-11-26 | ebad80c | [261126-hwn](./quick/261126-hwn-compare-native-beam-solution-quota-with-/) |
| 261127-m8j | Organize Beam evidence and measure degeneracy-conditioned continuation gains | 2026-11-27 | 66d00f6 | [261127-m8j](./quick/261127-m8j-organize-beam-evidence-and-measure-degen/) |
| 261127-ooo | Prove joint logical-risk and degeneracy scaling | 2026-11-27 | [Results](../results/degeneracy-size/JOINT-SCALING.md) | [261127-ooo](./quick/261127-ooo-prove-joint-physical-degeneracy-and-idea/) |
| 261127-ppi | Prove infinite HGP and non-CSS Pauli scaling | 2026-11-27 | [Results](../results/degeneracy-size/INFINITE-PAULI-FAMILY.md) | [261127-ppi](./quick/261127-ppi-prove-an-infinite-hypergraph-product-coe/) |
| 261127-q1i | Typeset the degeneracy-channel theory manuscript | 2026-11-27 | [PDF](../results/degeneracy-size/degeneracy-channel.pdf) | [261127-q1i](./quick/261127-q1i-write-and-typeset-a-coherent-manuscript-/) |
| 261203-sxt | Add Tanner-set visualizations to the HTML research report | 2026-12-03 | e52b20d | [261203-sxt](./quick/261203-sxt-visualize-the-tanner-set-study-in-the-re/) |

## Deferred Items

| Category | Item | Status | Deferred At | Milestone |
|----------|------|--------|-------------|-----------|
| Codes | Odd-weight stabilizer experiments | Deferred | Initialization | v2+ |
| Noise | Phenomenological and circuit-level noise | Deferred | Initialization | v2+ |

## Session Continuity

Last session: 2026-10-15T01:09:36.776Z
Stopped at: Phase 17 complete, ready to plan Phase 1
Resume file: None
