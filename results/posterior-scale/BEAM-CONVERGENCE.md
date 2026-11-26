# Beam after the first valid correction

Beam with `num_results=1` returns the first syndrome-valid hard decision. Each masked BP segment also stops when its hard decision first matches the original syndrome. The paper allows a larger solution set and then chooses its minimum prior-weight correction. The experiment uses the canonical `survey_bp` code-capacity replay with a shared first-solution prefix. It separately tests the cost of continuing the immediate sibling, returning to the opposite root branch, resuming the opposite side of a depth-two split, and continuing the remaining frontier. [Beam decoder paper, Algorithm 3](https://arxiv.org/html/2512.07057v2)

The population experiment used **58,368 fresh shots** across 11 code instances. The independent surface and BB72 runs add **49,152 fresh shots**. The two posterior-annotated cohorts add 10,752 archived IID draws and 293 certified stress cases. The standard artifacts contain 12,165 trajectory records, with more per-sweep traces in the supplemental depth-two continuation file.

## How much the extra search buys

| Policy in the 58,368-shot mixture | Rescues | Regressions | Logical error-rate reduction | Extra edge work |
| --- | ---: | ---: | ---: | ---: |
| Immediate sibling, cap four | 45 | 2 | 0.074 pp | 0.59% |
| Opposite root, cap 16 | 76 | 6 | 0.120 pp | 2.24% |
| Frontier after depth two or three, cap 16 | 91 | 11 | 0.137 pp | 1.06% |
| Frontier at any split, cap 16 | 118 | 12 | 0.182 pp | 1.53% |
| Remaining frontier to the second result | 121 | 13 | 0.185 pp | 2.06% |

The 16-sweep frontier gives nearly all of the pooled uncapped gain. The tail cost depends on first-hit depth and code. For example, the active-shot 95th percentile is 15.9 additional sweep equivalents for the capped frontier and 31.8 for the uncapped frontier. The uncapped search found 3,329 distinct second physical corrections. Of those, 372 were lighter and 259 were both lighter and in another logical class.

First-hit depth changes where the search pays. Among 1,905 first hits at the root split, searching just the remainder of that round gave 11 rescues and zero regressions for 11.28% extra edge work in that stratum. Among 1,490 depth-two hits, the 16-sweep frontier gave 69 rescues and 11 regressions for 38.50% extra. Among 1,373 last-leaf hits, finishing the round gave 22 rescues and zero regressions for 14.47% extra. On those same last-leaf hits, continuing the intermediate branch gave 12 rescues and four regressions for 27.08% extra. Continuing the opposite root for 16 gave 26 rescues and one regression for 30.92% extra. These work percentages are conditional on the specified first-hit depth, and the population-wide percentages above use all shots.

## Results that survived further checks

**Surface `[[18,2,3]]`.** An exhaustive integration of all 262,144 X errors gave the table below. The policy searches for a second distinct correction after a first hit at depth two or three and allows 16 additional full-graph-equivalent sweeps. It changes 12 syndromes to a class with higher exact posterior at all three rates. A cap of eight produces zero improvement on this code. The independent seed gave 61 rescues and 30 regressions, with a gain at each of the three rates. Searching from the first root split as well spends more work and changes one syndrome to a class with lower posterior.

| X error rate | First-hit logical error rate | Depth-gated frontier logical error rate | Reduction (percentage points) | Extra edge updates |
| --- | ---: | ---: | ---: | ---: |
| 4% | 3.9347% | 3.8677% | 0.0670 | 1.34% |
| 6% | 8.9905% | 8.8450% | 0.1455 | 2.50% |
| 9% | 19.1656% | 18.9225% | 0.2431 | 3.98% |

Starting a split after unmasked BP already converged gave no logical gain on either the exhaustive Steane or surface instance. At 6%, an eight-sweep cap used 219.23% more edge updates on Steane and 96.22% more on surface. At a four-sweep cap, surface still used 77.45% more. Both caps sometimes found a second physical representative.

**BB72 `[[72,12,6]]`.** Starting after a depth-two or depth-three first hit, continue BP on the opposite root arm for at most 16 extra sweep equivalents. Across the independent seed the policy rescued 10 of 24,576 injected errors, with zero regressions and a 0.0407 percentage-point reduction. The rescue counts were 5, 3, and 2 at 4%, 6%, and 9%, respectively. The matching extra edge work was 0.475%, 0.174%, and 0.099%.

The previously analyzed BB72 case 14 demonstrates the mechanism. The immediate sibling takes 55 sweeps in its long replay and also returns weight five. The opposite root returns weight three after seven extra sweeps, using its saved five-sweep state. The lower-weight class is one of two exactly equally probable MAP classes. For that injection the continuation chooses the other tied class. [Exact BB72 sibling replay](BB72-BEAM-SIBLINGS.md)

**4D toric and HGP.** On 4D toric L=2, an immediate-sibling cap of four rescued 42 shots and regressed two across 6,144 draws. It reduced logical error rate by 0.651 pp for 2.09% extra edge work. The reductions at 4%, 6%, and 9% were 1.123, 0.488, and 0.342 pp. On the 486-qubit L=3 code, the 16-sweep depth-gated frontier gave four rescues and zero regressions in 3,072 shots for 2.24% extra work. That is too few discordant shots to establish transfer of the L=2 gain. On HGP225 the same depth-gated frontier gave 22 rescues and zero regressions, a 0.358 pp gain for 2.08% extra work. Its rescues were concentrated at 4% and 6%, with no changes at 9%.

In the mixed fresh sample, the listed continuations caused no logical changes on Steane, BB108, gross, A5, B1, or LP Tanner. B1 did produce 388 first hits at a split, and LP Tanner produced 12. B1 and LP Tanner had many shots with no first valid correction at the higher noise rates. Post-hit policies leave those shots unchanged.

## The posterior cost of choosing a lighter representative

On the periodic surface code at 6%, syndrome `f701` yields weight 10 on the first valid branch and weight 7 on a later branch. The second vector is about 3,845 times as probable given the syndrome, while its logical class carries about one fifth of the first vector's class mass. The latter contains six weight-four representatives that neither path returned.

| Object | Given the original syndrome | Given the second branch (`E₀=0, E₁=1`) |
| --- | ---: | ---: |
| Weight-10 physical correction | 0.000000618% | 0% |
| Weight-10 correction's class | 56.38% | 66.04% |
| Weight-7 physical correction | 0.002375% | 0.016120% |
| Weight-7 correction's class | 11.81% | 4.22% |

The second branch retains 14.74% of the syndrome mass. Its pins exclude the first vector while preserving other representatives of that class. Its physical odds and class odds therefore tell different stories even inside the branch. In this case the depth-gated rule stops with the first correction because that hit occurs at the root split.

## What the tied-pair trajectories establish

Among 153 archived exact-tie shots whose first correction appeared after a split, the winning path retained one witness in 104, both in 25, and neither in 24. In the constructed bank it kept one in 134 of 146 split hits, both in seven, and neither in five. Pins often broke a physical tie by excluding one witness. On the 24 archived root-split ties for which both witnesses survived, the median absolute factorized BP log odds was 4.63, while the exact physical log odds remained zero. This is an example of BP polarizing its marginal beliefs even when the branch leaves the exact pair tied.

The depth-gated frontier changed two archived certified-tie outcomes in the favorable direction, three bounded-positive outcomes in the favorable direction, and seven unresolved outcomes in the favorable direction with four regressions. Among the 293 constructed ties, it found 64 second corrections, only one strictly lighter, and that change regressed. These counts distinguish finding another representative from improving logical decoding. The observed improvement extends across multiple gap strata.

## Study design and evidence

All fresh comparisons use code-capacity X-only IID draws at 4%, 6%, and 9%. The shared controller uses flooding min-sum, ten initial sweeps, five per new branch, beam width two, and up to three levels of branching. The main study follows the canonical replay's early return from successful unmasked BP. A second solution replaces the first only on a strict decrease in Hamming weight. Equal weights retain the incumbent. The eight- and 16-sweep budgets cap additional check-to-variable updates at the corresponding number of unmasked-sweep equivalents. Percentages refer to updates summed over all shots. The detailed tables also show work conditional on extra search running.

The archived IID witnesses attach a same-class physical posterior gap for the injected logical class. Their bounds remain attached to each shot. The separate exact-tie bank is a selected stress set. Exact hard conditioning preserves the ratio between two compatible physical witnesses that survive the pins. A witness outside the branch has zero conditional probability there. Terminal BP LLRs and per-sweep traces separately show the decoder's marginal beliefs, including cases where a true tie survives the pins. The signed sum of BP LLRs on the differing support is a factorized log-odds diagnostic. Complete affine weight histograms yield the normalized physical and class probabilities for the selected surface and BB72 examples.

The paired runs use the pinned survey revision `0ab0db56a0f4ee3e310241a71ec5b259fe1027f1`. The compiled replay delegates traversal to the canonical controller and was checked against the scalar version for candidates, convergence steps, accumulated LLRs, branch order, saved V2C messages, and work. Code setup now uses incremental elimination for deterministic logical quotient representatives. The algebra test compares the selected rows with the earlier rank-test construction, and archived label checks verify alignment on the experiment datasets.

- [Full comparison tables](BEAM-CONVERGENCE-TABLES.md)
- [Per-code, rate, depth and gap comparisons](/work/mg551/adversarial_errors/beam-convergence-261126/comparisons.csv)
- [Independent-seed comparisons](/work/mg551/adversarial_errors/beam-convergence-261126/holdout-summary/comparisons.csv)
- [Exhaustive surface and Steane population](/work/mg551/adversarial_errors/beam-convergence-261126/exact-small-population.csv)
- [Exact weight-versus-class example and LLR traces](/work/mg551/adversarial_errors/beam-convergence-261126/surface-weight-class-counterexample.json)
- [Exact branch probabilities for selected convergences](/work/mg551/adversarial_errors/beam-convergence-261126/exact-examples.jsonl)
- [Witness survival and factorized BP odds](/work/mg551/adversarial_errors/beam-convergence-261126/witness-paths.csv)
- [Supplementary depth-two continuation traces](/work/mg551/adversarial_errors/beam-convergence-261126/middle.jsonl.gz)
- [Work and logical gain plot](/work/mg551/adversarial_errors/beam-convergence-261126/work-vs-gain.pdf)
- [Experiment runner](../../scripts/study_beam_convergence.py) and [analysis runner](../../scripts/summarize_beam_convergence.py)
