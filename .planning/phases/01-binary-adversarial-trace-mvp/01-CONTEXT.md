# Phase 1: Binary Adversarial Trace MVP - Context

**Gathered:** 2026-10-14
**Status:** Ready for planning

<domain>
## Phase Boundary

Formally validate the already-implemented surface/color-code to half-stabilizer-pair to fixed-iteration binary-BP to CLI-diagnostics path. Phase 1 is an evidence-backed audit and hardening pass, not a greenfield rewrite. It covers CODE-01 through CODE-03, PAIR-01, PAIR-03, PAIR-04, BINA-01 through BINA-03, DIAG-01, DIAG-02, and EXPR-01 exactly as mapped in the roadmap.

BP4, bivariate-bicycle code acceptance, campaign-scale replay/export guarantees, beam decoding, and diagnostic-to-beam transfer remain outside the formal Phase 1 boundary even though implementations and experiments already exist.

</domain>

<decisions>
## Implementation Decisions

### Existing implementation contract
- **D-01:** Treat the current implementation as presumptively valid. Planning begins by mapping each Phase 1 requirement to existing code, tests, and artifacts; it does not begin by recreating the original implementation slices.
- **D-02:** Preserve the documented contracts in `README.md`, CLI help, checked-in examples, and public package imports. Internal implementation may change only as needed to correct an error or close missing evidence. — **Reversibility:** costly — changing these contracts later requires coordinated updates to user commands, examples, scripts, tests, and stored artifact consumers.
- **D-03:** Do not perform opportunistic refactoring. Code changes require evidence of a correctness, scientific-validity, reproducibility, or unmet-requirement problem.
- **D-04:** Use a requirement-by-requirement audit plus targeted checks. Accept existing passing evidence; add or rerun focused tests only where evidence is missing, stale, contradictory, or exposes an error.
- **D-05:** Do not require a fresh rerun of every Phase 1 experiment or the broader spike campaigns when existing deterministic evidence is sufficient.
- **D-06:** Keep already-implemented later-phase capabilities outside Phase 1 acceptance. Run their existing tests as regression guards so Phase 1 fixes do not break them.
- **D-07:** If every Phase 1 requirement is already satisfied and supported by adequate evidence, accept the implementation and create only the minimal verification or gap-closure plan needed. Do not manufacture work to match the roadmap's original three-plan estimate.

### The agent's Discretion
- The planner may choose the audit order, evidence-matrix format, and exact targeted test commands.
- The planner may consolidate or supersede the roadmap's provisional three-plan breakdown when the live audit shows less work is needed, while preserving requirement coverage and verification traceability.
- Internal cleanup is allowed only when inseparable from an evidenced fix and must preserve the documented contract.

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Scope and acceptance
- `.planning/PROJECT.md` — Core value, v1 constraints, scientific-validity rules, and explicit exclusions.
- `.planning/REQUIREMENTS.md` — Authoritative Phase 1 requirement identifiers and traceability.
- `.planning/ROADMAP.md` — Phase 1 boundary, goal, success criteria, and provisional plan structure.
- `.planning/STATE.md` — Accumulated scientific decisions and the record of completed quick-task implementation work.

### Existing documented contract
- `README.md` — User-facing code suite, decoder conventions, CLI workflow, configuration, artifacts, and public API examples that Phase 1 must preserve.
- `pyproject.toml` — Supported Python range, package entry point, and declared runtime/development dependencies.
- `src/adversarial_errors/__init__.py` — Existing public package exports.
- `src/adversarial_errors/cli.py` — Existing CLI command and argument contract.
- `examples/baseline.toml` — Checked-in baseline configuration contract for the end-to-end workflow.
- `DIAGNOSTIC_METRICS.md` — Definitions and interpretation of implemented diagnostic metrics.

### Prior spike evidence
- `.planning/spikes/MANIFEST.md` — Catalog of completed diagnostic-to-beam spikes; useful as evidence history but not an expansion of Phase 1 scope.
- `.codex/skills/spike-findings-adversarial_errors/SKILL.md` — Packaged methodological findings from the beam-transfer spikes. Its paired-comparison and evidence-discipline lessons may inform verification, while its beam requirements remain out of scope.

No external specifications or ADRs were identified for Phase 1; the authoritative requirements and contracts are the internal files above.

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `src/adversarial_errors/algebra.py` and `src/adversarial_errors/models.py`: GF(2), symplectic validation, ranks/logicals, stable hashes, and immutable CSS code records.
- `src/adversarial_errors/codes.py`: deterministic periodic surface and triangular 6.6.6 color-code constructors with stable recipe metadata.
- `src/adversarial_errors/pairs.py`: eligible-stabilizer discovery, canonical half/complement construction, prior equality, and machine-checkable proof records.
- `src/adversarial_errors/graph.py` and `src/adversarial_errors/bp.py`: prepared Tanner graphs, immutable BP state, single-step transition, fixed-cap execution, and trace retention.
- `src/adversarial_errors/diagnostics.py`: configurable-window temporal means, deviations, sign flips, period-two amplitude, lag-two residuals, and support aggregates.
- `src/adversarial_errors/experiments.py`, `src/adversarial_errors/cli.py`, and `src/adversarial_errors/batch.py`: resolved experiment execution, CLI routing, and artifact generation.
- `tests/test_algebra.py`, `tests/test_codes.py`, `tests/test_pairs.py`, `tests/test_bp.py`, `tests/test_diagnostics.py`, `tests/test_experiments.py`, and `tests/test_cli.py`: primary Phase 1 evidence candidates.

### Established Patterns
- Frozen dataclasses and read-only NumPy arrays make code, pair, decoder-state, and result records immutable after construction.
- Decoding runs an exact parallel-schedule iteration count, records the first syndrome match, and does not stop early.
- Stable hashes authenticate matrices, prepared graphs, configurations, pairs, and artifacts.
- Scientific proof checks fail closed before traces are interpreted.
- TOML inputs resolve into deterministic runs whose JSON/NPZ/CSV/figure artifacts carry provenance.

### Integration Points
- `adversarial-errors validate --suite` exercises built-in code validation.
- `adversarial-errors run --config ... --output ...` connects TOML configuration to pair construction, binary decoding, diagnostics, and artifacts.
- `adversarial-errors summarize ...` exposes the stored scientific record without loading trace arrays.
- The full existing test suite is the regression boundary for already-implemented later-phase features.

</code_context>

<specifics>
## Specific Ideas

- The user considers the spike and quick-task work to have resolved most design questions already.
- Formal Phase 1 work should look for errors and missing evidence, then make the smallest justified corrections.
- A clean audit that finds no substantive gap is a valid outcome; planning must not invent implementation work.

</specifics>

<deferred>
## Deferred Ideas

None — discussion stayed within phase scope. Existing BP4, BB-code, beam-search, and transfer experiments remain assigned to later roadmap phases or post-v1 decoder-intervention work.

</deferred>

---

*Phase: 1-Binary Adversarial Trace MVP*
*Context gathered: 2026-10-14*
