---
phase: 01-binary-adversarial-trace-mvp
reviewed: 2026-10-15T01:23:34Z
depth: standard
files_reviewed: 12
files_reviewed_list:
  - README.md
  - examples/phase1_binary.toml
  - pyproject.toml
  - src/adversarial_errors/algebra.py
  - src/adversarial_errors/cli.py
  - src/adversarial_errors/experiments.py
  - src/adversarial_errors/models.py
  - src/adversarial_errors/pairs.py
  - tests/test_algebra.py
  - tests/test_experiments.py
  - tests/test_pairs.py
  - tests/test_phase1_acceptance.py
findings:
  critical: 7
  warning: 2
  info: 0
  total: 9
status: issues_found
---

# Phase 01: Code Review Report

**Reviewed:** 2026-10-15T01:23:34Z
**Depth:** standard
**Files Reviewed:** 12
**Status:** issues_found

## Summary

The scoped implementation and tests were reviewed in full. The 43 scoped tests pass, but focused adversarial probes reproduced seven correctness or data-integrity failures. The most consequential defects are that replay can certify corrupted artifacts and overwrite its own source evidence, structural pair identity changes with selection provenance, invalid Pauli inputs can be silently narrowed, and Git provenance can identify an unrelated repository. Two additional mutability defects weaken the validated-model boundary.

## Narrative Findings (AI reviewer)

## Critical Issues

### CR-01: Invalid Pauli values are silently narrowed before validation

**Classification:** BLOCKER
**File:** `/Users/mert/Documents/ChatGPT/adversarial_errors/src/adversarial_errors/algebra.py:149-169`
**Issue:** `pauli_x`, `pauli_z`, and `pauli_syndrome` cast inputs to `uint8` before validating the Pauli alphabet. Values such as integer `256` wrap to `0`, and floats such as `1.9` truncate to `1`, so malformed external matrices can produce a plausible but scientifically incorrect syndrome instead of being rejected. This bypasses the original-value validation implemented by `phase_free_pauli_matrix` and violates the documented external-input contract.
**Fix:** Validate dtype, dimensionality, and the original numeric range before any narrowing conversion. Generalize the existing validator to vectors as well as matrices, then use it at the syndrome boundary:

```python
def phase_free_pauli_array(value: object, *, ndim: int) -> NDArray[np.uint8]:
    array = np.asarray(value)
    if array.ndim != ndim or not np.issubdtype(array.dtype, np.integer):
        raise ValueError("phase-free Pauli arrays require the expected shape and an integer dtype")
    if np.any(array < 0) or np.any(array > 3):
        raise ValueError("Pauli values must use I=0, X=1, Z=2, Y=3")
    return np.asarray(array, dtype=np.uint8).copy()

def pauli_syndrome(checks: object, error: object) -> BinaryArray:
    h = phase_free_pauli_array(checks, ndim=2)
    e = phase_free_pauli_array(error, ndim=1)
    if h.shape[1] != e.shape[0]:
        raise ValueError("invalid Pauli check/error shapes")
    return np.asarray((pauli_x(h) @ pauli_z(e) + pauli_z(h) @ pauli_x(e)) & 1, dtype=np.uint8)
```

### CR-02: The documented structural pair hash includes non-structural provenance

**Classification:** BLOCKER
**File:** `/Users/mert/Documents/ChatGPT/adversarial_errors/src/adversarial_errors/pairs.py:152-157`
**Issue:** `pair_hash` hashes `selection`, `seed`, and `chosen_index` in addition to the actual arrays. Two calls that construct byte-for-byte identical stabilizer, first, and complement arrays therefore receive different identities when one uses `deterministic` selection and the other uses `exhaustive`, or when an irrelevant seed changes. A focused probe confirmed identical arrays with unequal hashes. This contradicts the README's explicit description of `pair_hash` as structural and can split identical scientific inputs across run/replay identities.
**Fix:** Hash only structural identity and keep selection provenance as separate manifest fields:

```python
pair_hash = stable_array_hash(
    stabilizer,
    first,
    complement,
    labels=("adversarial-pair-v1", code.matrix_hash, sector),
)
```

Add a regression test asserting equal hashes for equal arrays selected through different modes and seeds.

### CR-03: Replay reports success when hashed source artifacts are corrupted or missing

**Classification:** BLOCKER
**File:** `/Users/mert/Documents/ChatGPT/adversarial_errors/src/adversarial_errors/experiments.py:548-568`
**Issue:** `replay_manifest` loads and compares only `traces.npz` plus selected in-memory manifest fields. It never verifies the source manifest's `artifacts` hashes and never compares regenerated `summary.csv` or figures. Corrupting `summary.csv` and then replaying produced `{'trace_equal': True, 'discrete_equal': True, 'passed': True}`. The command therefore certifies a damaged run as exactly replayed even though the manifest already contains the hashes needed to detect it.
**Fix:** Before running, require every declared source artifact to exist and match its recorded SHA-256. After regeneration, compare all corresponding artifact hashes (or expose explicit per-artifact equality fields) and include that result in `passed`:

```python
source_dir = source_manifest_path.resolve().parent
source_artifacts_valid = all(
    (source_dir / name).is_file() and _sha256(source_dir / name) == digest
    for name, digest in source["artifacts"].items()
)
replayed_artifacts_equal = all(
    _sha256(Path(output_dir) / name) == digest
    for name, digest in source["artifacts"].items()
)
passed = source_artifacts_valid and trace_equal and discrete_equal and replayed_artifacts_equal
```

### CR-04: Replay can overwrite the evidence it is supposed to verify

**Classification:** BLOCKER
**File:** `/Users/mert/Documents/ChatGPT/adversarial_errors/src/adversarial_errors/experiments.py:548-568`
**Issue:** The replay command does not reject an output directory equal to the source manifest directory. It loads the original trace into memory and then calls `run_experiment`, which overwrites `traces.npz`, `summary.csv`, both figures, and `manifest.json` before the comparison finishes. A mistaken `--output` can thus destroy the original evidence and make later audit impossible.
**Fix:** Resolve both paths before any write and reject the collision, or render into a temporary sibling directory and atomically promote it only after verification:

```python
source_dir = source_manifest_path.resolve().parent
destination = Path(output_dir).resolve()
if destination == source_dir:
    raise ValueError("replay output must differ from the source run directory")
```

### CR-05: Git provenance is taken from the caller's working directory

**Classification:** BLOCKER
**File:** `/Users/mert/Documents/ChatGPT/adversarial_errors/src/adversarial_errors/experiments.py:109-128`
**Issue:** Every Git command runs without `cwd`, so provenance describes whatever repository the user happened to launch the CLI from rather than the source that produced `adversarial_errors`. Running outside a repository records all fields as `None`; running from an unrelated repository records that unrelated commit and dirty state as if it were the experiment implementation. The installed-console acceptance test deliberately launches from a temporary directory but never asserts provenance, so this false or missing identity is currently undetected.
**Fix:** Never interrogate the process working directory. Run Git against a resolved package/source root when available and embed build commit/source metadata for installed distributions; otherwise record an explicit unavailable reason rather than an unrelated repository:

```python
completed = subprocess.run(
    ["git", *args],
    cwd=resolved_package_source_root,
    check=True,
    capture_output=True,
    text=True,
    timeout=5,
)
```

### CR-06: Schema handling accepts unknown versions and mishandles standalone versioned configs

**Classification:** BLOCKER
**File:** `/Users/mert/Documents/ChatGPT/adversarial_errors/src/adversarial_errors/experiments.py:66-94`
**Issue:** `CampaignConfig.schema_version` accepts any integer, so a version such as `999` is silently parsed with v1 semantics. The campaign then preserves `999` while each run manifest is hardcoded to schema version `1`, creating internally inconsistent artifacts. In addition, the standalone-config fallback wraps the entire raw object as an experiment; if that otherwise valid single-run file includes top-level `schema_version = 1`, the field becomes an extra forbidden `ExperimentConfig` key. Both behaviors defeat schema-version compatibility checks.
**Fix:** Restrict the supported schema and separate the top-level version before wrapping a standalone experiment:

```python
class CampaignConfig(BaseModel):
    schema_version: Literal[1] = 1
    experiments: tuple[ExperimentConfig, ...]

if "experiments" not in raw:
    standalone = dict(raw)
    schema_version = standalone.pop("schema_version", 1)
    raw = {"schema_version": schema_version, "experiments": [standalone]}
```

Add tests for rejection of unknown versions and acceptance of a versioned standalone run.

### CR-07: Invalid sectors silently become Z-sector experiments

**Classification:** BLOCKER
**File:** `/Users/mert/Documents/ChatGPT/adversarial_errors/src/adversarial_errors/pairs.py:55-109`
**Issue:** The public pair APIs rely on a `Literal` annotation but do not validate it at runtime. Any value other than exactly `"x"` follows the `else` branches and is processed as Z, while the returned `AdversarialPair.sector` retains the invalid string. A probe with `sector="invalid"` produced a Z-valued stabilizer labeled with the invalid sector. That can create a manifest whose declared sector disagrees with the constructed error.
**Fix:** Validate at the public boundary and make subsequent branching exhaustive:

```python
if sector not in ("x", "z"):
    raise ValueError("sector must be 'x' or 'z'")
checks = code.hx if sector == "x" else code.hz
```

Apply the same validation to `eligible_stabilizers`, since it is independently public.

## Warnings

### WR-01: Validated configuration objects can be mutated into invalid states

**Classification:** WARNING
**File:** `/Users/mert/Documents/ChatGPT/adversarial_errors/src/adversarial_errors/experiments.py:34-76`
**Issue:** `ExperimentConfig` and `CampaignConfig` validate only at construction. Pydantic assignment validation is disabled and the models are mutable, so callers can set `window > iterations`, replace `decoders` with an empty tuple, or alter `schema_version` after validation. `run_experiment` trusts the instance and may then fail after creating partial artifacts; for example, empty decoders reach `_write_summary(rows[0])` with no rows.
**Fix:** Make resolved configs immutable with `ConfigDict(extra="forbid", frozen=True)`, or enable `validate_assignment=True` and re-run model-level validators on assignment. Also validate at the orchestration boundary if subclasses or deserialized instances are accepted.

### WR-02: Frozen code models expose mutable metadata

**Classification:** WARNING
**File:** `/Users/mert/Documents/ChatGPT/adversarial_errors/src/adversarial_errors/models.py:23-30`
**Issue:** `CSSCode` is frozen and its numerical arrays are explicitly read-only, but `metadata` remains a caller-owned mutable dictionary for direct construction. Mutating that dictionary after validation changes later `validation_record()` and manifest contents without creating a new code object, undermining the otherwise immutable code identity model. `from_pauli_checks` only shallow-copies metadata, so nested values remain shared there as well.
**Fix:** Deep-copy and recursively freeze metadata in `__post_init__` (or store an immutable JSON-normalized representation), and return a deep copy from `validation_record()` so nested state cannot be mutated through either direction.

---

_Reviewed: 2026-10-15T01:23:34Z_
_Reviewer: the agent (gsd-code-reviewer)_
_Depth: standard_
