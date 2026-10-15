# Walking Skeleton — Adversarial Errors in Quantum BP Decoding

**Phase:** 1
**Generated:** 2026-10-14

## Capability Proven End-to-End

A researcher can supply a resolved TOML campaign to the installed `adversarial-errors` console, validate it without executing, run a surface/color half-stabilizer experiment for an exact binary-BP iteration count, and summarize the durable pair proof and LLR diagnostics.

## Architectural Decisions

| Decision | Choice | Rationale |
|---|---|---|
| Runtime and package | CPython 3.11–3.12, `src/` package layout, `uv` lockfile | Matches the existing tested scientific stack and keeps local runs reproducible. |
| CLI boundary | Standard-library `argparse` in `src/adversarial_errors/cli.py` | Preserves the published console contract and keeps scientific logic out of command routing. |
| Configuration | `tomllib` plus strict Pydantic models in `src/adversarial_errors/experiments.py` | One schema validates both single-experiment and batch TOML inputs and rejects undeclared keys. |
| Scientific records | Frozen dataclasses with owned, read-only NumPy arrays | Code, pair, graph, and decoder-state evidence cannot drift after validation. |
| Decoder architecture | Prepared flattened Tanner graph, immutable state, one parallel product-sum transition per iteration | Exposes every completed-iteration posterior without changing decoder numerics for diagnostics. |
| Data/artifact persistence | JSON manifest, compressed NPZ traces, CSV summaries, PNG figures under a run directory | Keeps metadata inspectable and numerical arrays compact without pickle. |
| Identity | Preserve name-sensitive `matrix_hash`; add a separately versioned canonical row-space identity | Existing manifests and pair hashes remain compatible while imported aliases can share a content identity. |
| Auth and database | None | The application is a local research CLI; it has no identity boundary or mutable database. |
| Deployment target | Locked local environment plus installed `adversarial-errors` console entry point | The meaningful deployment is a clean install that runs the complete command path, not a web service. |
| Directory layout | `src/adversarial_errors/`, `tests/`, `examples/`, `.planning/phases/` | Preserves the established flat scientific-module ownership boundaries. |

## End-to-End Interaction

```text
TOML path
  -> argparse command routing
  -> strict CampaignConfig resolution
  -> validated generated/imported CSSCode
  -> immutable half/complement AdversarialPair proof
  -> fixed-count binary BP over the opposing CSS sector
  -> authoritative posterior-LLR traces
  -> pure tail-window diagnostics for both representatives
  -> manifest.json + traces.npz + summary.csv + figures
  -> summarize JSON on stdout
```

Scientific interpretation is downstream of validation: commutation, dimensions, ranks, logical-basis dimensions, stabilizer membership, syndrome equivalence, complement partitioning, member weights, and equal-posterior tolerance evidence must be recorded before diagnostics are treated as results.

## Stack Touched in Phase 1

- [x] Package scaffold — existing `pyproject.toml`, locked `uv` environment, lint/test entry points.
- [x] CLI routing — `validate`, `run`, and `summarize` form the real interaction surface.
- [x] Domain validation — generated and imported checks resolve to one authoritative `CSSCode`.
- [x] Scientific computation — pair construction, fixed-iteration binary BP, and trace diagnostics are real production paths.
- [x] Persistence — JSON/NPZ/CSV/PNG artifacts are written and then read by `summarize`.
- [x] Local deployment — a clean installed console subprocess exercises the complete path.

## Package and Artifact Contract

- `src/adversarial_errors/algebra.py` owns GF(2) and phase-free Pauli validation/conversion primitives.
- `src/adversarial_errors/models.py` owns validated immutable code records and versioned identities.
- `src/adversarial_errors/codes.py` owns deterministic named surface/color recipes.
- `src/adversarial_errors/pairs.py` owns support selection and immutable machine-checkable pair evidence.
- `src/adversarial_errors/graph.py` and `src/adversarial_errors/bp.py` own graph preparation and binary updates.
- `src/adversarial_errors/diagnostics.py` consumes traces after decoding; it does not participate in updates.
- `src/adversarial_errors/experiments.py` resolves config, orchestrates runs, and writes artifacts.
- `src/adversarial_errors/cli.py` parses arguments, delegates to services, and emits JSON.
- Runtime artifacts live only in the user-selected output directory; repository source never depends on generated install mirrors or `.planning/research/.cache/`.

## Local Execution Contract

From the repository root:

```bash
uv sync --extra dev --locked
PYTHONPATH=.:src uv run pytest
uv tool run --isolated --from . adversarial-errors validate --config examples/phase1_binary.toml
uv tool run --isolated --from . adversarial-errors run --config examples/phase1_binary.toml --output <fresh-output-directory>
uv tool run --isolated --from . adversarial-errors summarize <fresh-output-directory>/01-surface-d3-x/manifest.json
```

The isolated console invocation is the packaging proof. The repository must not mutate `.venv`, site-packages, or macOS file flags to compensate for a damaged editable environment.

## Out of Scope (Deferred to Later Slices)

- BP4 acceptance and authoritative four-state traces.
- Canonical BB `[[72,12,6]]` and gross `[[144,12,12]]` acceptance.
- Canonical pair enumeration/sampling, equivalence-aware outcome classification, and deterministic replay guarantees.
- Cross-code campaigns, comparison figures, beam decoding, and diagnostic-to-beam transfer.
- A web UI, authentication layer, network service, or database.

## Subsequent Slice Plan

- Phase 2 adds the same observable path for BP4 and the two authenticated bivariate-bicycle code recipes without changing the Phase 1 CLI/config/artifact boundaries.
- Phase 3 layers canonical batch selection, replay, equivalence-aware classification, and cross-code reporting onto the same resolved-config and artifact contracts.
