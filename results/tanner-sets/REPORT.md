# Trapping and absorbing sets in code-capacity QLDPC decoding

BB72 and gross each have elementary (3,3) absorbing sets. On every sampled (3,3) error, both decoders satisfied the syndrome in three sweeps. All four BB72 samples decoded to the wrong logical class, while all four gross samples were recovered exactly. The sampled half-stabilizer errors more often kept either decoder from reaching the target syndrome.

## What the literature establishes

Raveendran and Vasić define quantum trapping sets through syndrome-decoder behavior. Their symmetric stabilizers have zero syndrome and admit a partition into an even number of isomorphic induced pieces with the same odd-check neighborhood. Morris, Pllaha, and Kelley distinguish the trapping support from the error subset that induces failure. They give conditions under which absorbing structures cause failure for syndrome Gallager-B, including isolated zero-syndrome structures with two absorbing parts. We test the structural predicates and measure behavior under sum-product in the original code graph. [Raveendran and Vasić, 2021](https://doi.org/10.22331/q-2021-10-14-562) · [Morris, Pllaha, and Kelley, 2026](https://doi.org/10.3934/amc.2026023) · [Absorbing-set full text](https://arxiv.org/html/2307.14532)

For a support `A` in a CSS sector, a check has induced degree equal to its number of neighbors in `A`. The pair (a,b) gives the support size and number of odd induced checks. Each variable in an absorbing set must have strictly more even than odd neighbors. A fully absorbing set also meets the strict inequality at every outside variable. An elementary support has induced check degrees at most two. For a pure X error the graph is `H_Z`. For pure Z it is `H_X`. BP4 receives the original full Pauli syndrome and the same physical error. Its outcome is indexed by the CSS structure that supplied the error.

## Exact bounded catalogue

The X and Z sectors have the same totals below. Individual coordinates and ordered graph identities are in the result files. Connected enumeration covers every nonempty support through size four, including zero-syndrome supports. The split counts are unordered partitions of supplied generator rows, with a partition counted once for each row supplying it.

| Code | Connected supports through size 4 | Positive-`b` absorbing | Zero-`b` absorbing | Fully absorbing | Symmetric two-half splits / all |
|---|---:|---|---:|---:|---:|
| Toric d=3 | 924 | 0 | 15 | 15 | 27 / 27 |
| Color d=3 | 82 | 3 of (2,1), 3 of (3,1) | 14 | 14 | 0 / 9 |
| BB72 | 80,928 | 72 of (3,3), 1,944 of (4,4) | 0 | 1,152 | 360 / 360 |
| Gross BB144 | 168,336 | 144 of (3,3), 1,728 of (4,4) | 0 | 1,080 | 720 / 720 |

- Independently counting six-cycles gave 72 and 144 per BB sector. Both Tanner graphs are column-weight three and have no four-cycles, so each six-cycle yields an elementary (3,3) support. [Abiad and Castriota, 2026 preprint](https://arxiv.org/html/2607.13666v1#S4.SS4)
- Toric d=3 has six weight-three zero-syndrome absorbing logical operators and nine weight-four absorbing stabilizers per sector. Color d=3 has seven of each. A zero correction passes the syndrome for both classes and fails logically for the logical operators.
- Every balanced generator split had identical odd-check IDs in its two halves. Color d=3 was the only code with an absorbing generator half, with three unique overlaps per sector. No split had two absorbing parts or an isolated union in these four codes. The symmetric column tests the two-piece case for balanced splits of the supplied generators.
- The four result files give connected counts for all structural strata, the coordinates of every absorbing support through size four, and all balanced generator partitions. [Toric](surface.json) · [Color](color.json) · [BB72](bb72.json) · [Gross](bb144.json)

### Why the BB72 and gross triples behaved differently

An exhaustive search of all errors of weight at most three found that the 72 BB72 motifs per sector share 24 syndromes. Each syndrome has exactly three weight-three candidates, with disjoint supports and distinct logical labels. The 144 gross motifs per sector have 144 distinct syndromes, each with just one candidate at weight at most three. The other sector has no nonzero zero-syndrome word through weight three in either code, so these counts also hold for full Pauli errors. [Competitor catalogue](three-three.json)

For each BB72 syndrome, the translations that fix it form an order-three group that cyclically permutes its three candidate classes. If a correction invariant under that group belonged to one candidate's logical class, applying the translations would put it in all three distinct classes. For the sampled BB72 triples, both decoders returned the invariant weight-nine union of all three candidates at the first syndrome hit and at the final sweep. All sampled gross triples had trivial syndrome-fixing translation symmetry and both decoders returned the input itself.

## Full-graph decoder experiments

The main panel used 20 flooding sweeps, zero damping, clip 50 and a uniform depolarizing prior `p=.06`. Binary SPA used the matching sector rate `2p/3=.04`. Two seeded representatives were taken per eligible stratum. The absorbing panel excluded supports already assigned to the generator-half population. Connected nonabsorbing controls were matched within sector by support size, syndrome weight, and sorted variable degrees when possible. The eight available pairs came from BB (4,4) strata. The panel covers 120 support records and 952 nonempty inducing subsets, including repeated subsets and equivalent physical representatives.

| Full input family | Supports | No syndrome hit, binary / BP4 | Final syndrome invalid, binary / BP4 | First valid correction is logical failure, binary / BP4 |
|---|---:|---:|---:|---:|
| Positive-`b` absorbing | 20 | 3 / 1 | 7 / 5 | 4 / 4 |
| Zero-`b` absorbing | 28 | 0 / 0 | 0 / 0 | 14 / 14 |
| Matched nonabsorbing | 8 | 1 / 1 | 1 / 1 | 3 / 4 |
| Generator half | 64 | 46 / 48 | 54 / 56 | 16 / 16 |

Within the eight matched pairs, binary SPA never reached the syndrome for three absorbing examples and one nonabsorbing control. BP4 missed one in each arm. At the first syndrome hit, three binary controls and four BP4 controls were in the wrong logical class, compared with zero matched absorbing examples. The small matched panel and unavailable matches for other strata limit comparative rate claims.

A localized witness here requires no syndrome match in any tested sweep and a residual-qubit union contained in the specified parent over the final eight sweeps. For a generator-half trigger that parent is the full stabilizer. For other triggers it is the candidate support. Residual qubits refer to the physical input XOR the current correction. The catalogue stores all nonempty subsets tested within each selected input support, the minimum triggering weight under this criterion, and the count of triggers at that weight. This minimum is relative to the tested subsets. The hard-decision period detects repeated hard words, while the CLI can reconstruct per-iteration marginals. 

- Eighteen binary and sixteen BP4 full generator-half inputs met the localized criterion. Toric d=3 supplies sixteen for each decoder, with minimum tested inducing weight two. Gross supplies two more for binary SPA, each at weight three. Of these localized full inputs, each decoder has eight period-two hard-decision traces.
- None of the positive-`b` absorbing candidates in this panel produced a localized witness under the declared criterion. Some spread outside their candidate and some satisfied the syndrome in a wrong logical class. Four sampled zero-`b` toric parents did have localized weight-two inducing subsets, even though the full zero-syndrome inputs immediately matched.
- A separate B1 lifted-product check used the published (3,3) support and both halves of the symmetric (6,0) stabilizer, with this implementation's recomputed physical syndromes and 12 sweeps at `p=.03`. The (3,3) input was recovered exactly by both decoders at sweep three. The two halves shared one nonzero syndrome and neither decoder hit it. The first six hard-decision weights alternated between six and zero. The residual support spread outside the stabilizer in the late window. [Bhattacharyya and Raina](https://arxiv.org/html/2501.08036v2#S3.SS1) · [B1 trajectories](b1-fixture.json)

## Operational stress-channel replay

The independent archive replay reconstructed 44,416 draws across 20 cells. It checked the exact physical-stream hash, the hard-index hash, and the syndrome ID on every saved row. An operational hard shot is one on which all policies in the original stress portfolio failed to return a syndrome-valid candidate. This criterion is evaluated by that archive's original decoder portfolio. The table reports the number of flagged shots whose X or Z projection has an entire positive absorbing connected component of size at most four.

| Fresh IID set | Draws | Hard shots | All draws with positive absorbing component | Hard shots with positive absorbing component |
|---|---:|---:|---:|---:|
| BB72, 6% | 16,384 | 8 | 80 | 0 |
| BB72, 10% | 4,096 | 20 | 71 | 0 |
| Gross, 6% | 16,384 | 13 | 141 | 2 |
| Gross, 10% | 4,096 | 199 | 70 | 8 |

Allowing a positive absorbing motif inside a larger error component raises coverage from 10 to 98 of the 240 fresh BB hard shots. These motifs occur in 1,547 of all 40,960 fresh draws. Generator halves cover 2 of the 240 hard shots as whole projections, 28 as exact components and 202 when allowing any contained half. These features can overlap within a draw and their presence alone does not identify a cause of failure.

The 3,072 primary IID test draws contained 50 hard shots, with positive absorbing components in one and generator-half components in 25. Planting pure generator halves produced 225 hard shots among 384 draws. All planted draws match the whole-projection half predicate by construction. These counts weight physical draws and preserve repeated syndromes. The archive includes counts by physical and syndrome weight, and first-syndrome-hit outcome categories for the primary policy rows. [Stress overlap data](stress-overlap.json) · [Original stress-channel study](../depol-stress/REPORT.md)

The results are bounded by the graph representation, support sizes, decoder settings and noise law above. The study makes no error-floor estimate. Circuit-level trap catalogues use detector checks and fault variables, which give a different population. [Pacenti, Raveendran, and Vasić, 2026 preprint](https://arxiv.org/abs/2608.11516)

## Replay

Run from the repository root with the project Python dependencies available.

```bash
PYTHONPATH=src python scripts/study_tanner_sets.py
PYTHONPATH=src python scripts/study_tanner_sets.py --code b1-fixture --p .03 --iterations 12 --tail 6
PYTHONPATH=src python scripts/tanner_small_syndromes.py
PYTHONPATH=src python scripts/tanner_stress_overlap.py
PYTHONPATH=.:src python -m pytest tests/test_tanner_sets.py tests/test_tanner_dynamics.py
```

Trajectories are keyed by decoder and packed full syndrome in each sector. For example, replay a BP4 trajectory from a BB72 archive to reconstruct the full posterior log-probability trace in I, X, Z, Y order.

```bash
trajectory=$(python -c 'import json; d=json.load(open("results/tanner-sets/bb72.json")); print(next(k for k in d["sectors"]["x"]["trajectories"] if k.startswith("bp4_spa/")))')
PYTHONPATH=src python scripts/study_tanner_sets.py --replay results/tanner-sets/bb72.json --sector x --trajectory "$trajectory"
```
