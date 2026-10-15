# Phase 1: Binary Adversarial Trace MVP - Pattern Map

**Mapped:** 2026-10-14
**Files classified:** 14 probable new/modified files, subject to the requirement audit
**Analogs found:** 14 / 14 (one composed test analog; no exact phase-free-Pauli importer exists)

## Planning Posture

Phase 1 is an audit and narrow gap-closure pass. The repository already contains the production path for surface/color construction, adversarial-pair construction, fixed-iteration binary BP, trace retention, temporal diagnostics, experiment orchestration, and CLI artifact generation. Plans should begin with a requirement evidence matrix and edit only the confirmed gaps below.

Do not plan rewrites of `src/adversarial_errors/codes.py`, `graph.py`, `bp.py`, or `diagnostics.py`. Their existing tests are acceptance evidence and regression guards. BP4, BB/gross expansion, affine decoding, and beam experiments are out of Phase 1 scope even when their tests run in the full regression suite.

Every analog named below is Git-tracked source (`git ls-files` verified on 2026-10-14); no generated capability mirror or ignored runtime file is referenced.

## File Classification

| New/Modified File | Role | Data Flow | Closest Tracked Analog | Match Quality | Why It May Change |
|---|---|---|---|---|---|
| `pyproject.toml` | config | test-discovery | `pyproject.toml:34-37` | exact/self | Add repository root to pytest import path so later-phase regression tests collect. |
| `src/adversarial_errors/algebra.py` | utility | transform | `binary_matrix` and `css_pauli_checks` in the same file | role-match | Add/reuse strict pre-cast phase-free Pauli validation/conversion primitives only if needed by the CODE-01 adapter. |
| `src/adversarial_errors/models.py` | model | transform | `CSSCode.__post_init__` in the same file | exact/self | Keep one authoritative validated representation; add a narrow Pauli import adapter and additive canonical/content identity if audit confirms semantics. |
| `src/adversarial_errors/__init__.py` | package API | request-response | existing `CSSCode`/pair exports in the same file | exact/self | Export only a newly documented public import adapter; preserve every current export. |
| `src/adversarial_errors/pairs.py` | model/service | transform | `AdversarialPair` + `make_adversarial_pair` in the same file | exact/self | Persist tolerance, explicit member weights/channel evidence, and immutable proof metadata. |
| `src/adversarial_errors/experiments.py` | service/model | batch + file-I/O | `ExperimentConfig`, `load_campaign_config`, `_pair_manifest` | exact/self | Carry configured tolerance through orchestration and serialize independently auditable pair evidence; expose config-only validation through the service layer. |
| `src/adversarial_errors/cli.py` | controller | request-response | existing `validate`, `run`, and `summarize` branches | exact/self | Add `validate --config` without changing `validate --suite` or other command outputs. |
| `README.md` | documentation | request-response | Quick start, configuration, and Python API sections in the same file | exact/self | Document only additive public behavior and hash semantics established by tests. |
| `examples/phase1_binary.toml` (new) | config | batch | `examples/baseline.toml` | exact | Provide a binary-only surface/color acceptance campaign; do not reuse BP4/BB as Phase 1 acceptance. |
| `tests/test_algebra.py` | test | transform | existing GF(2)/Pauli unit tests in the same file | exact/self | Add invalid original-alphabet/shape cases if a shared Pauli validator is introduced. |
| `tests/test_pairs.py` | test | transform | existing suite-wide pair proof tests in the same file | exact/self | Recompute proof claims, verify persisted tolerance/weights/channel, and prove proof immutability. |
| `tests/test_experiments.py` | test | file-I/O | existing artifact/replay test in the same file | exact/self | Assert the new evidence survives manifest serialization and replay. |
| `tests/test_cli.py` | test | request-response + file-I/O | existing temp-config CLI test in the same file | exact/self | Cover config-only validation, summary output, single/batch TOML, and an installed-console smoke test. |
| `tests/test_phase1_acceptance.py` (new) | acceptance test | end-to-end batch | composed from `test_codes.py`, `test_pairs.py`, `test_experiments.py`, and `test_cli.py` | composed | Centralize the twelve Phase 1 requirement assertions only if an evidence matrix shows existing tests cannot provide clear traceability. |

## Existing Completed Surfaces (Evidence, Not Build Targets)

| Requirement Area | Production Evidence | Test Evidence | Planning Rule |
|---|---|---|---|
| CODE-02 / CODE-03 | `src/adversarial_errors/codes.py` constructors route through `CSSCode` | `tests/test_codes.py:19-45` | Cite; do not rewrite. |
| PAIR-01 | `src/adversarial_errors/pairs.py:48-106` | `tests/test_pairs.py:8-31` | Harden only the evidence record. |
| BINA-01..03 | `src/adversarial_errors/bp.py` immutable step/run path | `tests/test_bp.py` | Cite and regression-test; no kernel changes. |
| DIAG-01..02 | `src/adversarial_errors/diagnostics.py` raw-trace post-processing | `tests/test_diagnostics.py` | Treat raw trace as authoritative; add persistence only if acceptance explicitly requires it. |
| EXPR-01 execution | `src/adversarial_errors/experiments.py:262-538` and `cli.py:39-49` | `tests/test_experiments.py`, `tests/test_cli.py` | Fill config-validation/install-smoke evidence without restructuring orchestration. |

## Pattern Assignments

### `src/adversarial_errors/algebra.py` and `src/adversarial_errors/models.py`

**Role/data flow:** utility + immutable model; untrusted array input -> validated CSS record.

**Primary analog:** `src/adversarial_errors/algebra.py:14-21` validates before narrowing and returns an owned copy:

```python
def binary_matrix(value: object, *, ndim: int = 2) -> BinaryArray:
    """Return a copied uint8 GF(2) array, rejecting non-binary input."""
    array = np.asarray(value)
    if array.ndim != ndim:
        raise ValueError(f"expected a {ndim}-dimensional array, got {array.ndim}")
    if not np.all((array == 0) | (array == 1)):
        raise ValueError("GF(2) arrays may contain only 0 and 1")
    return np.asarray(array, dtype=np.uint8).copy()
```

Copy this order exactly for Pauli input: inspect original shape and values before conversion to `uint8`. Do not copy `pauli_x`/`pauli_z`'s current cast-before-check behavior (`algebra.py:137-148`) into the importer.

**Validated-boundary analog:** `src/adversarial_errors/models.py:36-66`:

```python
def __post_init__(self) -> None:
    hx = binary_matrix(self.hx)
    hz = binary_matrix(self.hz)
    if hx.shape[1] == 0 or hx.shape[1] != hz.shape[1]:
        raise ValueError("CSS matrices must have the same positive width")
    if not css_commutes(hx, hz):
        raise ValueError("CSS X and Z checks do not commute")
    rank_x = gf2_rank(hx)
    rank_z = gf2_rank(hz)
    k = hx.shape[1] - rank_x - rank_z
    if k < 0:
        raise ValueError("invalid CSS ranks")
    logical_x, logical_z = css_logicals(hx, hz)
    if logical_x.shape != (k, hx.shape[1]) or logical_z.shape != (k, hx.shape[1]):
        raise ValueError("logical basis dimension does not match encoded dimension")
    hx.setflags(write=False)
    hz.setflags(write=False)
    logical_x.setflags(write=False)
    logical_z.setflags(write=False)
```

The adapter should convert CSS-compatible phase-free Pauli rows into `hx`/`hz`, then construct `CSSCode`; it must not duplicate commutation, rank, `k`, or logical-basis logic. Reject mixed X/Z rows and Y-containing rows clearly unless the audit explicitly chooses broader general-stabilizer semantics.

**Hash pattern:** preserve the current name-sensitive `matrix_hash` contract at `models.py:62-66` and, if CODE-01 requires name-independent identity, add a separate additive field with explicitly tested semantics:

```python
object.__setattr__(
    self,
    "matrix_hash",
    stable_array_hash(hx, hz, labels=("css-code-v1", self.name)),
)
```

Do not silently repurpose this field: it feeds pair hashes, run IDs, manifests, and replay equality.

### `src/adversarial_errors/pairs.py`

**Role/data flow:** immutable scientific evidence model; validated code + selection/channel parameters -> pair and proof record.

**Analog:** the current fail-closed proof construction at `src/adversarial_errors/pairs.py:124-141`:

```python
proof = {
    "same_syndrome": bool(np.array_equal(syndrome_first, syndrome_complement)),
    "pauli_syndrome_agrees": bool(np.array_equal(full_syndrome_first, full_syndrome_complement)),
    "difference_is_stabilizer": bool(np.array_equal(first ^ complement, stabilizer)),
    "stabilizer_in_declared_row_space": bool(
        np.array_equal((stabilizer != 0).astype(np.uint8), checks[row_index])
        or in_row_space((stabilizer != 0).astype(np.uint8), checks)
    ),
    "equal_weight": len(first_support) == len(complement_support),
    "disjoint_halves": not bool(set(first_support).intersection(complement_support)),
    "support_partition": set(first_support).union(complement_support) == set(support),
}
if not all(proof.values()):
    failed = [name for name, passed in proof.items() if not passed]
    raise AssertionError(f"adversarial pair proof failed: {failed}")
```

Extend the dataclass/return record rather than redesigning selection. Preserve exact keys and add explicit `first_weight`, `complement_weight`, tolerance, and channel model/rate evidence. Wrap/copy the proof mapping so a caller cannot mutate it after validation. Keep the existing frozen arrays and fail-closed `all(proof.values())` gate.

The posterior label must continue to be derived, never user supplied (`pairs.py:112-113,164-166`):

```python
prior_log_ratio = float((len(first_support) - len(complement_support)) * log_odds)
# ...
equal_posterior=abs(prior_log_ratio) <= tolerance,
```

### `src/adversarial_errors/experiments.py`

**Role/data flow:** strict config + orchestration service; TOML -> resolved campaign -> artifacts.

**Strict-config analog:** `src/adversarial_errors/experiments.py:34-75`:

```python
class ExperimentConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    error_rate: float = Field(default=0.05, gt=0.0, lt=1.0)
    iterations: int = Field(default=20, ge=1)
    window: int = Field(default=6, ge=1)

    @model_validator(mode="after")
    def validate_window_and_decoders(self) -> "ExperimentConfig":
        if self.window > self.iterations:
            raise ValueError("window cannot exceed iterations")
        if not self.decoders or len(set(self.decoders)) != len(self.decoders):
            raise ValueError("decoders must be a nonempty unique list")
        return self
```

Add a bounded positive tolerance field here only if the acceptance interpretation requires user configuration, pass it into `make_adversarial_pair`, and let Pydantic remain the sole TOML schema boundary.

**Single-or-batch parsing analog:** `experiments.py:88-93`:

```python
def load_campaign_config(path: str | Path) -> CampaignConfig:
    with Path(path).open("rb") as handle:
        raw = tomllib.load(handle)
    if "experiments" not in raw:
        raw = {"schema_version": 1, "experiments": [raw]}
    return CampaignConfig.model_validate(raw)
```

Config-only CLI validation should call this function and serialize its resolved `model_dump(mode="json")`; it must not run decoders or duplicate field checks.

**Manifest analog:** extend the stable, explicit projection at `experiments.py:194-209`:

```python
return {
    "pair_hash": pair.pair_hash,
    "sector": pair.sector,
    "stabilizer_index": pair.stabilizer_index,
    "first_support": list(pair.first_support),
    "complement_support": list(pair.complement_support),
    "prior_log_ratio": pair.prior_log_ratio,
    "equal_posterior": pair.equal_posterior,
    "proof": pair.proof,
}
```

Serialize immutable mappings as ordinary JSON dictionaries at this boundary. Add fields; do not rename existing keys or change run/replay identity casually.

### `src/adversarial_errors/cli.py`

**Role/data flow:** thin controller; argv -> service call -> stable JSON + exit status.

**Analog:** `src/adversarial_errors/cli.py:13-49` keeps parser definition and execution routing separate:

```python
validate = subcommands.add_parser("validate", help="validate built-in code artifacts")
validate.add_argument("--suite", action="store_true", required=True, help="validate the complete v1 code suite")

run = subcommands.add_parser("run", help="execute a TOML experiment campaign")
run.add_argument("--config", type=Path, required=True)
run.add_argument("--output", type=Path, required=True)
# ...
if arguments.command == "run":
    campaign = run_campaign(load_campaign_config(arguments.config), arguments.output)
    print(json.dumps({"campaign": str(arguments.output / "campaign.json"), "runs": campaign["runs"]}, indent=2))
    return 0
```

Implement `validate --config PATH` as a mutually exclusive alternative to `--suite`, dispatch it to `load_campaign_config`, and print JSON. Keep all scientific logic in models/services. Preserve `run`, `replay`, and positional `summarize` syntax.

### `src/adversarial_errors/__init__.py` and `README.md`

**Role/data flow:** public API and durable user contract.

`src/adversarial_errors/__init__.py:3-17` is an explicit import plus `__all__` list. Add the Pauli adapter there only if it is intended as a public import; do not expose internal conversion helpers.

Documentation must follow the existing three concrete surfaces:

- CLI command examples at `README.md:35-58`.
- TOML schema and exact field names at `README.md:69-94`.
- Executable public API example and Pauli encoding at `README.md:107-125`.

Describe whether canonical/content identity is name-independent and whether row-order equivalence is supported; do not leave “canonical” implicit.

### `pyproject.toml`

**Role/data flow:** test-runner configuration; repository layout -> collection/import behavior.

**Analog:** modify the existing pytest configuration only (`pyproject.toml:34-37`):

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-q"
pythonpath = ["src"]
```

The researched minimal behavior is equivalent to `PYTHONPATH=.:src`; express it through pytest's existing `pythonpath` option. Do not patch `.venv`, site-packages, or macOS file flags from repository code.

### `examples/phase1_binary.toml`

**Role/data flow:** deterministic acceptance config; TOML -> binary-only campaign.

**Analog:** `examples/baseline.toml:1-23`:

```toml
schema_version = 1

[[experiments]]
name = "surface-d3-x"
code = "surface"
distance = 3
sector = "x"
error_rate = 0.05
iterations = 20
window = 6
seed = 101
decoders = ["binary", "bp4"]
```

Copy the field order and explicit seeds, but use `decoders = ["binary"]` and include surface plus color only. Keep runtime small enough for an acceptance smoke flow. No new configuration dialect is needed.

### Unit and Acceptance Tests

**Array/algebra style:** `tests/test_algebra.py:12-32` uses tiny exact arrays and direct invariant assertions. Add explicit `pytest.raises(ValueError, match=...)` negative cases for out-of-range, negative, non-integral, wrong-dimensional, mixed-row, and noncommuting inputs rather than relying only on generated codes.

**Constructor/invariant style:** `tests/test_codes.py:19-45` parameterizes factory, expected `n`, `k`, weights, commutation, and logical shape. Reuse this compact parameterized style for CSS arrays and CSS-compatible Pauli inputs that must yield equivalent validated records.

**Pair style:** replace the weak-only `all(pair.proof.values())` evidence in `tests/test_pairs.py:8-15` with recomputation of syndrome equality, stabilizer difference, row-space membership, explicit weights, and the tolerance-derived label. Retain the across-suite `x`/`z` parameterization.

**Artifact style:** `tests/test_experiments.py:9-28` writes to `tmp_path`, reads the durable JSON/NPZ/CSV surfaces, and replays. Extend this test to prove tolerance/weight/proof fields round-trip; do not inspect only the in-memory dataclass.

**CLI fixture style:** `tests/test_cli.py:13-33` creates a minimal TOML file under `tmp_path`, calls the command, parses stdout JSON, and asserts filesystem outputs. Copy this for `validate --config` and `summarize`.

**Installed-console gap:** no exact existing test analog invokes the declared entry point. Add one focused `subprocess.run([sys.executable, "-m", "adversarial_errors", ...], check=False, capture_output=True, text=True)` or installed `adversarial-errors` smoke in a clean environment, asserting exit code and JSON. Keep environment-repair logic out of the test and production package.

**Composed acceptance test:** if `tests/test_phase1_acceptance.py` is created, organize it by requirement ID and delegate to public APIs. It should not duplicate the BP kernel or metric formulas. Prefer assertions that tie a requirement to its public observable record:

```python
def test_bina_02_fixed_cap_records_first_match() -> None: ...
def test_pair_04_manifest_carries_ratio_tolerance_and_label(tmp_path) -> None: ...
def test_expr_01_binary_campaign_validate_run_summarize(tmp_path) -> None: ...
```

## Shared Patterns

### Fail-Closed Scientific Validation

**Sources:** `algebra.py:14-21`, `models.py:36-50`, `pairs.py:124-141`  
**Apply to:** Pauli import, pair evidence, acceptance fixtures.

Validate original input values before narrowing; reject invalid shapes/commutation; recompute invariants; raise before decoding or interpreting traces.

### Immutable Authoritative Records

**Sources:** `models.py:51-66`, `pairs.py:148-168`, `bp.py` state/snapshot dataclasses  
**Apply to:** CSS arrays, pair arrays, proof metadata, any added identity field.

Copy inputs, make NumPy buffers read-only, and freeze or defensively copy nested mappings. A frozen dataclass alone does not freeze its dictionary values.

### Additive Public Contracts

**Sources:** `__init__.py:3-17`, `cli.py:13-30`, `README.md:35-125`  
**Apply to:** imports, CLI, hash/evidence fields, examples.

Add new names/fields/options. Do not rename commands, change existing JSON keys, or alter current `matrix_hash` semantics without an explicit acceptance decision and compatibility handling.

### Thin CLI, Strict Service Boundary

**Sources:** `cli.py:33-49`, `experiments.py:34-93`  
**Apply to:** `validate --config`, run, summarize.

Argparse handles syntax, Pydantic handles schema/constraints, experiment services handle work, and stdout is JSON. No matrix or decoder logic belongs in `cli.py`.

### Raw Trace Is Authoritative

**Sources:** `experiments.py:281-332`, `diagnostics.py`  
**Apply to:** DIAG-01/02 acceptance.

Keep posterior LLR traces primary and diagnostics pure post-processing. Do not add diagnostic computations inside BP updates. Persist a deviations matrix only if the acceptance decision requires direct storage rather than recomputation.

### Focused Then Full Verification

**Apply to:** every gap-closure task.

Run the closest focused tests after each edit, then default `uv run pytest` as the later-phase regression guard, then one clean-environment console smoke. The local hidden `.pth` condition is an environment issue, not a reason to add startup mutation to the package.

## No Exact Analog Found

| Capability | Nearest Local Patterns | Planner Guidance |
|---|---|---|
| Phase-free Pauli matrix -> validated `CSSCode` importer | `binary_matrix`, `css_pauli_checks`, `CSSCode.__post_init__` | Compose these patterns; do not use `prepare_pauli_graph` as a code importer. |
| One test mapping all twelve Phase 1 IDs | Focused code/pair/BP/diagnostic/experiment/CLI tests | Create `test_phase1_acceptance.py` only if traceability cannot be expressed as an evidence matrix citing existing tests. |
| Installed console subprocess test | `tests/test_cli.py` in-process JSON assertions; project script entry in `pyproject.toml:28-29` | Add one smoke test; avoid coupling it to the damaged local editable environment. |

## Metadata

**Analog search scope:** tracked `src/adversarial_errors/`, `tests/`, `examples/`, `README.md`, and `pyproject.toml`  
**Primary analog files read:** `algebra.py`, `models.py`, `pairs.py`, `experiments.py`, `cli.py`, `__init__.py`, five Phase 1 test files, `baseline.toml`, `README.md`, `pyproject.toml`  
**Pattern extraction date:** 2026-10-14

