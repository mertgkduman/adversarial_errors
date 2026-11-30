# Which degeneracy criterion predicts failure after decoder tuning?

**For predicting a syndrome-invalid correction, the strongest fixed criterion on the natural X-noise benchmarks was within-class degeneracy $D$ calibrated separately on geometrically obstructed and unobstructed syndromes. For total decoding error, the strongest fixed criterion was $D_{\mathrm{syn}}$, which includes ambiguity across logical classes.** Both were already the leading fixed criteria before tuning. The margins between the leading scores were small. On the full BB IID samples, syndrome weight won among features available on every draw.

We evaluated 48 family-specific settings across BP, BP4, separate sector BP, BPGD, Beam, PriorTilt, Relay, aSCED and exact site-marginal decisions. There are 640,063 decoder/seed outcomes across 14,264 parent observations. Of these outcomes, 111,040 are reused binary baseline results and 529,023 were evaluated in this study. Four-fold selection kept every occurrence of the same syndrome in the same fold within a design. The held-out risks below describe the procedure of selecting decoder settings on other syndromes. The data also give the final configuration fitted to all available cases for subsequent use.

## Choosing a criterion

$D$ measures the loss of physical consistency when sites are drawn independently from exact marginals within the true logical class, averaged over which class is true. $D_{\mathrm{syn}}$ uses the ordinary syndrome-only marginals and asks how often independent site draws satisfy the original checks. Both are in bits, with success probability $2^{-D}$ or $2^{-D_{\mathrm{syn}}}$ for the corresponding sampler. $J$ is the smallest number of individually distinguished sites that makes the syndrome feasible under the Tanner graph's equal-belief constraints. “$D$ with $J$” fits one increasing risk curve in $D$ when $J=0$ and another when $J>0$. It is a two-coordinate criterion.

The primary comparison gives each of 147 code/rate/decoder cells equal weight: seven ordinary X-noise code presentations, three rates and seven BP-based families. Inside a cell, risks are weighted by physical probability. A lower Brier loss means more accurate held-out failure probabilities. The two columns use decoders tuned to their respective endpoints.

| Criterion | Syndrome failure | Total error |
|---|---:|---:|
| Constant failure probability learned on training folds | 0.06312 | 0.16149 |
| Within-class top-two ratio $R$ | 0.03628 | 0.11972 |
| Zero-noise within-class score $D_0$ | 0.03614 | 0.13580 |
| Within-class entropy | 0.03619 | 0.11825 |
| Finite-noise within-class score $D$ | 0.03509 | 0.11755 |
| Geometric obstruction count $J$ | 0.03677 | 0.13739 |
| $D_0$ calibrated with $J$ | 0.03381 | 0.13267 |
| $D$ calibrated with $J$ | **0.03360** | 0.11592 |
| Syndrome-only marginal score $D_{\mathrm{syn}}$ | 0.03404 | **0.11522** |
| Criterion chosen separately inside each training set | 0.03367 | 0.11437 |

The same two fixed criteria led when the zero syndrome was removed from evaluation and when each code presentation was omitted in turn from the benchmark average. Before tuning, their losses for the respective endpoints were 0.04799 and 0.12764. The post-tuning gap between the best and second-best fixed criteria for syndrome failure was only 0.00021. These results support a choice for this benchmark. They do not establish a strict ordering for future codes.

## What tuning changed

On the toric [[32,2,4]] at 6% IID X noise, all 768 shots have an exact finite-noise posterior. The rows below use **total error** to select parameters. It counts every invalid correction and every valid correction from a wrong class.

| Decoder | Default total error | Tuned total error | Tuned syndrome failure | Mean tuned sweeps |
|---|---:|---:|---:|---:|
| BP | 29.43% | 29.43% | 27.21% | 14.63 |
| BP4 | 29.43% | 29.43% | 27.21% | 14.63 |
| BPGD | 30.69% | **13.88%** | 3.78% | 10.13 |
| Beam | 11.69% | 11.77% | 0.13% | 5.78 |
| PriorTilt | 12.89% | 12.25% | 0.59% | 6.64 |
| Relay | 12.61% | 11.97% | 0.00% | 5.86 |
| aSCED | 24.92% | 24.08% | 14.32% | 64.12 |
| Exact marginal decision | 32.81% | 31.85% | 30.60% | — |

Every BPGD training fold chose uniform fixation with three sweeps between decisions and up to 15 blocks. The default uses the most reliable site with five sweeps and up to nine blocks. Both have a 45-sweep ceiling. Mean executed sweeps fell from 16.61 to 10.13. This example measures the joint change in site selection and sweep cadence. Across the 21 natural X code/rate cells, BPGD improved total error in 18 cells and tied in three. Once Relay consistently returned a valid syndrome on this torus, its residual 11.97% error consisted entirely of logical mistakes. This helps explain why predicting convergence and predicting decoding success favor different criteria.

For the primary natural benchmark, $D$ with $J$ led both endpoints for BP and BP4. Class risk (one minus the largest posterior class mass) led total-error prediction for BPGD, Relay and PriorTilt. Syndrome weight narrowly led total-error prediction for Beam, and $D_{\mathrm{syn}}$ led for aSCED. For the very rare syndrome failures of tuned Beam and Relay, a constant was as good as or better than the competitors on average. The four-state depolarizing check used exhaustive three-Bell-pair and [[7,1,3]] color populations. $D$, $D_{\mathrm{syn}}$ and within-class entropy tied to the reported precision on both endpoints there. Those two small codes give little power to distinguish their rankings.

![Changes in BB144 total error and comparison of tuned failure criteria](tuning-and-criteria.png)

## Which cutoff to use

At 6% on the unrestricted toric [[32,2,4]], train each cutoff to maximize sensitivity plus specificity, then count true and false positives on held-out syndromes. The table uses BP tuned for syndrome validity. All four training folds selected the same displayed thresholds for $D$ and $D_{\mathrm{syn}}$.

| Admission rule | Selected mass | Failure among selected | Fraction of BP failures found |
|---|---:|---:|---:|
| $D\ge0.16731$ (rounded) | 38.5% | 68.2% | 96.7% |
| $D_{\mathrm{syn}}\ge3.07528$ (rounded) | 31.9% | 85.3% | **100%** |
| $J\ge1$ | 19.9% | **100%** | 73.2% |
| Learned refinement-depth cutoff | 28.3% | 90.8% | 94.3% |

There were 209 failed shots. The syndrome-only marginal rule admitted all 209 plus 36 successes. The geometric rule admitted 153 failures and zero successes. This gives two useful operating points. Use the geometric rule when a failure directly attributable to exact BP symmetry is the scientific target. Use the syndrome-only marginal score when recovering failures outside that subset matters. A high $D_{\mathrm{syn}}$ can arise from competing logical classes, so labeling every selected error as within-class degeneracy would change the channel's meaning. At $k=0$ the two probability constructions coincide.

The BB comparison depends on what can be scored. Across both codes, three rates and seven BP-based families, syndrome weight gave Brier losses **0.04152** for invalidity and **0.07389** for total error on the unrestricted IID draws. The corresponding losses for refinement depth were 0.04817 and 0.08260. Finite-noise within-class scores are unavailable on that full population. On the subset with a certified global minimum through weight four, refinement depth led both endpoints (0.00908 and 0.02285); $D_0$ alone gave 0.01273 and 0.02770. Conditioning the physical channel itself on weight at most four changes the question again: refinement depth led for syndrome failure and class risk led for total error. The weight-limited rankings include the exact marginal decoder. At 6% only 45/768 unrestricted BB144 draws had a certified minimum, which limits inference from the scored subset.

## A fixed-score test on BB144

All 768 planted BB144 syndromes have $D=5$ in the weight-at-most-four physical channel and $D_0=5$ in the unrestricted code. A physical flip outside the half-stabilizer preserves those scores. The two strata below each contain 384 draws on the full BB144 graph. Each row selects the decoder parameters for syndrome validity using held-out folds.

| Family | Half alone, tuned failure | Half + one outside flip, tuned failure |
|---|---:|---:|
| BP | 36.5% | **0.0%** |
| Beam | 29.4% | **64.8%** |
| BPGD | 29.7% | 23.3% |
| PriorTilt | 5.7% | 5.7% |
| Relay | 0.0% | 0.0% |
| Exact marginal decision | 100% | 100% |

For tuned BP on this sample, the 140 failed shots were **exactly** the 140 with a graph obstruction. The default paper SPA failed on 338. Thus tuning eliminated every observed failure outside the certified subset while every certified failure persisted. Beam again found the outside-flip stratum harder. It failed on 53.0% of unobstructed draws and 20.7% of obstructed draws, consistent with a branch operation being able to distinguish sites trapped by the original flooding symmetry. Positive-memory Relay had zero observed failures on both strata with the two indexed policy draws per syndrome. This finite sample does not prove zero risk for the randomized algorithm.

On ordinary IID BB noise, some selected settings regressed. At 6%, tuned BP reduced total error on BB144 from 17.1% to 13.3% (768 draws). Tuned BP4 reduced it from 15.6% to 10.9% there, but raised it from 28.6% to 31.2% on BB72 (192 draws per code). Relay improved on BB144 from 38.9% to 34.0% and worsened on BB72 from 37.1% to 39.1%. For future BB144 6% IID runs the all-data grid refit chooses min-sum with damping 0.3 for both BP and BP4, positive-memory Relay and three-sweep most-reliable BPGD. On planted BB144, the BP refit instead chooses SPA with damping 0.5. These settings target the specified physical distribution.

**Interpretation.** Keep $D$ as the severity of physical within-class ambiguity. For failure of tuned flooding BP, add the geometric stratum. For predicting total decoding error across decoder families on fully scored codes, $D_{\mathrm{syn}}$ had the strongest single-score evidence here. A calibration for a particular intervention can improve on it. For large BB IID populations, syndrome weight is the best fully observed baseline from this experiment and an important comparator for future exact posterior calculations.

The complete grid, budgets, eligibility by code, training-fold winners, post-tuning interval queries and per-syndrome predictions are in the accompanying README and data tables. “Best” means lowest held-out Brier loss among the tested criteria within the stated design. The parameter search is finite. Estimates for rare events inherit both finite-shot variability and the particular syndrome partition.
