# Phase 1: Binary Adversarial Trace MVP - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-10-14
**Phase:** 1-Binary Adversarial Trace MVP
**Areas discussed:** Existing implementation contract

---

## Existing implementation contract

### Compatibility boundary

| Option | Description | Selected |
|--------|-------------|----------|
| Documented contracts | Preserve `README.md`, CLI help, examples, and public imports; internal cleanup remains possible. | ✓ |
| Everything currently callable | Treat all existing functions, schemas, and artifacts as stable. | |
| Behavior only | Preserve scientific results while permitting public API and artifact-schema changes. | |

**User's choice:** Documented contracts.
**Notes:** Treat the implementation as mostly valid and check for errors rather than redesigning it.

### Audit depth

| Option | Description | Selected |
|--------|-------------|----------|
| Requirements audit + targeted checks | Map requirements to existing evidence and investigate only missing or erroneous areas. | ✓ |
| Fresh Phase 1 rerun | Recreate all surface/color binary experiments and artifacts. | |
| Full scientific revalidation | Repeat the broader spike campaigns before accepting Phase 1. | |

**User's choice:** Requirements audit plus targeted checks.
**Notes:** Existing evidence is acceptable unless the audit reveals a gap or error.

### Later-phase features

| Option | Description | Selected |
|--------|-------------|----------|
| Preserve with regression checks | Keep later-phase features out of formal Phase 1 acceptance while ensuring fixes do not break them. | ✓ |
| Ignore outside scope | Test only the Phase 1 binary surface/color path. | |
| Pull into Phase 1 | Audit the broader implemented toolkit now. | |

**User's choice:** Preserve with regression checks.
**Notes:** BP4, BB codes, campaign/replay, and beam tooling do not expand the Phase 1 boundary.

### Completion rule

| Option | Description | Selected |
|--------|-------------|----------|
| Accept existing implementation | Create only minimal verification or gap-closure work if the audit already passes. | ✓ |
| Execute all three planned slices | Rework the implementation through the roadmap's original structure. | |
| Pause for review | Require another decision even if the evidence is adequate. | |

**User's choice:** Accept the existing implementation.
**Notes:** Do not manufacture work to satisfy the original three-plan estimate.

---

## The agent's Discretion

- Audit sequencing, evidence-matrix structure, and exact targeted test commands.
- Consolidation of the provisional plan breakdown when requirement coverage remains explicit.

## Deferred Ideas

None.
