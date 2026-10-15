# Phase 1 Requirement Evidence

This matrix closes the Binary Adversarial Trace MVP requirement boundary. Each
row names the production surface, the focused executable assertion, the durable
observation available to a researcher, and the command that verified it. BP4,
BB/gross, affine, beam, and transfer tests are regression-only for this phase.

| Requirement | Status | Production symbol | Focused test | Durable artifact or CLI observation | Verification command and observed result |
| --- | --- | --- | --- | --- | --- |
| CODE-01 | PASS | `CSSCode.from_pauli_checks`; `CSSCode.matrix_hash`; `CSSCode.canonical_hash` | `tests/test_phase1_acceptance.py::test_code_01_phase_free_import_and_dual_hash_identity` | `validate --config` resolves imported-compatible code settings; manifests expose both code hashes | `PYTHONPATH=.:src uv run pytest tests/test_phase1_acceptance.py tests/test_bp.py tests/test_diagnostics.py -q` — PASS, 28 passed |
| CODE-02 | PASS | `surface_code` | `tests/test_phase1_acceptance.py::test_code_02_03_generated_code_invariants` | Surface manifests expose recomputed `n`, `k`, ranks, logical-pair count, weights, and hashes | `PYTHONPATH=.:src uv run pytest tests/test_phase1_acceptance.py tests/test_bp.py tests/test_diagnostics.py -q` — PASS, 28 passed |
| CODE-03 | PASS | `color_code` | `tests/test_phase1_acceptance.py::test_code_02_03_generated_code_invariants` | Color d=3/d=5 validation records prove Steane and larger triangular instances | `PYTHONPATH=.:src uv run pytest tests/test_phase1_acceptance.py tests/test_bp.py tests/test_diagnostics.py -q` — PASS, 28 passed |
| PAIR-01 | PASS | `eligible_stabilizers`; `make_adversarial_pair` | `tests/test_phase1_acceptance.py::test_pair_01_03_04_provenance` | `manifest.json` stores stabilizer, first-half, and complement supports for X and Z sectors | `PYTHONPATH=.:src uv run pytest tests/test_phase1_acceptance.py tests/test_bp.py tests/test_diagnostics.py -q` — PASS, 28 passed |
| PAIR-03 | PASS | `AdversarialPair.proof`; `_pair_manifest` | `tests/test_phase1_acceptance.py::test_pair_01_03_04_provenance` | Pair manifest stores both weights and all seven independently recomputed proof claims | `PYTHONPATH=.:src uv run pytest tests/test_pairs.py tests/test_experiments.py -q` — PASS, 18 passed |
| PAIR-04 | PASS | `AdversarialPair.prior_log_ratio`; `AdversarialPair.pair_tolerance` | `tests/test_phase1_acceptance.py::test_pair_01_03_04_provenance` | Pair manifest stores channel, rate, tolerance, analytical ratio, and derived equality label | `PYTHONPATH=.:src uv run pytest tests/test_pairs.py tests/test_experiments.py -q` — PASS, 18 passed |
| BINA-01 | PASS | `run_binary_bp`; `binary_channel_llr` | `tests/test_phase1_acceptance.py::test_bina_01_02_03_fixed_trace_contract` | X/Z experiment manifests authenticate the opposing-sector graph; explicit nonuniform priors are accepted | `PYTHONPATH=.:src uv run pytest tests/test_phase1_acceptance.py tests/test_bp.py tests/test_diagnostics.py -q` — PASS, 28 passed |
| BINA-02 | PASS | `BinaryBPConfig`; `run_binary_bp` | `tests/test_phase1_acceptance.py::test_bina_01_02_03_fixed_trace_contract` | Manifest records first syndrome match separately from `iteration_limit` and the configured completed count | `PYTHONPATH=.:src uv run pytest tests/test_phase1_acceptance.py tests/test_bp.py tests/test_diagnostics.py -q` — PASS, 28 passed |
| BINA-03 | PASS | `BinaryBPResult.trace`; `BinaryBPSnapshot.posterior_llr` | `tests/test_phase1_acceptance.py::test_bina_01_02_03_fixed_trace_contract` | `traces.npz` contains every bit after every completed iteration; manifest fixes the LLR sign string | `PYTHONPATH=.:src uv run pytest tests/test_phase1_acceptance.py tests/test_bp.py tests/test_diagnostics.py -q` — PASS, 28 passed |
| DIAG-01 | PASS | `diagnose_scalar_trace`; `ScalarTraceDiagnostics.summary` | `tests/test_phase1_acceptance.py::test_diag_01_02_both_representatives` | Both representative summaries contain configured-window first/complement/union aggregates | `PYTHONPATH=.:src uv run pytest tests/test_phase1_acceptance.py tests/test_bp.py tests/test_diagnostics.py -q` — PASS, 28 passed |
| DIAG-02 | PASS | `ScalarTraceDiagnostics.rms_deviation`; `max_deviation`; `sign_flips`; `period_two_amplitude` | `tests/test_phase1_acceptance.py::test_diag_01_02_both_representatives` | Required deviation vectors are recomputed from authoritative NPZ traces and checked against stored summaries | `PYTHONPATH=.:src uv run pytest tests/test_phase1_acceptance.py tests/test_bp.py tests/test_diagnostics.py -q` — PASS, 28 passed |
| EXPR-01 | PASS | `load_campaign_config`; `run_campaign`; `summarize_manifest`; CLI `validate`, `run`, `summarize` | `tests/test_phase1_acceptance.py::test_expr_01_installed_console_validate_run_summarize` | A clean installed console validates without artifacts, runs the two-experiment TOML, and summarizes both manifests | `PYTHONPATH=.:src uv run pytest tests/test_phase1_acceptance.py tests/test_bp.py tests/test_diagnostics.py -q` — PASS, 28 passed |

## Verification boundary

- Pair evidence: `PYTHONPATH=.:src uv run pytest tests/test_pairs.py tests/test_experiments.py -q` — PASS, 18 passed.
- Phase 1 acceptance: `PYTHONPATH=.:src uv run pytest tests/test_phase1_acceptance.py tests/test_bp.py tests/test_diagnostics.py -q` — PASS, 28 passed.
- Complete repository regression: `PYTHONPATH=.:src uv run pytest` — PASS, 114 passed; later-phase tests are regression guards only.
- Build gate: `uv run python -m compileall -q src tests` — PASS.

No prior experiment campaign or diagnostic-to-beam spike was rerun for this
closure. Deterministic unit, artifact, installed-console, and repository-wide
tests provide the Phase 1 evidence under decisions D-04 through D-06.
