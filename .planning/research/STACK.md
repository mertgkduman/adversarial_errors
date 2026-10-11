# Stack Research

**Domain:** Instrumented quantum error-correction decoder experiments
**Researched:** 2026-10-11
**Confidence:** HIGH for the Python/decoder architecture; MEDIUM for the unresolved `[[72,6,12]]` code identity

## Recommended Stack

### Core Technologies

| Technology | Version | Purpose | Why Recommended |
|------------|---------|---------|-----------------|
| CPython | 3.13.15 | Runtime and CLI | Matches the validated sibling `affine_decoder` environment and has current scientific wheels. |
| uv | 0.12.21 | Reproducible environments and lockfile | Matches `affine_decoder`; supports exact locked/offline runs after provisioning. |
| NumPy | 2.5.3 | Dense GF(2), message arrays, trace analysis | Fast, inspectable, and already validated by the reference architecture. |
| SciPy | 1.18.1 | CSR check matrices and sparse graph preparation | Canonical interchange for the target LDPC matrices; hot loops can use flattened edge arrays. |
| Pydantic | 2.13.5 | Strict immutable configs, manifests, and results | Mirrors `affine_decoder`'s auditable contracts and rejects ambiguous experiment state. |

### Supporting Libraries

| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| qldpc | 0.4.1 | Construction and algebra oracle | Cross-check surface/CSS constructors, parameters, and logical operators; do not make it the trace implementation. |
| ldpc | 2.4.1 | Binary BP differential baseline | Compare final LLRs/decisions for compatible schedules and channel settings. Its public API exposes final `log_prob_ratios`, not the complete per-iteration trace required here. |
| galois | 0.4.11 | Independent GF(2) validation | Test ranks, null spaces, and small-code identities; keep out of decoder hot loops. |
| Matplotlib | 3.11.2 | Reproducible static plots | Plot LLR traces, tail averages, deviations, oscillation metrics, and cross-code summaries. |
| PyArrow | 26.0.0 (optional campaign extra) | Columnar experiment tables | Add once multi-run output outgrows JSON/NPZ; not required for the first executable experiment. |

### Development Tools

| Tool | Purpose | Notes |
|------|---------|-------|
| pytest 9.1.1 | Unit, invariant, golden-trace, and integration tests | Separate fast deterministic tests from campaign tests. |
| Hypothesis 6.168.3 | Property tests for half/complement and matrix invariants | Generate small even-weight checks and verify symmetry claims. |
| Ruff 0.16.x | Formatting and linting | Pin exact patch in the lockfile. |

## Installation

```bash
uv sync --locked
uv run pytest -q
uv run adversarial-errors run experiments/example.toml
```

Core runtime dependencies should remain NumPy, SciPy, and Pydantic. Put `qldpc`, `ldpc`, `galois`, plotting, and columnar output in named dependency groups so the reference decoder remains inspectable.

## Decoder Implementation Decision

The project needs owned, one-step-at-a-time binary BP and BP4 kernels because tracing only the final beliefs is insufficient. Reuse the architecture of the sibling `affine_decoder`, specifically:

- prepared graphs with deterministic `check_ptr`, `edge_var`, `edge_pauli`, `var_ptr`, and `var_edge` arrays;
- immutable iteration-zero state;
- a public single-iteration transition returning the next state and a complete snapshot;
- explicit `off`, `aggregate`, and `full_trace` diagnostic modes;
- a deterministic trace-memory budget checked before decoding;
- strict result records that separate operational decoder facts from scientific success classification;
- source/deviation registries and replayable graph/config identities.

The BP4 numerical kernels may be adapted from `../affine_decoder/src/affine_decoder/decoders/bp4.py` under this workspace owner's authority, but the new package should expose domain-specific diagnostics rather than importing a sibling checkout at runtime. Binary BP should implement the analogous state/step/result boundary and use `ldpc.BpDecoder` only as a differential oracle.

## Alternatives Considered

| Recommended | Alternative | When to Use Alternative |
|-------------|-------------|-------------------------|
| Owned traced BP/BP4 | Call `ldpc` for every decode | Use for final-output baselines; it does not satisfy complete iteration tracing. |
| Flattened Tanner edge arrays | Sparse matrix operations inside every iteration | Fine for an initial algebra prototype, not for repeated trace campaigns. |
| Strict JSON manifest + compressed NPZ trace | Pickled result objects | Never use pickle as a durable scientific format; use NPZ for arrays and JSON for metadata. |
| Owned code recipes with hashes | Depend entirely on third-party constructors | Third-party constructors are useful oracles but do not by themselves establish source identity. |

## What NOT to Use

| Avoid | Why | Use Instead |
|-------|-----|-------------|
| BP+OSD/LSD as the primary decoder | Post-processing changes the failure mode under study. | Pure BP and pure BP4; keep post-processors as future controls. |
| Early stopping in adversarial trace runs | A syndrome-matching hard decision may truncate the oscillation/average window. | Fixed iteration count with `early_stopping=false`; report first match separately. |
| Final LLR only | Hides two-cycles, higher-period oscillations, and transient symmetry. | One snapshot per iteration plus tail-window diagnostics. |
| Blind copy of `affine_decoder` result models | Those models encode a different scientific contract. | Preserve its architecture but define adversarial-pair-specific schemas. |
| Unauthenticated downloaded matrices | Code parameters may be mislabeled or qubits reordered. | Recipe plus raw/canonical hashes and exact algebraic validation. |

## Version Compatibility

| Package | Compatible With | Notes |
|---------|-----------------|-------|
| NumPy 2.5.3 | Python 3.13.15 | Validated in `affine_decoder`. |
| SciPy 1.18.1 | NumPy 2.5.3, Python 3.13.15 | Validated in `affine_decoder`. |
| Pydantic 2.13.5 | Python 3.13.15 | Use frozen, strict records for public artifacts. |
| qldpc 0.4.1 | Python 3 | Pin exact version because its API is pre-1.0. |
| ldpc 2.4.1 | Python >=3.10 | Pin and record schedule, method, scaling, and iteration cap explicitly. |

## Sources

- Local architectural authority: `../affine_decoder/src/affine_decoder/decoders/bp4.py` and `models.py` — prepared graph, immutable iteration state, snapshots, diagnostic modes, trace budgets, replay validation.
- [qLDPC library map](https://qldpc.readthedocs.io/library_map.html) — `SurfaceCode`, `CSSCode`, sector matrices, and logical-operator APIs.
- [qLDPC 0.4.1 package](https://pypi.org/project/qldpc/) — current stable package version on 2026-10-11.
- [LDPC BP decoder API](https://software.roffe.eu/ldpc/ldpc/bp_decoder.html) — binary BP schedules, methods, iteration count, and final LLR API.
- [LDPC 2.4.1 package](https://pypi.org/project/ldpc/) — current release and Python compatibility.
- [Matplotlib 3.11.2 package](https://pypi.org/project/matplotlib/) — current plotting release.

---
*Stack research for: adversarial quantum BP experiments*
*Researched: 2026-10-11*
