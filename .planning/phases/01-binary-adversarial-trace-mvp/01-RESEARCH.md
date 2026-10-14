# Phase 1: Binary Adversarial Trace MVP - Research

**Researched:** 2026-10-14
**Domain:** Audit and hardening of an existing Python quantum-code/BP experiment path
**Confidence:** HIGH for repository findings; MEDIUM for the intended semantics of the remaining requirement ambiguities

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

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

### Deferred Ideas (OUT OF SCOPE)

None — discussion stayed within phase scope. Existing BP4, BB-code, beam-search, and transfer experiments remain assigned to later roadmap phases or post-v1 decoder-intervention work.
</user_constraints>

The constraints above are copied verbatim from the phase context. [VERIFIED: `.planning/phases/01-binary-adversarial-trace-mvp/01-CONTEXT.md`]

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| CODE-01 | Researcher can import CSS or phase-free Pauli check matrices and receive validation of their alphabet, dimensions, commutation, ranks, encoded dimension, logical basis, and canonical hashes. | `CSSCode` covers direct CSS-array construction and most validations, but no phase-free-Pauli-to-code import path exists; current hash semantics also include `name`. Gap closure is required. [VERIFIED: `src/adversarial_errors/models.py:21-74`, `src/adversarial_errors/algebra.py:14-20`, `src/adversarial_errors/models.py:62-66`] |
| CODE-02 | Researcher can generate validated surface-code instances at configurable supported sizes. | Existing `surface_code(distance)` is deterministic, rejects sizes below 2, and routes through `CSSCode`; focused parameter tests exist. [VERIFIED: `src/adversarial_errors/codes.py:12-37`, `tests/test_codes.py:19-39`] |
| CODE-03 | Researcher can generate validated triangular color-code instances including the Steane code and at least one larger instance. | Existing `color_code(distance)` accepts odd distances at least 3; tests cover distance 3 (`[[7,1]]`) and distance 5 (`[[19,1]]`). [VERIFIED: `src/adversarial_errors/codes.py:40-69`, `tests/test_codes.py:19-39`] |
| PAIR-01 | Researcher can list eligible nonzero even-weight stabilizer generators and construct an error on exactly half of a selected support together with its complementary half. | Existing `eligible_stabilizers` and `make_adversarial_pair` implement the behavior. [VERIFIED: `src/adversarial_errors/pairs.py:48-62`, `src/adversarial_errors/pairs.py:65-106`] |
| PAIR-03 | Every generated pair records machine-checked evidence that its members have equal syndrome, differ by the selected stabilizer, have the declared weights, and are stabilizer-equivalent. | The proof dictionary checks syndrome, difference, row-space membership, equal weight, disjointness, and partitioning; explicit member-weight fields are not persisted and the proof dictionary remains mutable. Add focused proof-record hardening/evidence rather than redesigning pair construction. [VERIFIED: `src/adversarial_errors/pairs.py:107-141`, `src/adversarial_errors/pairs.py:148-168`, `src/adversarial_errors/experiments.py:194-209`] |
| PAIR-04 | Every generated pair records the analytical channel log-prior ratio and is labeled equal-posterior only when that ratio meets the configured tolerance. | Ratio and label exist, but the configured `tolerance` is not stored in `AdversarialPair` or its manifest, so the label is not independently auditable from the record. [VERIFIED: `src/adversarial_errors/pairs.py:65-75`, `src/adversarial_errors/pairs.py:112-113`, `src/adversarial_errors/pairs.py:150-166`, `src/adversarial_errors/experiments.py:194-209`] |
| BINA-01 | Researcher can run pure product-sum binary BP independently on the relevant CSS X and Z sectors under configurable binary-symmetric or explicit per-bit priors. | The BP API supports a scalar BSC rate or explicit LLR vector; experiment orchestration selects the opposing CSS sector. [VERIFIED: `src/adversarial_errors/bp.py:71-85`, `src/adversarial_errors/bp.py:166-176`, `src/adversarial_errors/experiments.py:281-296`] |
| BINA-02 | A binary BP run executes a configured fixed number of parallel-schedule iterations while recording the first syndrome-match iteration without stopping early. | The runner loops exactly `iterations` times and records only the first match; the existing five-iteration test proves it continues after a match at iteration 1. [VERIFIED: `src/adversarial_errors/bp.py:180-205`, `tests/test_bp.py:15-20`] |
| BINA-03 | A binary BP run retains the posterior LLR for every bit after every completed iteration using a documented sign convention. | Full mode stacks one posterior vector per completed iteration, and the public README/manifests define `log(P(0)/P(1))`. [VERIFIED: `src/adversarial_errors/bp.py:145-153`, `src/adversarial_errors/bp.py:186-205`, `README.md:26-33`, `src/adversarial_errors/experiments.py:327-332`] |
| DIAG-01 | Researcher can configure an iteration window and compute per-bit/qubit time averages, mean absolute averaged LLR or contrast, and support-level aggregates for both members of an adversarial pair. | Existing diagnostics compute both absolute-of-mean and mean-of-absolute vectors plus first/complement/union aggregates; experiments run them separately for both representatives. [VERIFIED: `src/adversarial_errors/diagnostics.py:301-383`, `src/adversarial_errors/experiments.py:281-326`] |
| DIAG-02 | Researcher can inspect per-iteration deviations from the selected average, including RMS deviation, maximum deviation, sign-flip count, and period-two amplitude. | Existing raw traces plus derived vectors provide the requested quantities; a golden period-two test covers cancellation and flips. Add acceptance assertions only if the requirement is interpreted as requiring the full deviations matrix to be persisted directly. [VERIFIED: `src/adversarial_errors/diagnostics.py:327-383`, `tests/test_diagnostics.py:32-40`] |
| EXPR-01 | Researcher can validate, execute, and summarize single or batch experiments from a command-line interface and resolved TOML configuration. | TOML loading, batch execution, and summary exist. The CLI validation command validates only the built-in suite, not a TOML config, and current tests invoke `main()` rather than the installed console script. Add a config-validation path or record a requirement interpretation, plus a real subprocess smoke test. [VERIFIED: `src/adversarial_errors/experiments.py:34-93`, `src/adversarial_errors/cli.py:13-49`, `tests/test_cli.py:1-33`] |
</phase_requirements>

## Project Constraints (from AGENTS.md)

- Use Python and preserve the required binary CSS BP plus later BP4 architecture; Phase 1 must not narrow the v1 scientific scope. [VERIFIED: `AGENTS.md`, Project Constraints]
- Preserve built-in surface/color/BB/gross support and external binary symplectic or CSS input extensibility. [VERIFIED: `AGENTS.md`, Project Constraints]
- Every interpreted result must be backed by commutation, dimension, stabilizer-membership, syndrome-equivalence, and complement-equivalence checks. [VERIFIED: `AGENTS.md`, Project Constraints]
- Every reproducible result records code parameters, stabilizer identity, both halves, channel/decoder settings, iteration count, and seed. [VERIFIED: `AGENTS.md`, Project Constraints]
- Use an active GSD workflow before changing repository files; this research was dispatched by `$gsd-plan-phase 1`. [VERIFIED: `AGENTS.md`, GSD Workflow Enforcement]
- Apply the spike skill's evidence discipline, but do not import its beam-selector requirements into Phase 1. The skill is scoped to diagnostic-to-beam transfer, which the phase context explicitly defers. [VERIFIED: `.codex/skills/spike-findings-adversarial_errors/SKILL.md`; `.planning/phases/01-binary-adversarial-trace-mvp/01-CONTEXT.md`]

## Summary

The end-to-end binary experiment is already implemented: validated code records, surface/color constructors, half/complement proofs, prepared Tanner graphs, fixed-cap product-sum BP, temporal diagnostics, strict TOML models, CLI routing, and structured artifacts are present and covered by focused tests. [VERIFIED: `src/adversarial_errors/models.py:21-94`, `src/adversarial_errors/codes.py:12-69`, `src/adversarial_errors/pairs.py:48-168`, `src/adversarial_errors/bp.py:23-220`, `src/adversarial_errors/diagnostics.py:301-383`, `src/adversarial_errors/experiments.py:34-93`, `src/adversarial_errors/cli.py:13-49`]

The correct planning posture is therefore a requirement audit followed by a small gap-closure pass. The material gaps are: no phase-free Pauli import/validation adapter and ambiguous “canonical” hash semantics under CODE-01; missing tolerance and explicit weight provenance in pair records; no config-only CLI validation path or installed-console subprocess test for EXPR-01; and a test configuration that prevents the full later-phase regression suite from collecting unless the repository root is added to the import path. [VERIFIED: repository inspection and local probes on 2026-10-14; `src/adversarial_errors/models.py:21-74`, `src/adversarial_errors/pairs.py:20-38`, `src/adversarial_errors/cli.py:13-30`, `pyproject.toml:34-37`]

**Primary recommendation:** Replace the provisional three-plan build decomposition with one audit/gap-closure plan (or at most two tightly coupled plans): first lock the Phase 1 requirement evidence matrix and fix the regression gate, then implement only the CODE-01 / PAIR-03 / PAIR-04 / EXPR-01 gaps that the audit confirms. [VERIFIED: locked D-01 through D-07 in `01-CONTEXT.md`]

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| TOML parsing and command routing | CLI boundary | Experiment service | `cli.main()` delegates config parsing and execution; scientific logic stays out of argparse. [VERIFIED: `src/adversarial_errors/cli.py:13-49`, `src/adversarial_errors/experiments.py:88-93`] |
| CSS/Pauli input validation and canonical identity | Core algebra/model | CLI validation adapter | All downstream pair and decoder claims depend on a validated code object; this is where the CODE-01 gap belongs. [VERIFIED: `src/adversarial_errors/models.py:21-74`, `src/adversarial_errors/algebra.py:14-178`] |
| Surface/color construction | Code recipes | Core model | Constructors create matrices and rely on `CSSCode` for recomputed invariants. [VERIFIED: `src/adversarial_errors/codes.py:12-69`] |
| Half-stabilizer selection and proof | Pair domain service | Algebra | Pair construction owns support policy; algebra owns syndrome and row-space checks. [VERIFIED: `src/adversarial_errors/pairs.py:48-168`] |
| Fixed-iteration binary decoding | Decoder kernel | Prepared graph | The kernel owns immutable state transitions; the graph owns deterministic edge layout. [VERIFIED: `src/adversarial_errors/graph.py:13-90`, `src/adversarial_errors/bp.py:42-220`] |
| Temporal metrics | Diagnostics | Experiment service | Diagnostics are pure post-processing over raw traces and pair supports. [VERIFIED: `src/adversarial_errors/diagnostics.py:301-383`, `src/adversarial_errors/experiments.py:297-326`] |
| JSON/NPZ/CSV/figures | Artifact storage | Experiment service | `run_experiment` materializes artifacts after computation; durable campaign guarantees beyond single-run execution remain Phase 3. [VERIFIED: `src/adversarial_errors/experiments.py:477-510`; `.planning/ROADMAP.md`, Phase 3] |

## Requirement Audit Findings

### 1. CODE-01 is the primary implementation gap

`CSSCode(name, hx, hz)` already acts as a direct CSS-array import boundary. It copies/rejects non-binary matrices, requires equal positive widths, checks CSS commutation, recomputes ranks and `k`, constructs paired logical bases, freezes the matrix arrays, and computes a stable hash. [VERIFIED: `src/adversarial_errors/algebra.py:14-21`, `src/adversarial_errors/models.py:21-74`]

There is no public function that accepts a phase-free Pauli matrix and returns a validated code artifact, and `prepare_pauli_graph` is only a graph preparer: it checks two-dimensional shape and values after coercion, but does not validate stabilizer commutation, rank, encoded dimension, or logical basis. [VERIFIED: `src/adversarial_errors/graph.py:82-90`; repository-wide `rg` inspection on 2026-10-14]

A positive falsification probe showed that `prepare_pauli_graph(np.array([[256]]))` is accepted as an empty graph because coercion to `uint8` happens before the `> 3` alphabet check. This must not become the CODE-01 import validator. [VERIFIED: local probe on 2026-10-14; `src/adversarial_errors/graph.py:86-90`]

The current `matrix_hash` includes the human `name` label: `labels=("css-code-v1", self.name)`. The same `hx`/`hz` matrices instantiated under a different name therefore produce different hashes. That is deterministic but may not satisfy the requirement's word “canonical.” [VERIFIED: `src/adversarial_errors/models.py:62-66`; local probe on 2026-10-14]

**Prescriptive planning guidance:** add a narrow, documented import adapter in `models.py` or `codes.py`, keep `CSSCode` as the authoritative validated representation, reject the original (pre-cast) alphabet before any `uint8` conversion, and add invalid-shape/alphabet/commutation plus logical-basis invariant tests. Do not create a parallel algebra stack. [VERIFIED: existing ownership boundaries in `src/adversarial_errors/models.py` and `src/adversarial_errors/algebra.py`]

### 2. Pair construction is correct, but its evidence record is incomplete

The selection enum is exactly `Selection = Literal["deterministic", "random", "exhaustive"]`, and sector is exactly `Sector = Literal["x", "z"]`. Pair enumeration canonicalizes complements by retaining a half only when `half <= complement`. [VERIFIED: `src/adversarial_errors/pairs.py:16-17` (verbatim values), `src/adversarial_errors/pairs.py:54-62`]

The proof record already fails closed if any of these exact keys is false: `"same_syndrome"`, `"pauli_syndrome_agrees"`, `"difference_is_stabilizer"`, `"stabilizer_in_declared_row_space"`, `"equal_weight"`, `"disjoint_halves"`, and `"support_partition"`. [VERIFIED: `src/adversarial_errors/pairs.py:124-141` (verbatim values)]

The analytical BSC ratio is `(len(first_support) - len(complement_support)) * log(p/(1-p))`, and `equal_posterior` is set only when its magnitude is at most the supplied tolerance. However, the tolerance is absent from both the dataclass and manifest. [VERIFIED: `src/adversarial_errors/pairs.py:73-74`, `src/adversarial_errors/pairs.py:112-113`, `src/adversarial_errors/pairs.py:150-166`, `src/adversarial_errors/experiments.py:194-209`]

Although `AdversarialPair` is a frozen dataclass and its arrays are made read-only, `proof` is a mutable dictionary. A caller can therefore mutate the claimed proof after construction. [VERIFIED: `src/adversarial_errors/pairs.py:20-38`, `src/adversarial_errors/pairs.py:148-150`; Python dataclass behavior is exercised directly by repository code]

**Prescriptive planning guidance:** record `tolerance`, `first_weight`, `complement_weight`, and the analytical channel model in the pair/manifest evidence; make the proof mapping immutable or copy it at every public boundary; and add tests that recompute every proof claim rather than merely asserting `all(pair.proof.values())`. [VERIFIED: current weak assertion in `tests/test_pairs.py:8-15`]

### 3. Binary BP satisfies the Phase 1 decoder contract

The trace-mode discrete values are exactly `Literal["off", "aggregate", "full"]`; `BinaryBPConfig` validates positive iterations/clip and damping in `[0, 1)`. [VERIFIED: `src/adversarial_errors/bp.py:14-39` (verbatim values)]

Iteration-zero state is built from the prior and zero check messages using copied, read-only arrays. Every call to `binary_bp_step` returns a new state and a complete snapshot containing iteration, posterior LLR, hard decision, observed syndrome, match flag, and clipping count. [VERIFIED: `src/adversarial_errors/bp.py:17-20`, `src/adversarial_errors/bp.py:42-56`, `src/adversarial_errors/bp.py:77-85`, `src/adversarial_errors/bp.py:140-153`]

The full runner preflights posterior-trace bytes, executes exactly the configured number of transitions, records the first match without stopping, and retains one posterior vector per completed iteration. [VERIFIED: `src/adversarial_errors/bp.py:166-220`]

Do not rewrite this kernel in Phase 1. Add only missing contract tests around explicit nonuniform priors, X/Z sector routing, snapshot immutability, and trace shape if the final evidence matrix does not already cite adequate coverage. [VERIFIED: existing tests in `tests/test_bp.py:7-56` and `tests/test_experiments.py:31-37`]

### 4. Diagnostics satisfy the mathematical behavior; acceptance should test stored visibility

`diagnose_scalar_trace` selects the final configured window, computes temporal mean, mean absolute value, deviations, per-variable RMS/max deviation, sign flips, period-two amplitude, and lag-two residual, then aggregates over first/complement/union supports. [VERIFIED: `src/adversarial_errors/diagnostics.py:327-383`]

The metric names persisted to summaries include `"mean_abs_averaged_llr"`, `"mean_averaged_abs_llr"`, `"rms_deviation"`, `"max_deviation"`, `"mean_sign_flips"`, and `"mean_period_two_amplitude"`. [VERIFIED: `src/adversarial_errors/diagnostics.py:313-324` (verbatim values)]

Raw traces are stored in NPZ while only support summaries enter the JSON manifest and CSV; the full per-iteration deviation matrix is recomputable but is not separately persisted. [VERIFIED: `src/adversarial_errors/experiments.py:297-326`, `src/adversarial_errors/experiments.py:477-502`]

**Prescriptive planning guidance:** treat DIAG-01/02 as satisfied if “inspect” permits recomputation from the authoritative trace plus stored window; otherwise add a derived deviations array without changing decoder updates. The more important acceptance test is that `summarize` exposes all required support metrics for both pair members. [ASSUMED]

### 5. EXPR-01 needs contract-level CLI evidence

Campaign config models use `ConfigDict(extra="forbid")`, so undeclared TOML fields are rejected after `tomllib.load` parses the file. Pydantic documents `extra` values `allow`, `ignore`, and `forbid`; Python 3.12 documents that `tomllib.load` reads a binary TOML file into a dictionary and raises on invalid TOML. [VERIFIED: `src/adversarial_errors/experiments.py:34-75`, `src/adversarial_errors/experiments.py:88-93`; CITED: https://docs.pydantic.dev/2.1/api/config/; CITED: https://docs.python.org/3.12/library/tomllib.html]

The CLI's exact subcommands are `"validate"`, `"run"`, `"replay"`, and `"summarize"`; only `validate --suite` exists, while `run --config ... --output ...` performs parse/validation and execution together. [VERIFIED: `src/adversarial_errors/cli.py:13-30` (verbatim values)]

Existing CLI tests call `main([...])` in-process. They do not invoke the declared console entry point `adversarial-errors = "adversarial_errors.cli:main"`. [VERIFIED: `tests/test_cli.py:1-33`, `pyproject.toml:28-29`]

**Prescriptive planning guidance:** add `validate --config PATH` as an additive command path if EXPR-01 is interpreted literally, test both a single-table and `[[experiments]]` batch config, add a `summarize` test, and add one installed-console subprocess smoke test in a clean environment. Preserve all existing commands and output keys. [ASSUMED]

## Standard Stack

No new dependency is justified for this audit/hardening phase. Preserve the declared project stack and use standard-library parsing/CLI components already present. [VERIFIED: `pyproject.toml:1-29`; locked D-02/D-03]

### Core

| Technology | Locked/Observed Version | Purpose | Why Standard Here |
|------------|-------------------------|---------|-------------------|
| CPython | Project range `>=3.11,<3.13`; uv environment `3.12.13` | Runtime and standard-library `tomllib`/`argparse` | This is the declared supported range and tested environment. [VERIFIED: `pyproject.toml:10`, local environment probe on 2026-10-14] |
| uv | Observed `0.13.0` | Lockfile-backed environment and command execution | README commands and `uv.lock` already define this workflow. [VERIFIED: `README.md:35-44`, local environment probe on 2026-10-14] |
| NumPy | `2.5.4` on Python 3.12 | GF(2) arrays, graph messages, traces, diagnostics | Existing implementation is entirely NumPy-based; the lock has a Python-version split. [VERIFIED: `uv.lock:596-647`, local environment probe on 2026-10-14] |
| Pydantic | `2.14.0` | Strict resolved experiment/campaign models | Already declared and used with `extra="forbid"`. [VERIFIED: `uv.lock:735-750`, `src/adversarial_errors/experiments.py:34-75`] |

### Supporting

| Library | Locked Version | Purpose | When to Use |
|---------|----------------|---------|-------------|
| Matplotlib | `3.11.2` | Existing fixed diagnostic figures | Keep only for current artifact generation; do not expand figure scope in Phase 1. [VERIFIED: `uv.lock:494-532`, `src/adversarial_errors/experiments.py:16-19`] |
| pytest | `9.1.1` | Unit/integration/regression evidence | Use focused Phase 1 tests per task and the complete suite as the phase regression gate. [VERIFIED: `uv.lock:825-841`] |
| Hypothesis | `6.169.0` | Property-test dependency already locked | Use only if a concise property test materially strengthens matrix/pair invariants; it is not currently imported by the Phase 1 tests. [VERIFIED: `uv.lock:257-275`; repository-wide `rg` on 2026-10-14] |
| `tomllib`, `argparse`, `hashlib` | Python 3.12 standard library | TOML parse, CLI, SHA-256 identity | Continue using the standard library rather than adding wrappers. [VERIFIED: `src/adversarial_errors/experiments.py:5-14`, `src/adversarial_errors/cli.py:3-8`] |

### Alternatives Considered

| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Existing owned GF(2)/BP code | qLDPC/LDPC runtime dependency | Useful later as an oracle/differential baseline, but adding it now violates the no-rewrite/no-unjustified-dependency posture and is not required for the identified gaps. [VERIFIED: `.planning/research/STACK.md`; `pyproject.toml:13-26`] |
| Existing stdlib CLI | Typer/Click | Would change a stable public contract without solving a Phase 1 correctness gap. [VERIFIED: `src/adversarial_errors/cli.py:13-49`; locked D-02/D-03] |
| Existing Pydantic models | Hand-written TOML field validation | Would duplicate strict validation and error handling. [VERIFIED: `src/adversarial_errors/experiments.py:34-93`] |

**Installation:** no package additions. Provision with the existing locked command `uv sync --extra dev --locked`. [VERIFIED: `README.md:35-44`, `uv.lock`]

## Package Legitimacy Audit

Not applicable: the recommended Phase 1 plan installs no new external packages. Existing dependencies are already declared in `pyproject.toml` and resolved in `uv.lock`. [VERIFIED: `pyproject.toml:13-26`, `uv.lock`]

## Architecture Patterns

### System Architecture Diagram

```text
TOML config or Python arrays
        |
        +--> [named recipe?] --yes--> surface_code / color_code
        |                         \
        +--> [external input?] -----> validated CSSCode  <-- CODE-01 gap: Pauli adapter
                                          |
                                  eligible even check?
                                      /         \
                                    no           yes
                               fail closed        |
                                           AdversarialPair + proof
                                                   |
                                         choose X or Z sector
                                                   |
                                          PreparedGraph + priors
                                                   |
                                    exact T immutable BP transitions
                                                   |
                                      raw posterior LLR trace
                                                   |
                              window diagnostics for first/complement
                                                   |
                        manifest + NPZ + CSV + figures -> CLI summarize
```

This is the current data flow with the external phase-free Pauli adapter marked as the only missing entry branch. [VERIFIED: `src/adversarial_errors/codes.py:12-69`, `src/adversarial_errors/pairs.py:65-168`, `src/adversarial_errors/bp.py:166-220`, `src/adversarial_errors/experiments.py:262-510`]

### Recommended Project Structure

Preserve the existing flat package; do not perform the directory refactor suggested by earlier greenfield architecture research. [VERIFIED: locked D-01/D-03 and current `src/adversarial_errors/` layout]

```text
src/adversarial_errors/
├── algebra.py       # GF(2), Pauli conversion/validation primitives
├── models.py        # authoritative validated CSSCode/import boundary
├── codes.py         # owned surface/color recipes and named dispatch
├── pairs.py         # eligible checks, half selection, proof record
├── graph.py         # deterministic Tanner edge layout
├── bp.py            # binary config/state/step/run
├── diagnostics.py   # pure temporal metrics
├── experiments.py   # strict config, orchestration, artifacts
└── cli.py           # thin command routing
tests/
├── test_algebra.py
├── test_codes.py
├── test_pairs.py
├── test_bp.py
├── test_diagnostics.py
├── test_experiments.py
├── test_cli.py
└── test_phase1_acceptance.py   # recommended focused evidence matrix
```

### Pattern 1: Requirement-first audit

**What:** Record PASS/PARTIAL/FAIL for every Phase 1 requirement with a source symbol, test, and command result before editing. [VERIFIED: locked D-01/D-04/D-07]

**When to use:** First task of the phase and again after gap closure. Do not count later-phase BP4/BB behavior toward Phase 1 acceptance. [VERIFIED: locked D-06]

### Pattern 2: Validated immutable boundary

**What:** Copy/validate arrays at construction, freeze the NumPy buffers, and expose recomputed invariants from one authoritative code record. NumPy documents that `setflags(write=False)` makes the array data area non-writeable; surrounding dictionaries still require their own immutability treatment. [VERIFIED: `src/adversarial_errors/models.py:36-66`; CITED: https://numpy.org/doc/stable/reference/arrays.ndarray.html]

**When to use:** External CSS/Pauli import and pair proof records.

### Pattern 3: Prepared graph + immutable iteration state

**What:** Build edge arrays once, construct a read-only iteration-zero state, and make each transition return `(next_state, snapshot)`. [VERIFIED: `src/adversarial_errors/graph.py:36-79`, `src/adversarial_errors/bp.py:77-153`]

**When to use:** All binary decoding paths; diagnostics must consume snapshots/traces rather than enter update equations.

### Pattern 4: Raw trace first, derived diagnostics second

**What:** Store authoritative posterior LLRs, then calculate configured-window metrics with pure functions. [VERIFIED: `src/adversarial_errors/bp.py:186-205`, `src/adversarial_errors/diagnostics.py:327-383`]

**When to use:** Both pair representatives and every acceptance fixture.

### Pattern 5: Thin CLI over services

**What:** Parse arguments in `cli.py`; validate/execute in `experiments.py`; print stable JSON. [VERIFIED: `src/adversarial_errors/cli.py:33-49`]

**When to use:** Additive config validation and summary coverage. Do not put matrix or decoder logic in the CLI.

### Anti-Patterns to Avoid

- **Greenfield rewrite:** The existing path already passes focused tests; a rewrite would violate D-01/D-03. [VERIFIED: focused 50-test run on 2026-10-14; locked phase context]
- **Using `prepare_pauli_graph` as an importer:** It lacks code-level commutation/rank/logical validation and accepts some out-of-range integers after narrowing conversion. [VERIFIED: `src/adversarial_errors/graph.py:86-90`; local probe]
- **Treating a stable name-sensitive digest as automatically canonical:** Define and test hash semantics explicitly. [VERIFIED: `src/adversarial_errors/models.py:62-66`]
- **Letting pytest's `pythonpath=["src"]` stand in for packaging evidence:** It can hide an installed-console failure and currently prevents `scripts.*` regression tests from collecting. [VERIFIED: `pyproject.toml:34-37`; local command probes]
- **Expanding acceptance into BP4, BB, beam, or campaign transfer:** Those are regression guards only in Phase 1. [VERIFIED: locked phase boundary in `01-CONTEXT.md`]

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| A second GF(2) engine | New sparse/rank abstraction | Existing `algebra.py`, hardened with targeted tests | Current constructors, pair proofs, and outcome logic already depend on its conventions. [VERIFIED: `src/adversarial_errors/algebra.py:14-178`] |
| Another decoder | Wrapper around a third-party final-output decoder | Existing `graph.py` + `bp.py` | Phase 1 requires owned per-iteration snapshots and fixed-cap behavior already present. [VERIFIED: `src/adversarial_errors/bp.py:42-220`] |
| Manual TOML schema checks | Field-by-field dict validation | `tomllib` + current Pydantic models | Existing strict models reject extras and validate bounds. [VERIFIED: `src/adversarial_errors/experiments.py:34-93`] |
| CLI framework migration | Typer/Click command tree | Existing `argparse` parser | No requirement gap justifies breaking CLI/help contracts. [VERIFIED: `src/adversarial_errors/cli.py:13-49`; locked D-02] |
| New diagnostic calculations in the BP loop | Instrumented update variants | `diagnose_scalar_trace` after decoding | Keeps observability from changing numerics. [VERIFIED: `src/adversarial_errors/experiments.py:281-326`] |
| Repository code that patches `.venv` flags | Startup hooks or site-package mutation | Clean test environment / documented environment repair | The observed console failure is caused by macOS hidden flags on this workspace's `.pth`, not by the package API. [VERIFIED: local `python -v` and `ls -lO` probes; CITED: https://github.com/python/cpython/issues/148121] |

**Key insight:** the hard work is evidence closure, not feature construction. Every new abstraction increases the chance of drifting from already-documented semantics. [VERIFIED: locked D-01 through D-07]

## Common Pitfalls

### Pitfall 1: Declaring CODE-01 complete from `CSSCode` alone

**What goes wrong:** CSS arrays validate, but the required phase-free Pauli input path remains absent. [VERIFIED: repository-wide symbol inspection]

**How to avoid:** Add one authoritative adapter and negative tests on the pre-cast alphabet, dimensions, commutation, and CSS compatibility.

**Warning sign:** tests construct only `CSSCode(hx=..., hz=...)` and never pass an `I/X/Z/Y` matrix.

### Pitfall 2: “Canonical” and “stable” are conflated

**What goes wrong:** Identical matrices with different labels hash differently, so cross-source identity cannot be established by `matrix_hash` alone. [VERIFIED: `src/adversarial_errors/models.py:62-66`; local probe]

**How to avoid:** Decide whether the requirement needs content-only canonical hashing, row-order canonicalization, or only deterministic artifact hashing; encode that decision in tests. [ASSUMED]

### Pitfall 3: Equal-posterior evidence omits its threshold

**What goes wrong:** A manifest contains a boolean label and ratio but not the tolerance that produced the label. [VERIFIED: `src/adversarial_errors/experiments.py:194-209`]

**How to avoid:** Persist the tolerance and explicit member weights/channel model.

### Pitfall 4: Passing focused tests while the regression gate is broken

**What goes wrong:** The seven primary Phase 1 test files pass, but default full-suite collection fails on three `scripts.*` imports. [VERIFIED: local commands on 2026-10-14]

**How to avoid:** Make the repository root importable in pytest (the minimal proven configuration is equivalent to `PYTHONPATH=.:src`) and require default `uv run pytest` to collect and pass all tests.

**Warning sign:** `uv run pytest --collect-only` reports 74 collected items plus three collection errors, while `PYTHONPATH=.:src uv run pytest` reports 82 passing tests. [VERIFIED: local commands on 2026-10-14]

### Pitfall 5: In-process CLI tests are mistaken for install tests

**What goes wrong:** `main([...])` passes because pytest adds `src`, while the installed console script may fail in a damaged editable environment. [VERIFIED: `tests/test_cli.py:1-33`, `pyproject.toml:34-37`; local probes]

**How to avoid:** Add one subprocess smoke test in a clean, non-hidden environment; treat local `.venv` metadata as an environment preflight, not a scientific code failure.

### Pitfall 6: Later-phase success expands Phase 1 scope

**What goes wrong:** Existing BP4/BB/beam work becomes new acceptance work or drives unnecessary refactors. [VERIFIED: `01-CONTEXT.md`, Phase Boundary]

**How to avoid:** Run later tests only as regression guards and keep acceptance mapped to the 12 Phase 1 IDs.

## Code Examples

### Existing CSS import and binary trace path

```python
import numpy as np

from adversarial_errors.models import CSSCode
from adversarial_errors.pairs import make_adversarial_pair
from adversarial_errors.bp import BinaryBPConfig, run_binary_bp
from adversarial_errors.diagnostics import diagnose_scalar_trace

code = CSSCode("imported", hx=np.asarray(hx), hz=np.asarray(hz))
pair = make_adversarial_pair(code, sector="x", error_rate=0.05, tolerance=1e-12)
result = run_binary_bp(
    code.hz,
    pair.syndrome,
    error_rate=0.05,
    config=BinaryBPConfig(iterations=20, trace_mode="full"),
)
assert result.trace is not None
diagnostics = diagnose_scalar_trace(
    result.trace,
    first_support=pair.first_support,
    complement_support=pair.complement_support,
    window=6,
)
```

The example uses existing public symbols and exact discrete values `"x"` and `"full"`. [VERIFIED: `src/adversarial_errors/pairs.py:16-17`, `src/adversarial_errors/bp.py:14`, `src/adversarial_errors/bp.py:166-220`, `src/adversarial_errors/diagnostics.py:327-383`]

### Proposed acceptance command shape

```bash
uv run pytest tests/test_phase1_acceptance.py tests/test_bp.py tests/test_diagnostics.py -q
uv run pytest
uv run adversarial-errors validate --suite
uv run adversarial-errors validate --config examples/phase1-binary.toml
uv run adversarial-errors run --config examples/phase1-binary.toml --output <temporary-output>
uv run adversarial-errors summarize <temporary-output>/01-surface-d3-x/manifest.json
```

`validate --config` and `examples/phase1-binary.toml` are recommended additions, not current interfaces. [ASSUMED]

## Verification Evidence and Strategy

### Evidence observed this session

| Check | Result | Meaning |
|------|--------|---------|
| Seven primary Phase 1 test files | `50 passed in 269.20s` | Existing algebra/code/pair/BP/diagnostic/experiment/CLI behavior is substantial and green. [VERIFIED: local command on 2026-10-14] |
| Default full-suite collection | 74 tests collected, then three `ModuleNotFoundError: scripts` collection errors | D-06 regression gate is not runnable with the documented default command. [VERIFIED: local command on 2026-10-14] |
| Full suite with repository root exposed | `82 passed in 93.61s` | The implementation itself passes all current tests once the import-path gap is corrected. [VERIFIED: `PYTHONPATH=.:src uv run pytest`, 2026-10-14] |
| Current workspace console script | `ModuleNotFoundError: adversarial_errors` | This `.venv` has macOS `hidden` flags on editable `.pth` files, which CPython skips. [VERIFIED: local `uv run adversarial-errors validate --suite`, `python -v`, and `ls -lO` probes] |
| Clean non-hidden uv environment | `adversarial-errors validate --suite` returns four records | Package metadata and console entry point work when the environment is not affected by hidden `.pth` flags. [VERIFIED: clean `UV_PROJECT_ENVIRONMENT=/tmp/...` probe on 2026-10-14] |

### Recommended phase gate

1. Build and commit a requirement evidence matrix mapping each ID to symbol, test, and artifact/CLI command. [VERIFIED: locked D-04]
2. Fix default test collection before implementation so later-phase regressions are observable. [VERIFIED: locked D-06 and local collection failure]
3. Add focused CODE-01 invalid-input and canonical-identity tests before changing import/hash behavior. [VERIFIED: current test gap in `tests/test_algebra.py` and `tests/test_codes.py`]
4. Add focused PAIR-03/04 manifest tests for weights, tolerance, immutability, and recomputed proof claims. [VERIFIED: current test only calls `all(pair.proof.values())` in `tests/test_pairs.py:8-15`]
5. Add an end-to-end binary-only surface/color TOML fixture and subprocess CLI test; do not use the BP4/BB baseline as Phase 1 acceptance. [VERIFIED: `examples/baseline.toml:3-44`; locked phase boundary]
6. Run focused tests per edit, then default `uv run pytest`, then the installed CLI smoke flow in a clean environment. [VERIFIED: local fallback suite and console probes]

## State of the Art

| Earlier Planning Assumption | Live Repository State | Impact |
|----------------------------|-----------------------|--------|
| Phase 1 needed three implementation plans | A prior quick task already delivered the vertical path and many later capabilities | Consolidate into audit/gap closure. [VERIFIED: `.planning/STATE.md`, Quick Tasks Completed; `01-CONTEXT.md` D-01/D-07] |
| External code input was part of the v1 contract | Direct CSS construction exists, but phase-free Pauli import is not exposed | CODE-01 cannot be accepted solely from built-in constructor tests. [VERIFIED: `src/adversarial_errors/models.py:21-74`; repository-wide inspection] |
| Default pytest command was a regression gate | Three later-phase tests fail collection unless `.` is added to the import path | Repair test discovery before phase verification. [VERIFIED: local command on 2026-10-14] |
| Python 3.12 avoided the editable-install problem | The current 3.12.13 workspace environment still skips OS-hidden `.pth` files; a clean non-hidden environment works | Treat this as environment metadata, not evidence that Python 3.12 support is invalid. [VERIFIED: local probes; CITED: https://github.com/python/cpython/issues/148121] |

**Deprecated/outdated:** the quick-task summary's environment-specific statement that the available Python 3.13 runtime alone caused hidden editable `.pth` failure is too narrow; the observed mechanism is the macOS hidden file flag and is reproducible in this workspace's 3.12.13 environment. [VERIFIED: `.planning/quick/261011-h9q-build-the-v1-adversarial-quantum-error-t/261011-h9q-SUMMARY.md:44-49`; local probes]

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | Phase-free Pauli input for Phase 1 should be required to describe a CSS-compatible stabilizer code, with non-CSS mixed/Y checks rejected clearly rather than silently projected. [ASSUMED] | CODE-01 | If general stabilizer imports are required, `CSSCode` is not expressive enough and the gap is larger. |
| A2 | “Canonical hash” means a content identity independent of the human code name, but may or may not require row-order canonicalization. [ASSUMED] | CODE-01 | Changing hash semantics affects manifests and stored artifact consumers, a costly D-02 contract. |
| A3 | EXPR-01's word “validate” requires a config-only CLI operation rather than considering validation performed implicitly by `run`. [ASSUMED] | EXPR-01 | An unnecessary command could be added if implicit validation is accepted. |
| A4 | DIAG-02 permits per-iteration deviations to be recomputed from the retained raw trace rather than requiring a second stored deviations matrix. [ASSUMED] | DIAG-02 | If direct persistence is required, current artifacts are incomplete. |

## Open Questions

1. **What exact phase-free Pauli inputs are valid for a binary CSS-sector experiment?**
   - What we know: the package's authoritative code type is `CSSCode`, while Pauli graph preparation accepts general `I/X/Z/Y` entries. [VERIFIED: `src/adversarial_errors/models.py:21-74`, `src/adversarial_errors/graph.py:86-90`]
   - What's unclear: whether CODE-01 requires validation-only support for general stabilizer matrices or conversion only for CSS-compatible Pauli rows. [ASSUMED]
   - Recommendation: planner should make this a named acceptance decision before changing public hash/data models; the minimal Phase 1 choice is CSS-compatible conversion with fail-closed rejection of mixed/Y rows. [ASSUMED]

2. **What is the required equivalence relation for a canonical hash?**
   - What we know: current hash includes `name` and exact row/byte order. [VERIFIED: `src/adversarial_errors/algebra.py:168-178`, `src/adversarial_errors/models.py:62-66`]
   - What's unclear: whether aliases and row-permuted but identical stabilizer spaces should share a hash. [ASSUMED]
   - Recommendation: preserve the existing `matrix_hash` contract unless a separate content/canonical hash can be added additively; avoid silently changing stored identities. [VERIFIED: locked D-02]

3. **Does CLI “validate” mean config-only validation?**
   - What we know: `validate --suite` validates built-ins and `run` validates TOML while executing. [VERIFIED: `src/adversarial_errors/cli.py:17-22`, `src/adversarial_errors/experiments.py:88-93`]
   - Recommendation: add `validate --config` additively unless the phase acceptance record explicitly documents that implicit validation satisfies EXPR-01. [ASSUMED]

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| uv | Provisioning/tests/CLI | ✓ | 0.13.0 | None needed. [VERIFIED: local probe] |
| CPython through uv | Package runtime | ✓ | 3.12.13 | Project supports 3.11 as well. [VERIFIED: local probe; `pyproject.toml:10`] |
| NumPy | Algebra/BP/diagnostics | ✓ | 2.5.4 | None needed. [VERIFIED: local probe] |
| Pydantic | TOML config models | ✓ | 2.14.0 | None needed. [VERIFIED: local probe] |
| Matplotlib | Fixed figures | ✓ | 3.11.2 | None needed for acceptance if figure tests remain existing. [VERIFIED: local probe] |
| pytest | Verification | ✓ | 9.1.1 | Expose repository root until pytest config is fixed. [VERIFIED: local probe] |
| Installed console entry point in current `.venv` | CLI smoke | ✗ environment-specific | package 0.1.0 metadata exists | Use a clean non-hidden uv environment for verification; do not patch repository code to mutate site-packages. [VERIFIED: local probes] |

**Missing dependencies with no fallback:** none. [VERIFIED: local environment probe]

**Missing dependencies with fallback:** current workspace console resolution is blocked by hidden `.pth` metadata; a clean non-hidden uv environment successfully runs the console entry point. [VERIFIED: local probes]

## Security Domain

Security enforcement is enabled at ASVS level 1 in project config. This is a local research CLI with no network service, authentication, sessions, or user-to-user authorization boundary. [VERIFIED: `.planning/config.json`; `src/adversarial_errors/cli.py:13-49`]

### Applicable ASVS Categories

| ASVS Category | Applies | Standard Control |
|---------------|---------|-----------------|
| V2 Authentication | no | No identity boundary exists in Phase 1. [VERIFIED: current CLI architecture] |
| V3 Session Management | no | No sessions exist. [VERIFIED: current CLI architecture] |
| V4 Access Control | no | The process acts with the invoking user's filesystem authority. [VERIFIED: `src/adversarial_errors/experiments.py:262-264`, `src/adversarial_errors/cli.py:20-30`] |
| V5 Input Validation | yes | Pydantic `extra="forbid"`, numeric bounds, pre-cast matrix alphabet validation, shape checks, and fail-closed commutation/proof checks. Existing controls are partial for phase-free Pauli input. [VERIFIED: `src/adversarial_errors/experiments.py:34-75`, `src/adversarial_errors/algebra.py:14-21`, `src/adversarial_errors/models.py:36-50`] |
| V6 Cryptography | limited | SHA-256 is used for content identity, not authentication or secrecy; no cryptographic protocol should be added. [VERIFIED: `src/adversarial_errors/algebra.py:168-178`, `src/adversarial_errors/experiments.py:96-105`] |

### Known Threat Patterns for the Stack

| Pattern | STRIDE | Standard Mitigation |
|---------|--------|---------------------|
| Oversized TOML, distance, iteration, or matrix input exhausts CPU/memory | Denial of Service | Keep strict numeric/schema validation; add reasonable import/config size checks where an external-input path is added; retain trace-budget preflight. [VERIFIED: current lower-bound-only fields in `src/adversarial_errors/experiments.py:45-54`, trace budget in `src/adversarial_errors/bp.py:177-179`] |
| Integer narrowing accepts invalid Pauli symbols | Tampering | Validate the original dtype/value domain before conversion to `uint8`. [VERIFIED: local `256` probe; `src/adversarial_errors/graph.py:86-90`] |
| Existing artifact files are silently overwritten in a selected output directory | Tampering | For Phase 1 acceptance use a fresh temporary output; durable atomic/non-overwrite policy remains Phase 3 unless the audit classifies this as an EXPR-01 blocker. [VERIFIED: `src/adversarial_errors/experiments.py:262-264`, `src/adversarial_errors/experiments.py:477-502`; `.planning/ROADMAP.md`, Phase 3] |
| Mutable proof metadata is changed after validation | Tampering | Freeze/copy proof records at public and serialization boundaries. [VERIFIED: `src/adversarial_errors/pairs.py:20-38`, `src/adversarial_errors/experiments.py:194-209`] |

## Sources

### Primary (HIGH confidence)

- `01-CONTEXT.md`, `REQUIREMENTS.md`, `ROADMAP.md`, and `STATE.md` — scope, locked decisions, requirement wording, and prior implementation history.
- `README.md`, `pyproject.toml`, `uv.lock`, `examples/baseline.toml`, and `DIAGNOSTIC_METRICS.md` — documented public contract and resolved environment.
- `src/adversarial_errors/{algebra,models,codes,pairs,graph,bp,diagnostics,experiments,cli}.py` — live source of truth.
- Primary Phase 1 tests plus local pytest/CLI/probe outputs from 2026-10-14.

### Secondary (MEDIUM confidence)

- https://docs.python.org/3.12/library/tomllib.html — TOML parse behavior.
- https://docs.pydantic.dev/2.1/api/config/ — strict extra-field configuration semantics.
- https://numpy.org/doc/stable/reference/arrays.ndarray.html — ndarray writeability flags.
- https://github.com/python/cpython/issues/148121 — macOS hidden `.pth` failure mechanism matching the local probe.

### Tertiary (LOW confidence)

- None used as authority. Ambiguous requirement interpretations are isolated in the Assumptions Log.

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — declared files, lockfile, and live versions agree, except the earlier research's Hypothesis patch version is stale relative to `uv.lock`. [VERIFIED: `uv.lock:257-275`]
- Architecture: HIGH — traced directly through live source and tests.
- Pitfalls: HIGH for observed gaps and command failures; MEDIUM for proposed requirement interpretations.

**Research date:** 2026-10-14
**Valid until:** 2026-11-13 for repository structure; re-run environment and test probes after any packaging/config change.
