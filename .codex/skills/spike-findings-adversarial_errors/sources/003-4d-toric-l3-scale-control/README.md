---
spike: 003
idea: diagnostic-beam-transfer
name: 4d-toric-l3-scale-control
type: standard
validates: "Given the strong 4D-toric L=2 message-sign result, when the same selector is tested on every non-complementary half of every weight-six L=3 stabilizer, then a family effect can be distinguished from a small-lattice artifact."
verdict: INVALIDATED
related: [001, 002a, 002b]
tags: [toric, scaling, beam, exhaustive]
---

# Spike 003: 4D-toric L=3 Scale Control

## What This Validates

Test whether the message-sign branch-selector advantage observed for 4D toric L=2 survives at L=3 on the project's defining adversarial ensemble: exact half-stabilizer errors.

The L=3 code has 486 qubits, 324 X generators, and 324 Z generators. Every generator has weight six, so each has ten non-complementary half/complement pairs. The spike exhausts all 6,480 pairs across both CSS sectors and compares signed LLR accumulation, message sign changes, and the replay-promising rewinding score on identical errors.

## Research

| Approach | Pros | Cons | Status |
|---|---|---|---|
| Sparse random errors by weight | Broad channel challenge | Almost all tested L=3 errors exit at the BP root and never test selector transfer | Rejected |
| IID errors at a fixed rate | Gives a channel rate | Too inefficient for a scale-control mechanism test | Deferred to Spike 004 |
| Exhaustive half-stabilizer pairs | Complete, symmetry-controlled, directly tied to the research question | Not an IID performance estimate | Chosen |

## How to Run

```bash
PYTHONPATH=.:src .venv/bin/python .planning/spikes/003-4d-toric-l3-scale-control/run.py
PYTHONPATH=.:src .venv/bin/python .planning/spikes/003-4d-toric-l3-scale-control/run_double.py
PYTHONPATH=.:src .venv/bin/python .planning/spikes/003-4d-toric-l3-scale-control/verify.py
```

## What to Expect

`runs.csv.gz` contains every sector, generator, canonical half, selector, terminal path, and logical result. `summary.csv` reports the pure-half aggregate. `double_runs.csv.gz` and `double_summary.csv` contain the four-fold-degenerate two-stabilizer challenge. The interactive views are `index.html` and `double.html`.

## Observability

`events.json` records sector starts, progress every 25 generators, sector completions, runtime, and any exception.

## Investigation Trail

- A benchmark on random weights 3, 5, 7, and 9 produced zero branch events; those samples cannot distinguish branch selectors.
- A direct half-stabilizer benchmark activated the branch mechanism, motivating the exhaustive symmetry-controlled ensemble.
- All 6,480 pure halves were corrected by all three policies despite 3,888 alternative-policy path changes. This was informative but non-discriminating, so the spike added a minimal controlled difficulty increase rather than switching to an unrelated noise model.
- The extension samples 1,024 deterministic pairs per sector. Each weight-six error is the union of halves of two disjoint stabilizers; all four half/complement combinations retain equal weight and syndrome.

## Results

**Verdict: INVALIDATED.** The specific hypothesis that the L=2 message-sign advantage is a scale-stable 4D-toric family rule does not survive the L=3 control. The degeneracy mechanism scales, but the winning selector changes.

### Pure half-stabilizer ensemble

| Sector | Pairs | Active searches | Alternative path differences | Logical failures, every policy |
|---|---:|---:|---:|---:|
| X | 3,240 | 3,240 | 1,944 | 0 |
| Z | 3,240 | 3,240 | 1,944 | 0 |

Every pure half required one branch and decoded successfully. The selector often chose a different qubit, but one branch was enough for every policy. This is another direct demonstration that branch disagreement is not outcome evidence.

### Double-half challenge

| Sector | Policy | Cases | Failures | Rescues | Regressions | Net | Exact paired p |
|---|---|---:|---:|---:|---:|---:|---:|
| X | Signed LLR | 1,024 | 69 | — | — | — | — |
| X | Message sign | 1,024 | 66 | 33 | 30 | +3 | 0.8013 |
| X | Rewinding | 1,024 | 50 | 43 | 24 | +19 | 0.0271 |
| Z | Signed LLR | 1,024 | 60 | — | — | — | — |
| Z | Message sign | 1,024 | 56 | 30 | 26 | +4 | 0.6889 |
| Z | Rewinding | 1,024 | 42 | 37 | 19 | +18 | 0.0222 |

Combined across sectors, message sign changes give 63 rescues and 56 regressions, only +7 net with exact paired p=0.5825. Rewinding gives 80 rescues and 43 regressions, +37 net with p=0.00108. Rewinding also evaluates fewer branches on average than signed LLR in both sectors.

The conclusion is sharper than “larger codes are harder”: the message-sign policy still changes hundreds of paths, but its rescue/regression balance becomes nearly symmetric. Rewinding's additional unsatisfied-check participation and reliability normalization are the components that transfer on the L=3 double-degeneracy ensemble.
