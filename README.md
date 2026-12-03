# Adversarial Errors

Explore the [research results and interactive report](https://mertgkduman.github.io/adversarial_errors/).

[Decoder interventions and physical ambiguity — k=0, encoded codes and memory circuits](results/intervention-symmetry/REPORT.md) · [PDF](results/intervention-symmetry/intervention-study.pdf)

`adversarial-errors` is a reproducible Python research toolkit for exposing a characteristic failure mode of bit-wise quantum belief-propagation decoders.

If an even-weight stabilizer is split into two equal halves, the two errors differ by that stabilizer. They have the same syndrome and logical action and, under a symmetric memoryless channel, the same prior and posterior probability. A bit-wise decoder can nevertheless oscillate between their representatives or average their bit marginals toward zero. This package constructs those pairs, records every BP iteration, and measures that behavior directly.

The code-capacity size study measures how often physical corrections tie within the drawn logical class across periodic surface, BB and HGP codes. [Findings and probability curves](results/degeneracy-size/REPORT.md)

## Included code suite

- Periodic toric surface codes at configurable distance.
- Triangular 6.6.6 color codes at configurable odd distance, including the `[[7,1,3]]` Steane code.
- The canonical bivariate-bicycle `[[72,12,6]]` code.
- The gross `[[144,12,12]]` code.
- Source-locked literature candidates: BB `[[90,8,10]]`, `[[108,8,10]]`, and `[[288,12,18]]`; cyclic HGP `[[450,32,8]]`; T1 `[[126,12,d<11]]`; Tanner LP `[[1054,140,20]]`; coprime BB `[[126,12,10]]` and `[[154,6,16]]`; and GB `[[254,28,d=14–20]]`.

Every constructor recomputes CSS commutation, GF(2) ranks, encoded dimension, paired logical bases, check weights, and a stable matrix hash. The bundled BB recipes use

```text
A = x^3 + y + y^2
B = y^3 + x + x^2
Hx = [A | B]
Hz = [B^T | A^T]
```

with `(ell, m) = (6, 6)` and `(12, 6)`, respectively.

## Decoders and trace convention

- Binary parallel product-sum BP acts on the opposing CSS check matrix. Its LLR is `log(P(0)/P(1))`, so a negative value favors an error.
- BP4 operates jointly in `I/X/Z/Y` order and retains normalized four-state posterior log weights. Scalar diagnostics are explicitly derived projections; the four-state trace remains authoritative.
- Both decoders execute the exact configured iteration count. A first syndrome-match iteration is recorded but never triggers early stopping.
- `off`, `aggregate`, and `full` retention modes use identical state transitions. Full traces are preflighted against a deterministic memory budget.

The main temporal diagnostic takes a configurable tail window and reports the per-variable time average, mean absolute averaged LLR or BP4 local contrast, RMS and maximum deviations, sign-flip counts, period-two amplitude, and lag-two residual. Each metric is aggregated separately over the selected half, its complement, and their union.

## Quick start

The project uses `uv` and Python 3.11–3.12:

```bash
uv sync --extra dev
uv run pytest
uv run adversarial-errors validate --suite
uv run adversarial-errors validate --config examples/phase1_binary.toml
uv run adversarial-errors run --config examples/baseline.toml --output results/baseline
```

`validate --config` resolves and validates TOML without running a decoder or
creating output artifacts. `examples/phase1_binary.toml` is the small,
binary-only surface/color acceptance campaign; `examples/baseline.toml` remains
the four-family binary/BP4 baseline.

The baseline campaign runs binary BP and BP4 across all four code families. To replay one run exactly:

```bash
uv run adversarial-errors replay \
  --manifest results/baseline/01-surface-d3-x/manifest.json \
  --output results/replay-surface-d3-x
```

To inspect a run without loading its arrays:

```bash
uv run adversarial-errors summarize results/baseline/01-surface-d3-x/manifest.json
```

To reproduce the exhaustive literature-code diagnostic campaign (SHYPS is intentionally excluded):

```bash
PYTHONPATH=src uv run python scripts/run_literature_diagnostics.py \
  --suite new --output results/literature_code_diagnostics --batch-size 128
```

The campaign stores complete BP/BP4 traces for one deterministic representative pair per code and aggregate diagnostic rankings for every non-complementary half of every eligible X stabilizer.

## Configuration

Campaigns are TOML files containing one or more `[[experiments]]` entries:

```toml
schema_version = 1

[[experiments]]
name = "surface-d3-x"
code = "surface"
distance = 3
sector = "x"
stabilizer_index = 0
selection = "deterministic" # deterministic, random, or exhaustive
selection_index = 0
seed = 101
error_rate = 0.05
pair_tolerance = 1e-12 # finite, nonnegative threshold for the equal-posterior label
iterations = 20
window = 6
decoders = ["binary", "bp4"]
clip = 50.0
damping = 0.0 # fraction of each previous message retained; must be in [0, 1)
max_trace_bytes = 536870912
```

`code` accepts the original suite aliases plus `bb90`, `bb108`, `bb288`, `cyclic-hgp-450`, `t1`, `lp-tanner-1054`, `coprime-bb-126`, `coprime-bb-154`, and `gb-254`. A single experiment table without `[[experiments]]` is accepted as a one-run campaign.

## Artifacts

The standalone HTML report, its JSON snapshot, and the suppression campaign's
`general_runs.csv.gz` archive are stored with [Git LFS](https://git-lfs.com/).
To retrieve these files after cloning, install Git LFS and run:

```bash
git lfs install --local
git lfs pull
```

Each run directory contains:

- `manifest.json`: resolved configuration, code/pair proofs, decoder identities, outcomes, diagnostics, software and Git provenance, and artifact hashes.
- `traces.npz`: binary LLRs, complete BP4 log weights, and named BP4 projections for both representatives.
- `summary.csv`: tidy support-level diagnostics for analysis tools.
- `marginal_trace.png` and `temporal_mean.png`: fixed, provenance-linked diagnostic figures.

Outcome records separate the residual class (`exact_representative`, `stabilizer_equivalent`, `logical_failure`, or `syndrome_failure`) from fixed-cap termination (`iteration_limit`). This prevents an operational stopping fact from being mistaken for a scientific success or failure.

### Code and pair identity

Every validated `CSSCode` has two deliberately distinct identities:

- `matrix_hash` preserves the existing artifact contract and authenticates the
  exact X/Z arrays together with the human code name.
- `canonical_hash` uses deterministic GF(2) row-space bases and is independent
  of aliases, generator order, and redundant generators.

Pair manifests retain their existing structural `pair_hash` and add immutable,
independently auditable evidence: `first_weight`, `complement_weight`, the
`binary_symmetric` channel model, `error_rate`, `pair_tolerance`, the analytical
`prior_log_ratio`, the derived `equal_posterior` label, and all seven proof
claims. The in-memory proof is read-only; its manifest projection is an ordinary
JSON object.

## Python API

```python
from adversarial_errors.codes import bb_code
from adversarial_errors.models import CSSCode
from adversarial_errors.pairs import make_adversarial_pair
from adversarial_errors.bp import BinaryBPConfig, run_binary_bp

code = bb_code(72)
pair = make_adversarial_pair(code, sector="x", selection="random", seed=9)
result = run_binary_bp(
    code.hz,
    pair.syndrome,
    error_rate=0.05,
    config=BinaryBPConfig(iterations=30, trace_mode="full"),
)
assert result.trace.shape == (30, 72)
```

External CSS-compatible, phase-free Pauli checks use the same authoritative
validation path:

```python
import numpy as np

checks = np.array(
    [
        [1, 1, 1, 1, 0, 0, 0],  # pure X row
        [2, 2, 2, 2, 0, 0, 0],  # pure Z row
    ],
    dtype=np.uint8,
)
code = CSSCode.from_pauli_checks("imported-css", checks)
assert code.validation_record()["canonical_hash"] == code.canonical_hash
```

The importer validates the original integer alphabet before narrowing, rejects
`Y`-containing, mixed-X/Z, and identity-only rows, then recomputes commutation,
ranks, encoded dimension, and paired logical bases.

Paulis use the phase-free integer encoding `I=0`, `X=1`, `Z=2`, `Y=3`; multiplication is bitwise XOR.

Odd-weight stabilizer constructions are deliberately deferred until this even-weight baseline is characterized.

## Trapping and absorbing sets

The code-capacity study catalogues small CSS Tanner absorbing sets and balanced generator splits, tests both families with binary SPA and BP4, and measures their overlap with replayable depolarizing stress draws. The report includes exact BB72 and gross weight-three syndrome classes, decoder trajectories, and replay commands. [Study and results](results/tanner-sets/REPORT.md)
