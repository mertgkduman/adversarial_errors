---
spike: "005"
idea: qldpc-tanner-sets
name: qldpc-tanner-sets
type: standard
validates: "Given the existing CSS checks and BP kernels, when we enumerate and decode small Tanner supports, then we can identify a bounded research scope and distinguish structure, degeneracy, and decoder failure."
verdict: VALIDATED
related: []
tags: [qldpc, tanner-graphs, absorbing-sets, trapping-sets]
---

# Spike 005 · QLDPC Tanner sets

## Research

Raveendran and Vasić define quantum trapping sets using syndrome-decoder behavior and identify symmetric stabilizers through an even partition into isomorphic induced pieces with equal odd check neighborhoods. Morris, Pllaha, and Kelley define absorbing sets by a strict local majority of even induced checks and distinguish a trapping support from the error subset that induces failure. Their sufficient Gallager-B results motivate a separate structural label for absorbing partitions. [Quantum (2021)](https://doi.org/10.22331/q-2021-10-14-562) · [Advances in Mathematics of Communications (2026)](https://doi.org/10.3934/amc.2026023) · [Full text](https://arxiv.org/html/2307.14532)

The general exact search expands connected supports through their Tanner neighbors. Its counts can be checked by brute force on small matrices. A degree-three triangle count is a useful independent oracle when the incidence condition holds. A decoder-first search would miss successfully decoded absorbing sets and would condition on the outcome of interest. Recent detector-model work studies a different graph whose variables are circuit faults. [Abiad and Castriota (2026 preprint)](https://arxiv.org/abs/2607.13666) · [Pacenti et al. (2026 preprint)](https://arxiv.org/abs/2608.11516)

## Run

```sh
PYTHONPATH=src python .planning/spikes/005-qldpc-tanner-sets/probe.py
```

## Results and investigation trail

- An independent combination search agreed with every connected layer through size four on toric d=3 and color d=3.
- BB72 has 74,340 connected size-four X-error supports, and gross has 155,160. Their size-three layers contain 72 and 144 absorbing sets with three odd checks, respectively. The toric d=3 sector has absorbing supports only with zero odd checks through this bound. The cap keeps exact search feasible across the original four codes and exposes materially different populations.
- Enumerating each even-weight generator split separately yielded 54, 15, 720, and 1,440 unique X-error halves. Odd-check identities agreed between each half and its complement. BB halves can have nine odd checks at weight three, outside the classical-like positive absorbing classes found here.
- In the eight-sweep pilot, selected positive absorbing supports were corrected while selected half-stabilizer supports left an invalid syndrome in three families. The pilot establishes independent labels and is too small to compare failure rates. The archived BB72 stress stream is available for a separate natural-error analysis. [Probe observations](observations.txt)

## Build scope

Cover the original four code instances in both CSS sectors. Enumerate connected supports through size four and all balanced splits of the supplied even-weight generator rows. Record elementary and fully absorbing flags, actual odd checks, pair symmetry, and absorbing partitions. Test a reproducible panel on full-graph binary SPA and BP4, with exact enumeration of nonempty inducing subsets of selected supports, size/syndrome-matched controls, and explicit finite-horizon labels. Join the catalogue to existing depolarizing draws, keeping natural and planted cohorts separate. Use archive identity and an independently replayed draw denominator. Report sparse strata, zero-syndrome phenomena, and where the two constructions overlap.
