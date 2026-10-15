---
phase: 01-binary-adversarial-trace-mvp
plan: 01
subsystem: cli-validation-and-code-import
tags: [python, uv, pytest, pydantic, quantum-css, gf2]
requires: []
provides:
  - Installed-console validation, execution, and summary coverage for the binary surface/color campaign
  - Strict CSS-compatible phase-free Pauli import through the authoritative CSSCode model
  - Name-, row-order-, and redundancy-independent canonical CSS row-space identity
affects: [phase-02-bp4-and-authenticated-code-suite, phase-03-campaigns-replay-and-reporting]
actuals:
  tokens: 3739
  tasks: 2
  commits: 5
tech-stack:
  added: []
  patterns:
    - Thin CLI validation delegates to the strict CampaignConfig service boundary
    - Additive canonical row-space identity preserves legacy artifact hashes
key-files:
  created:
    - examples/phase1_binary.toml
    - tests/test_phase1_acceptance.py
  modified:
    - pyproject.toml
    - src/adversarial_errors/cli.py
    - src/adversarial_errors/algebra.py
    - src/adversarial_errors/models.py
    - tests/test_algebra.py
key-decisions:
  - "Keep validate --suite intact while adding mutually exclusive validate --config through load_campaign_config."
  - "Preserve name-sensitive matrix_hash byte semantics and add css-code-row-spaces-v1 canonical_hash instead."
  - "Reject Y, mixed-sector, identity-only, non-integral, and out-of-range Pauli inputs before CSS construction or uint8 narrowing."
patterns-established:
  - "Installed-console acceptance: build the local package in an ephemeral uv environment with PYTHONPATH removed."
  - "Validated imports: convert pure Pauli rows, then delegate commutation, rank, dimension, and logical calculations to CSSCode."
requirements-completed: [CODE-01, EXPR-01]
coverage:
  - id: D1
    description: "A clean installed console validates, runs, and summarizes the deterministic binary surface/color campaign without repository import leakage."
    requirement: EXPR-01
    verification:
      - kind: e2e
        ref: "tests/test_phase1_acceptance.py#test_expr_01_installed_console_validate_run_summarize"
        status: pass
      - kind: other
        ref: "uv tool run --isolated --from . adversarial-errors validate --config examples/phase1_binary.toml"
        status: pass
    human_judgment: false
  - id: D2
    description: "CSS-compatible phase-free Pauli checks import with fail-closed validation and an additive canonical row-space identity."
    requirement: CODE-01
    verification:
      - kind: unit
        ref: "tests/test_algebra.py#test_css_code_imports_phase_free_pauli_checks_with_owned_invariants"
        status: pass
      - kind: unit
        ref: "tests/test_algebra.py#test_canonical_hash_tracks_css_row_spaces_without_changing_matrix_hash"
        status: pass
      - kind: other
        ref: "PYTHONPATH=.:src uv run pytest tests/test_algebra.py tests/test_codes.py -q"
        status: pass
    human_judgment: false
duration: 9 min
completed: 2026-10-15
status: complete
---

# Phase 1 Plan 01: Installed CLI Tracer and Validated Import Identity Summary

**An isolated installed console now proves the binary surface/color trace path, while strict phase-free Pauli imports share a canonical CSS row-space identity without changing legacy matrix hashes.**

## Performance

- **Duration:** 9 min
- **Started:** 2026-10-15T00:21:55Z
- **Completed:** 2026-10-15T00:31:07Z
- **Tasks:** 2
- **Files modified:** 7

## Accomplishments

- Added `validate --config PATH` as a no-artifact strict-config route and proved validate/run/summarize through a clean uv-installed console with no inherited `PYTHONPATH`.
- Added a short deterministic two-experiment binary fixture whose stored traces and manifests expose fixed iteration counts, pair proof data, syndrome-match metadata, and diagnostics for both representatives.
- Added strict pre-cast I/X/Z/Y validation, CSS-compatible Pauli conversion, and a versioned canonical hash over deterministic GF(2) row bases while retaining `matrix_hash` unchanged.

## Task Commits

Each TDD task was committed as a RED/GREEN pair:

1. **Task 1 RED: installed-console tracer tests** - `190b256` (test)
2. **Task 1 GREEN: config validation and pytest collection** - `9fe3192` (feat)
3. **Task 2 RED: Pauli import and identity tests** - `f647b03` (test)
4. **Task 2 GREEN: validated import and canonical identity** - `4f1483c` (feat)

## Files Created/Modified

- `examples/phase1_binary.toml` - Deterministic surface-d3/color-d3 binary-only campaign.
- `tests/test_phase1_acceptance.py` - Isolated installed-console validate/run/summarize tracer.
- `pyproject.toml` - Makes both repository root and `src` visible to normal pytest collection.
- `src/adversarial_errors/cli.py` - Adds mutually exclusive config-only validation.
- `src/adversarial_errors/algebra.py` - Adds pre-cast phase-free Pauli validation.
- `src/adversarial_errors/models.py` - Adds CSS Pauli import and canonical row-space identity.
- `tests/test_algebra.py` - Covers import equivalence, immutability, invalid inputs, and hash compatibility.

## Decisions Made

- The config validation command prints the resolved strict Pydantic model and never invokes campaign execution or creates an output directory.
- Canonical identity is additive and row-space based; the existing name-sensitive `matrix_hash` formula and all consumers remain unchanged.
- General stabilizer rows are outside this CSS import boundary: Y-containing and mixed-X/Z generators fail clearly rather than being projected.

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Verification

- `PYTHONPATH=.:src uv run pytest tests/test_phase1_acceptance.py tests/test_cli.py tests/test_algebra.py tests/test_codes.py -q` — passed.
- `uv run pytest --collect-only -q` — passed with all test modules collected, including `scripts` consumers.
- `uv run pytest -q` — full regression suite passed.
- `uv tool run --isolated --from . adversarial-errors validate --config examples/phase1_binary.toml` — passed with two resolved experiments.

## Known Stubs

None.

## Next Phase Readiness

- The installed binary walking skeleton and CODE-01 import boundary are ready for the remaining Phase 1 evidence-hardening plan.
- No blockers or unresolved verification items remain.

## Self-Check: PASSED

- All seven created/modified implementation and test files exist.
- All four RED/GREEN task commits are present in Git history.
- Focused, collection, isolated-console, and full-regression verification passed.

---
*Phase: 01-binary-adversarial-trace-mvp*
*Completed: 2026-10-15*
