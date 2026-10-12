---
quick_id: 261012-ikv
title: Validate binary RMS as a degeneracy-support diagnostic
status: complete
created: 2026-10-12
---

# Goal

Determine whether tail-window binary-LLR RMS deviation recovers the full stabilizer support consistently, rather than relying on the single Gross-code example.

# Diagnostic contract

- Population: all 72 X stabilizer generators of the canonical `[[144,12,12]]` Gross code and all 10 non-complementary half-splits of each weight-6 generator (720 instances).
- Decoder configuration: binary BP, p=0.05, 20 fixed iterations, no damping, clip 50, matching the existing baseline.
- Primary metric: per-qubit RMS deviation over iterations 15–20.
- Primary success criterion: every selected-support RMS strictly exceeds every outside-support RMS by more than `1e-12`.
- Supporting measures: precision@6, AUROC, support/outside RMS separation, tie/margin diagnostics, and window-length sensitivity.
- Cross-code comparison: apply the same support-ranking definitions to the seven existing primary-code traces.

# Tasks

- [x] Add a deterministic, compact Gross RMS sweep runner with retained traces and provenance.
- [x] Run the exhaustive 720-instance X-sector campaign and validate its artifacts.
- [x] Create and execute a reproducible notebook comparing existing codes and the Gross distribution.
- [x] State what is verified, whether RMS is code-invariant, and what remains too early to claim.

# Verification

- Every generated pair passes the existing equal-posterior and stabilizer-equivalence proofs.
- Instance count reconciles to `72 × 10 = 720` with no duplicate pair hashes.
- Cached runs reproduce direct BP traces for sampled instances.
- Notebook executes top-to-bottom and rendered figures/tables are inspected.
