---
phase: 17
status: passed
score: 3/3
implementation_commit: 43a7f20
---

# Phase 17 verification

| Requirement | Result | Evidence |
|---|---|---|
| TAN-01 | Passed | Independent dense-incidence enumeration agreed on connected profile counts through four variables, in both CSS sectors of all four codes. The BB72 and gross six-cycle counts independently reproduced the elementary (3,3) totals. Split fixtures verify the actual odd check IDs and two-piece isomorphism conditions. |
| TAN-02 | Passed | An independent pass rebuilt the physical syndrome and check residuals for 21,456 archived sweeps, verified 1,946 first-hit and final outcome records via GF(2) row-space membership, and replayed 18 representative marginal traces. Toric and color result records reproduced in full. The BB competitor enumeration and torus translation checks confirmed all candidate counts and the archived first-hit and final corrections on sampled triples. |
| TAN-03 | Passed | Replayed 44,416 physical draws in 20 archived cells. Ordered code, draw and hard-index digests agreed. Every available archived row matched its syndrome ID, and per-weight totals reproduced cell counts. Whole-support and component absorbing hits were checked against containment. |

The full test suite passed 151 tests with the project development dependencies and the sibling `survey_bp` checkout on the Python path. The GSD code review found two issues, both closed and covered by test or replay evidence. The study runs in single-phase autonomous mode. Its conclusions apply to the bounded code-capacity experiments in the [report](../../../results/tanner-sets/REPORT.md).

## Evidence

- [Spike](../../spikes/005-qldpc-tanner-sets/README.md)
- [Code review](17-REVIEW.md)
- [Exact competitor enumeration](../../../results/tanner-sets/three-three.json)
- [Operational stress replay](../../../results/tanner-sets/stress-overlap.json)
