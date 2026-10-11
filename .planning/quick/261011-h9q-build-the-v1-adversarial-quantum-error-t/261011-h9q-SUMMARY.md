---
id: 261011-h9q
mode: quick
status: complete
completed: 2026-10-11
implementation_commits:
  - 3e657b2
  - 8336254
  - 0513387
---

# Quick Task Summary: v1 adversarial quantum-error toolkit

## Outcome

Built the complete vertical experiment path for half-stabilizer adversarial errors across periodic surface codes, triangular color codes, the canonical bivariate-bicycle `[[72,12,6]]` code, and the gross `[[144,12,12]]` code. Both binary BP and BP4 preserve fixed-cap per-iteration beliefs and emit tail-average, deviation, sign-flip, and period-two diagnostics for an error half and its complementary representative.

## Delivered

- Deterministic GF(2), CSS, and Pauli algebra with code validation, paired logical bases, stable hashes, and all four requested code constructors.
- Canonical, random, and exhaustive-small-check half/complement selection with proof records for syndrome equality, stabilizer difference, equal weight, and equal channel prior.
- Prepared Tanner graphs plus immutable, single-step binary product-sum BP and quaternary BP4 engines adapted from the architectural patterns in `affine_decoder`.
- Full binary LLR and `I/X/Z/Y` BP4 traces, deterministic trace-memory budgets, clipping telemetry, and retention-mode invariance.
- Tail-window temporal means, absolute averaged LLR/contrast, RMS/max deviations, sign flips, period-two amplitude, lag-two residual, any-error LLR, and Pauli entropy.
- Equivalence-aware outcomes separating residual class from fixed-iteration termination.
- Strict TOML campaign configuration, CLI validation/run/summarize/replay commands, JSON manifests, compressed NPZ traces, CSV summaries, two fixed diagnostic figures, artifact hashes, and environment/Git provenance.
- A four-code baseline campaign and Python API documentation.

## Verification

- `uv run --extra dev pytest` — 33 passed.
- `uv run adversarial-errors validate --suite` — all four code artifacts passed commutation, rank, dimension, logical-basis, and even-check validation.
- `uv run adversarial-errors run --config examples/baseline.toml --output <temp>` — four experiments completed with binary BP and BP4.
- `uv run adversarial-errors replay --manifest <surface-manifest> --output <temp>` — `trace_equal=true`, `discrete_equal=true`, `passed=true`.

## Commits

| Commit | Contents |
|--------|----------|
| `3e657b2` | Validated code suite, algebra, and adversarial-pair construction |
| `8336254` | Immutable binary BP/BP4 traces and temporal diagnostics |
| `0513387` | Reproducible campaigns, CLI, artifacts, replay, docs, and cross-code tests |

## Notable Decisions

- Corrected the originally transposed `[[72,6,12]]` label to the canonical IBM `[[72,12,6]]` parameters throughout project guidance.
- Used owned, inspectable decoder transitions and code recipes; third-party decoder libraries are not runtime dependencies.
- Pinned the default development interpreter to Python 3.12 because the available Python 3.13.15 runtime skips underscore-prefixed editable-install `.pth` files, breaking normal `uv run` console-script resolution.
- Formal roadmap phase completion remains unchanged because this work was intentionally executed as a Quick task rather than phase-plan execution.

