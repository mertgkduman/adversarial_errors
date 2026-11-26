# Why BB72 Beam returned a weight-five correction

This replays case 14 at 6% X-only noise with the pinned canonical controller. The root split on qubit 54. Its BP log-likelihood ratio was essentially zero, while the exact physical posterior gave `E54=1` only **0.612571%** of the syndrome mass.

## Why Beam stopped where it did

Both root branches ran for five sweeps without matching the syndrome. Beam ranked the `E54=1` branch first because its accumulated-LLR reliability score was **1,234.62**, versus **1,171.69** for `E54=0`. Its first child, `E54=1, E39=0`, found a valid weight-five correction in two sweeps. The default one-solution limit then stopped the whole search. The direct sibling under `E54=1` and both descendants of `E54=0` were unvisited in that run.

Raising the accepted-solution limit while keeping five sweeps per branch visited all six nonroot nodes. The original result was still the only valid candidate found at that budget.

## Letting the branches resolve

Each fixed subproblem was replayed from the same saved parent messages, with up to 100 sweeps. The table gives the first valid correction produced by BP. Complete integer counts independently verified the minimum physical weight and the number of minimum-weight solutions in each subproblem.

| Fixed branch | Physical mass given syndrome | Sweeps to first valid | Returned weight | Minimum-weight representatives |
| --- | ---: | ---: | ---: | ---: |
| `E54=0` | 99.387429% | **12** | **3** | 2 |
| `E54=1` | 0.612571% | **8** | **5** | 3 |
| `E54=1, E39=0` | 0.407184% | 2 | 5 | 2 |
| `E54=1, E39=1` | 0.205387% | 55 | 5 | 1 |
| `E54=0, E59=0` | 50.606703% | 51 | **3** | 1 |
| `E54=0, E59=1` | 48.780726% | 51 | **3** | 1 |

**Comparing the two completed root branches by weight selects weight three.** Finishing just the direct sibling of the winning weight-five leaf produces another weight-five candidate. The improvement comes from finishing the other root branch.

The two weight-three corrections are X on qubits **[37, 38, 59]** and **[36, 39, 55]**, using zero-based coordinates. Each has **48.759893%** physical posterior probability, and they belong to different classes with **exactly equal class posterior of 48.767301% each**. Together they account for 97.53% of the class mass, which proves both are MAP classes. The weight-five correction's class held **0.198710%** given the syndrome.

The root-only continuation returns **[37, 38, 59]**. The injected error in the archived shot was **[36, 39, 55]**, so that root-only weight-three choice still fails logically on this particular injection. Completing both leaves under the promising root exposes both weight-three corrections. If their weights are compared in the canonical traversal order, the first equal-weight leaf returns **[36, 39, 55]**, matching the injection. The two classes remain exactly tied given the syndrome, so the tie-break carries no posterior preference.

The conditional probabilities can also look high on a less useful branch. The sibling `E54=1, E39=1` gives its returned weight-five representative **96.7247%** within that tiny branch, while its posterior given the syndrome is still **0.19866%**. [Raw replay and exact masses](bb72-beam-siblings.json)

## What the LP Tanner estimate established

For the first LP Tanner case, the exact enumeration included every syndrome-compatible error of weight at most four. It found two weight-four representatives in the returned class. The refined run summed 928 additional verified stabilizer-neighbor representatives exactly. These exact terms supply a lower bound on the mass of the syndrome and class.

For the upper bound, only the bounding calculation dropped selected parity equations. Every physical error satisfying the full syndrome also satisfies that subset, so the relaxed high-weight mass bounds the true remaining mass from above. Importance sampling drew from the actual syndrome fiber or specified affine subspaces and weighted each remaining representative by its physical likelihood divided by the proposal probability.

At 6% on LP Tanner case 0, the refined sampler produced off-class residual effective sample sizes of about **1.0 and 2.9** outside and inside the branch, respectively. It drew many off-class samples, but their contributions were dominated by very few weights. The original effective-sample-size calculation squared tiny weights and underflowed. Replaying B1 and LP Tanner with log-domain moments fixed those diagnostics while preserving the reported probability estimates to within floating-point rounding.

LP Tanner's X syndrome rank and X stabilizer rank are both 457. The full-class sum and the smaller generic dual syndrome sum each have \(2^{457}\) terms before exploiting further structure. For this case, the certified class posterior at 6% still spans roughly **\(3.0\times10^{-28}\) to 1**. The two light representatives and all exact terms are established. The full posterior and the direction of the class change remain exploratory. [Corrected LP Tanner diagnostics](lp-tanner-refined.jsonl)
