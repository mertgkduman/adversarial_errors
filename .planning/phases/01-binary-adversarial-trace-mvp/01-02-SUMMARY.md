---
phase: 01-binary-adversarial-trace-mvp
plan: 02
subsystem: scientific-evidence-and-acceptance
tags: [python, numpy, pydantic, quantum-css, belief-propagation, reproducibility]
requires:
  - phase: 01-binary-adversarial-trace-mvp
    plan: 01
    provides: Installed CLI tracer, strict phase-free CSS import, and dual hash identity
provides:
  - Immutable, independently recomputable half-stabilizer pair proof records
  - Strict configured tolerance and complete durable pair provenance
  - Executable and command-backed acceptance evidence for all twelve Phase 1 requirements
affects: [phase-02-bp4-and-authenticated-code-suite, phase-03-campaigns-replay-and-reporting]
actuals:
  tokens: 8856
  tasks: 2
  commits: 6
tech-stack:
  added: []
  patterns:
    - Freeze nested scientific proof mappings only after fail-closed validation
    - Convert immutable mappings to ordinary dictionaries at JSON boundaries
    - Tie requirement closure to named tests, durable observations, and exact command results
key-files:
  created:
    - .planning/phases/01-binary-adversarial-trace-mvp/01-REQUIREMENT-EVIDENCE.md
  modified:
    - src/adversarial_errors/pairs.py
    - src/adversarial_errors/experiments.py
    - tests/test_pairs.py
    - tests/test_experiments.py
    - tests/test_phase1_acceptance.py
    - README.md
key-decisions:
  - "Keep pair_hash structural and unchanged by additive channel/tolerance provenance."
  - "Freeze a copied proof mapping only after every scientific claim passes, then project it to a plain dictionary for JSON."
  - "Use later-phase BP4, BB/gross, affine, beam, and transfer tests only as repository regression guards, not Phase 1 acceptance evidence."
patterns-established:
  - "Self-auditing pair record: persist every input needed to recompute weights, BSC ratio, tolerance classification, syndrome equality, and stabilizer equivalence."
  - "Requirement matrix: one PASS row per requirement with production symbol, test node, durable observation, and observed verification result."
requirements-completed: [CODE-02, CODE-03, PAIR-01, PAIR-03, PAIR-04, BINA-01, BINA-02, BINA-03, DIAG-01, DIAG-02]
coverage:
  - id: D1
    description: Immutable pair records persist weights, channel parameters, tolerance, analytical ratio, and all seven proof claims.
    requirement: PAIR-03
    verification:
      - kind: unit
        ref: tests/test_pairs.py#test_adversarial_pair_proofs_across_suite
        status: pass
      - kind: integration
        ref: tests/test_experiments.py#test_experiment_writes_complete_replayable_artifacts
        status: pass
    human_judgment: false
  - id: D2
    description: Both CSS sectors run fixed-cap product-sum BP with complete traces and diagnostics for both pair representatives.
    requirement: BINA-03
    verification:
      - kind: integration
        ref: tests/test_phase1_acceptance.py#test_bina_01_02_03_fixed_trace_contract
        status: pass
      - kind: integration
        ref: tests/test_phase1_acceptance.py#test_diag_01_02_both_representatives
        status: pass
    human_judgment: false
  - id: D3
    description: All twelve Phase 1 requirements have named executable tests and command-backed PASS evidence.
    verification:
      - kind: e2e
        ref: PYTHONPATH=.:src uv run pytest tests/test_phase1_acceptance.py tests/test_bp.py tests/test_diagnostics.py -q
        status: pass
      - kind: other
        ref: PYTHONPATH=.:src uv run pytest
        status: pass
    human_judgment: false
duration: 11 min
completed: 2026-10-15
status: complete
---

# Phase 1 Plan 02: Immutable Pair Evidence and Requirement Closure Summary

**Half-stabilizer pairs now carry immutable, replay-auditable BSC provenance, and every Phase 1 requirement is closed by named tests, durable artifacts, and observed command results.**

## Performance

- **Duration:** 11 min
- **Started:** 2026-10-15T00:56:30Z
- **Completed:** 2026-10-15T01:08:24Z
- **Tasks:** 2
- **Files modified:** 7

## Accomplishments

- Completed the pair scientific record with exact member weights, channel model, error rate, finite nonnegative tolerance, analytical ratio, derived equality label, and an immutable seven-claim proof mapping.
- Proved surface/color construction, both CSS sectors, scalar and explicit priors, fixed iteration caps, complete traces, and both-representative diagnostics through requirement-named acceptance tests.
- Published a twelve-row PASS matrix linking every Phase 1 requirement to production symbols, focused test nodes, durable observations, and actual verification results.

## Task Commits

Each TDD task was committed as a RED/GREEN pair:

1. **Task 1 RED: pair provenance and immutability tests** - `6adfa17` (test)
2. **Task 1 GREEN: immutable complete pair evidence** - `fae99e7` (feat)
3. **Task 2 RED: twelve-requirement acceptance matrix** - `6d768a8` (test)
4. **Task 2 GREEN: public contract and requirement evidence** - `5e14f5f` (docs)

## Files Created/Modified

- `.planning/phases/01-binary-adversarial-trace-mvp/01-REQUIREMENT-EVIDENCE.md` - Exactly one command-backed PASS row for each Phase 1 requirement.
- `src/adversarial_errors/pairs.py` - Immutable proof mapping and complete pair provenance fields.
- `src/adversarial_errors/experiments.py` - Strict pair tolerance config, propagation, and JSON-safe manifest projection.
- `tests/test_pairs.py` - Independent recomputation of all proof claims, tolerance validation, and hash compatibility.
- `tests/test_experiments.py` - Durable manifest reconstruction and replay evidence.
- `tests/test_phase1_acceptance.py` - Requirement-named acceptance across code, pair, binary BP, diagnostics, and CLI boundaries.
- `README.md` - Config validation, import/hash identity, tolerance, and immutable evidence documentation.

## Decisions Made

- Pair identity remains tied to code, stabilizer, sector, selection, seed, and chosen half; additive rate/tolerance evidence does not silently change existing `pair_hash` semantics.
- The proof mapping is copied and frozen only after the existing fail-closed gate succeeds. Serialization explicitly converts it to a normal dictionary rather than weakening the in-memory record.
- Phase 1 acceptance stays limited to the surface/color binary vertical slice. The complete suite verifies later work did not regress but does not promote it into this phase.

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

- Context7 was unavailable for the Pydantic field lookup, so the installed Pydantic 2.14.0 signature and docstring were inspected directly before using `allow_inf_nan=False`.
- The system `python` command was unavailable for one auxiliary evidence-audit invocation; rerunning the same check through the project's `uv run python` interpreter passed. No repository change was needed.

## TDD Gate Compliance

- Task 1: RED `6adfa17` preceded GREEN `fae99e7`; focused tests failed for missing provenance/immutability and then passed 18/18.
- Task 2: RED `6d768a8` preceded GREEN `5e14f5f`; scientific assertions already passed while missing public/evidence artifacts failed, then the complete focused suite passed 28/28.

## Verification

- `PYTHONPATH=.:src uv run pytest tests/test_pairs.py tests/test_experiments.py -q` — 18 passed.
- `PYTHONPATH=.:src uv run pytest tests/test_phase1_acceptance.py tests/test_bp.py tests/test_diagnostics.py -q` — 28 passed.
- `PYTHONPATH=.:src uv run pytest` — 114 passed in 363.70 seconds.
- `uv run python -m compileall -q src tests` — passed.
- Requirement evidence audit — exactly twelve unique rows, all PASS, all six columns populated.

## Known Stubs

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- Phase 1's binary surface/color slice is fully evidenced and ready for formal phase verification.
- The immutable pair manifest contract is ready for Phase 2 BP4/code-suite acceptance and Phase 3 replay/reporting work.
- No blockers or unresolved verification items remain.

## Self-Check: PASSED

- All seven implementation, test, documentation, and evidence files exist.
- All four RED/GREEN task commits are present in Git history.
- Required frontmatter status and requirement IDs match the plan.

---
*Phase: 01-binary-adversarial-trace-mvp*
*Completed: 2026-10-15*
