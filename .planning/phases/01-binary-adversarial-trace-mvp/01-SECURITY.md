---
phase: "01"
slug: "binary-adversarial-trace-mvp"
status: verified
threats_open: 0
asvs_level: 1
created: "2026-10-15"
---

# Phase 01 — Security

> Per-phase security contract: threat register, accepted risks, and audit trail.

---

## Trust Boundaries

| Boundary | Description | Data Crossing |
|----------|-------------|---------------|
| CLI/TOML input → strict campaign model | Locally supplied structured input enters experiment orchestration. | Campaign parameters and local paths |
| Python/array input → `CSSCode` | Caller-owned matrices enter scientific validation and identity computation. | Binary/Pauli check matrices |
| Source tree → installed console | Packaging metadata selects the executable package and entry point. | Python package and CLI configuration |
| Validated code/config → pair evidence | Computed arrays become immutable public scientific claims. | Stabilizer, syndrome, weight, and posterior evidence |
| Pair record → JSON manifest/replay | In-memory proof data becomes durable experiment provenance. | Pair identity and channel parameters |
| Raw LLR trace → diagnostics | Authoritative decoder output becomes derived scientific interpretation. | Iteration traces and summary metrics |

---

## Threat Register

| Threat ID | Category | Component | Severity | Disposition | Mitigation | Status |
|-----------|----------|-----------|----------|-------------|------------|--------|
| T-01-01 | Tampering | `phase_free_pauli_matrix` / `CSSCode.from_pauli_checks` | high | mitigate | Strict pre-cast dtype, shape, value, CSS-sector, commutation, rank, dimension, and logical checks; negative coverage in `tests/test_algebra.py`. | closed |
| T-01-02 | Tampering | `validate --config` | medium | mitigate | Strict Pydantic campaign loading with forbidden extra fields; invalid TOML/schema exits before execution. | closed |
| T-01-03 | Spoofing | Installed console acceptance | medium | mitigate | Isolated `uv` installation with inherited `PYTHONPATH` removed, verified by `tests/test_phase1_acceptance.py`. | closed |
| T-01-04 | Information Disclosure | CLI JSON/path output | low | accept | Single-user local CLI emits resolved non-secret configuration and user-selected local paths; no credential or network boundary exists. | closed |
| T-01-05 | Tampering | `AdversarialPair.proof` | high | mitigate | Proof mapping is copied and frozen only after fail-closed validation; mutation and serialization behavior are tested. | closed |
| T-01-06 | Spoofing | Equal-posterior label and pair manifest | high | mitigate | Manifest persists rate, tolerance, member weights, analytical ratio, and derived label; tests independently recompute the claim. | closed |
| T-01-07 | Repudiation | Requirement evidence matrix | medium | mitigate | `01-REQUIREMENT-EVIDENCE.md` records production symbols, exact test nodes, commands, and observed PASS results for all twelve requirements. | closed |
| T-01-08 | Tampering | Raw trace → diagnostics | medium | mitigate | Diagnostics remain post-decode and pure; authoritative traces are retained and fixed-cap results are regression-tested. | closed |
| T-01-09 | Denial of Service | Full trace retention | low | accept | Deterministic `max_trace_bytes` preflight bounds local allocation; Phase 1 does not weaken or bypass the limit. | closed |

*Status: open · closed · open — below high threshold (non-blocking)*

---

## Accepted Risks Log

| Risk ID | Threat Ref | Rationale | Accepted By | Date |
|---------|------------|-----------|-------------|------|
| AR-01-01 | T-01-04 | Local output is intentionally observable to the invoking user and contains no secrets or remote data. | Project owner via verification checkpoint | 2026-10-15 |
| AR-01-02 | T-01-09 | Trace memory is an intended research cost and is bounded before allocation by the configured deterministic budget. | Project owner via verification checkpoint | 2026-10-15 |

---

## Security Audit Trail

| Audit Date | Threats Total | Closed | Open | Run By |
|------------|---------------|--------|------|--------|
| 2026-10-15 | 9 | 9 | 0 | GSD secure-phase workflow |

---

## Sign-Off

- [x] All threats have a disposition (mitigate / accept / transfer)
- [x] Accepted risks documented in Accepted Risks Log
- [x] `threats_open: 0` confirmed
- [x] `status: verified` set in frontmatter

**Approval:** verified 2026-10-15
