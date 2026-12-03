---
phase: 17
status: clean
---

# Phase 17 code review

The initial review found that generator-half localization used the inducing half as its boundary and that archived hard decisions lacked a direct posterior replay entry point. The campaign now localizes against the full stabilizer union, with a period-two regression test. The replay reconstructs binary posterior LLRs or BP4 Pauli log probabilities and checks the archived code, graph, configuration, hard decisions and residual checks.

The follow-up review checked the fixes, mask containment, and exact small-syndrome enumeration. All 13 focused Tanner tests passed with no open findings.
