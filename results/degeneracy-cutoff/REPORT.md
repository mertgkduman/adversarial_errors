# A degeneracy channel for marginal decoding

**A cutoff can grade the physical ambiguity exactly. Predicting the work of BP also requires the check graph and the kind of intervention.** In independent stabilizer components we obtain a channel with an exact serial intervention scale. On ordinary surface codes a posterior cutoff substantially enriches for failures. On the gross BB code, holding the score fixed and adding a background flip made sum-product BP succeed more often and Beam succeed less often. A second coordinate identifies syndromes for which symmetry itself forbids a valid BP hard decision.

All rates below refer to code capacity. A *syndrome failure* means that the returned physical correction violates a check. *Total error* also counts syndrome-valid corrections in the wrong logical class. The former measures physical convergence, which remains meaningful at $k=0$. Unless stated otherwise, the examples use 6% independent X noise and syndrome failure.

## The channel and its units

Fix the code and an additive physical noise law $P$ before running any decoder. For syndrome $s$, partition the errors into stabilizer-equivalence classes $C$ and write $\pi_C=P(C\mid s)$. Compute the exact one-site marginals conditional on that class. Let $Q_C$ be the product of those marginals, over bits for X noise or over four Pauli symbols for depolarizing noise. Define
$$
D(s)=-\log_2\sum_C\pi_C Q_C(C).
$$
In words, reveal the actual class, draw **each site independently** from its exact marginal in that class, and ask whether the physical word lands back in that class. Its success probability is exactly $2^{-D(s)}$. At $k=0$ this is the probability of recovering a valid syndrome. At $k>0$ the class revelation isolates the dependence *within* physical representatives. An ordinary decoder receives only the syndrome. We independently evaluated its exact marginal hard decision and randomized marginal decisions, without class revelation.

For any interval $I=[a,b)$ having positive mass, define a normalized error channel
$$
P_I(e)= P(e)\,\mathbf{1}\{D(s(e))\in I\}/Z_I,\qquad
Z_I=\sum_{s:D(s)\in I}P(s).
$$
Selection depends only on the observable syndrome, so the posterior for every admitted syndrome is preserved. Taking $b=\infty$ gives nested channels. In a width-$\delta$ interval the class-revealed sampler's success probabilities differ by at most a factor $2^\delta$. This gives a precise homogeneity property at any resolution. A decoder that rounds or otherwise coordinates its decisions can behave differently.

Three identities explain the choice. First, a component with two words of probabilities $u,1-u$ differing on $w$ sites has independent-product success $u^w+(1-u)^w$. At an equal split it costs exactly $w-1$ bits. Second, independent component scores add because their class probabilities and product masses factor. Third, for each class, $-\log_2 Q_C(C)$ is bounded above by its total correlation $\sum_i H(E_i\mid C)-H(E\mid C)$. The relative entropy to the product law equals that total correlation and decomposes into $-\log_2 Q_C(C)$ plus the nonnegative relative entropy to the product law conditioned on $C$. Entropy and the physical top-two ratio therefore answer different questions. A single arbitrarily close pair may still have consistent coordinate modes as long as one side is heavier.

We also measured $D_0$, the limit as $p$ decreases to zero under the specified IID channel. Select globally minimum-weight words, weight their classes by minimum-word counts, then form the product of each class's leader marginals. Evaluate membership against **every word of the class**, including heavier words. This yields $2^{-D_0}$. Other comparisons use the class-averaged top-two ratio $R$, physical entropy within class, expected log minimum multiplicity, syndrome weight, and the product of ordinary syndrome-only marginals. The latter gives $D_{\mathrm{syn}}=-\log_2 Q_s(\{e:He=s\})$ in the binary case. It measures loss of syndrome consistency from mixing all classes.

## When a scalar really does count interventions

Fix a union of $B$ disjoint stabilizer supports with disjoint check neighborhoods, allow noise only there, and condition on exactly $m$ half syndromes and $B-m$ zero syndromes. These are ambient-code stabilizers. On every chosen support the restricted kernel has two words per syndrome. Set $q=p/(1-p)$ and $z=q^w/(1+q^w)$. The zero syndrome has representatives clean and full with probabilities $1-z,z$. Hence
$$
D=m(w-1)-(B-m)\log_2[(1-z)^w+z^w],\qquad D_0=m(w-1).
$$
The native physical probability of this particular level on the fixed-support channel is $\binom Bm a^m b^{B-m}$, where $a=\binom{w}{w/2}[p(1-p)]^{w/2}$ and $b=(1-p)^w+p^w$. The experiment drew 96 conditional syndromes per level to measure rare levels. It gives each level equal design weight. The ambient codes with $k>0$ have only one reachable class per syndrome under this restricted noise.

A common coordinatewise hard tie decision fails on each unresolved half. Revealing either value of any one bit in the ambiguous pair fixes its orientation. Acting on only one component per round therefore needs exactly $m$ well-placed revelations for this hard-marginal rule. This is a constructive intervention scale. For the BP graph result below we also checked **all 330 half placements** on the selected component graphs. In every case the BP color constraints were individually infeasible until one variable was distinguished. Disconnectedness requires at least one individualization per affected component. Distinct tags on one suitable site per affected component let the quotient represent a solution across all components, since the individual tags propagate through each connected component and clean components admit zero. Thus the minimum number of individualizations is also $m$ here.

| Restricted ambient code | Blocks × weight | Beam at 1, 4, 8 halves | PriorTilt at 1, 4, 8 | Relay at 1, 4, 8 |
|---|---:|---:|---:|---:|
| Toric [[98,2,7]] | 8 × 4 | 1, 4, cap | 3.43, 6.48, 8.22 | 2.11, 4.63, 7.45 |
| Gross [[144,12,12]] | 8 × 6 | 1, 4, cap | 9, 9, 9 | 3.14, 4.23, 4.67 |

Values are mean branch depth or intervention round with unresolved cases coded at cap + 1. Beam's depth cap is 4. Relay and PriorTilt have 8 extra rounds. Beam needed exactly $m$ levels through $m=4$ on every tested placement across all five restricted graphs. Plain BP and BPGD failed on every positive level under their horizons. On BB144, PriorTilt also exhausted its budget throughout; Relay failed on 5.5% at $m=1$ and 12.0% at $m=8$. At $m=4$ on toric distance 7 the middle 80% of syndrome-level mean Relay stages ranged from 2.5 to 6.75. Even this controlled construction gives different within-level spreads for serial and randomized parallel interventions. $R=1$ at every positive level.

![Three tests of posterior severity, intervention depth and geometric obstruction](cutoff-evidence.png)

The first panel omits a single toric observation above eight bits. The stage-5 plateau for Beam in the middle panel denotes exhaustion. The right panel uses a planted BB population and the weight-at-most-four posterior. Its denominator is the planted sample.

## Transfer to unrestricted codes

For the toric [[18,2,3]] we enumerated every physical X error, exact posterior and syndrome weight. For [[32,2,4]] we drew 768 IID errors at each rate and summed **all 131,072 physical words per observed syndrome** by logical coset. The table gives both the positive predictive value and recall of a fixed cutoff. Coverage is the probability of drawing a syndrome in the selected channel.

| Code, $p=0.06$ | Rule | Coverage | SPA failure inside | Fraction of all SPA failures inside |
|---|---|---:|---:|---:|
| Toric [[18,2,3]] | $D\ge2$ | 11.41% | 97.81% | 91.38% |
| Toric [[32,2,4]] | $D\ge2$ | 23.18% | 87.64% (156/178) | 74.64% (156/209) |
| HGP [[18,8,2]] | $D\ge2$ | 0.48% | 100% | 10.00% |
| HGP [[18,8,2]] | $D_0>0$ | 4.80% | 100% | 100% |

At distance 3 the SPA failure rates for the five occupied intervals starting at 0, 0.5, 1, 2 and 4 bits were **0%, 0%, 100%, 100%, 17.67%**. The final reversal is exact and carries only 0.30% of the physical mass. Hard bit MAP failed throughout the last three intervals. At distance 4 the first five rates were 7.6%, 45.5%, 31.2%, 86.7% and 89.8%. The middle two have just 11 and 16 draws. For the $D\ge2$ distance-4 proportion the 95% Wilson interval is 82.0–91.7% (rounded). Fixed score bins left 42.8% of the between-case SPA failure variance and 32.8% of the between-case mean Beam stage variance unexplained. For the exhaustive distance-3 calculation the figures were 0.41% and 6.26%.

The fixed four-path aSCED gives a separate test of intervention work. On the encoded distance-3 torus its syndrome failure rates across those same five intervals were 0%, 0%, 33.3%, 45.0% and 43.2%. Its mean summed path work was 57.5, 59.3, 58.4, 67.6 and 69.2 sweeps. Over the final two intervals, PriorTilt's mean work fell from 24.0 to 5.2 sweeps and Relay's from 18.1 to 5.0. BPGD used its full 45 sweeps throughout both. Thus even the direction of the workload change depends on the intervention.

The matched $k=0$ toric state and $k=2$ toric code have the same Z-check graph for X decoding. At 6% their SPA syndrome failure rate is identical, 12.21% (rounded). Total error is about 12.2% and 17.8% respectively. Beam virtually eliminates invalid outputs here, yet its total error on the $k=2$ torus is about 9.0%. For the high-rate HGP example, 4.8% SPA syndrome failure coexists with 67.1% total error. These outcomes put a boundary on interpreting a within-class channel as a logical error channel.

A held-out check trained a monotone failure curve only on the $k=0$ cube and Bell codes at 6%, weighting each training code equally by exact population mass. On the unseen toric codes, SPA Brier scores fell from 0.142 to 0.003 (distance 3) and from 0.199 to 0.101 (distance 4) versus the same training-set constant. On HGP, transferring that calibration for **hard bit MAP** increased Brier loss from 0.344 to 0.630. On this particular HGP the syndrome-only product score gave zero held-out Brier loss at displayed precision. Switching the score to include class competition changes the scientific question and can materially improve prediction. For SPA on distance 4, weighted rank correlations with syndrome failure were 0.698 for $D$, 0.738 for $D_0$, 0.634 for $R$, 0.681 for within-class entropy and 0.386 for syndrome weight. No single comparator dominated every endpoint.

## The same five bits on a full BB graph

We sampled 384 planted half-stabilizers and 384 halves plus one uniformly placed outside flip on each of BB72 and BB144 at 6%. All checks and qubits remained in the decoding graph. The finite-noise posterior here is exact **for the physical channel conditioned on total error weight at most four**. These challenge frequencies describe the planting design. On every one of the 768 BB144 observations both $D=5$ on that bounded-weight channel and $D_0=5$ on the unrestricted channel. There is one represented class and two equal leaders. Independent class-revealed bits reconstruct it with probability 1/32. Hard bit MAP always violates the syndrome.

| BB144 outcome at the identical score | Half alone, 384 | Half + one outside flip, 384 | Both, 768 |
|---|---:|---:|---:|
| SPA syndrome failures | 221 (57.6%) | 117 (30.5%) | 338 (44.0%) |
| Beam syndrome failures | 146 (38.0%) | 249 (64.8%) | 395 (51.4%) |
| BPGD syndrome failures | 142 (37.0%) | 90 (23.4%) | 232 (30.2%) |

The two columns are independent design strata. The change in failure rate is −27.1 percentage points for SPA and +26.8 points for Beam. Approximate independent-binomial 95% intervals for these differences are −33.8 to −20.3 and +20.0 to +33.6 points. Four policy seeds per draw gave pooled failure rates of 5.24% for PriorTilt and 1.99% for Relay. Clustered standard errors are 0.40 and 0.28 percentage points. Across all BB144 samples the 10th and 90th percentiles of Beam's stage were 1 and 5 (exhausted). At *exactly* the same degeneracy score one decoder benefits from the background flip and another suffers. Neither a finer posterior-score bin nor more samples can distinguish the two strata by this score.

On BB72, SPA failed on all 384 pure halves and on 126/384 halves with background. For 719 planted draws at $D=5$, SPA failed on 69.7% and Beam on 98.3%. The remaining 49 draws scored 1.4975 bits and had two represented classes. SPA failed on 18.4% and Beam on 85.7%. These are positive cases for ambiguity enrichment alongside a practical limit on equal-difficulty interpretation.

For **unrestricted IID** BB noise we separately drew 768 shots per code and rate. The radius-four certificate determined the full-code $D_0$ for 98.7%, 83.6%, 53.9% of BB72 shots at 2%, 4%, 6%. BB144 coverage was 85.4%, 34.5%, 5.9%. At 6% the measured SPA syndrome/total error rates on *all* draws were 15.8%/29.6% (BB72) and 16.1%/17.1% (BB144). The 45 BB144 draws of weight at most four cannot establish a full-population finite-noise cutoff. We report the unscored fraction and sensitivity bounds in the threshold data. The graph test below is available even when the physical posterior cannot be enumerated.

## A second cutoff with a BP guarantee

For a fixed binary Tanner graph, label checks by the syndrome bit and variables by their prior. Repeatedly refine each check's color by its own color and the multiset of neighbor colors, then do the same for variables. At stability let $A$ expand one binary decision per variable color to the original qubits. Test $HAx=s$ over GF(2).

**Obstruction theorem.** If this equation is infeasible, deterministic synchronous BP with permutation-invariant check/variable updates, uniform handling of tied beliefs, and exact arithmetic cannot produce a syndrome-valid hard decision at any iteration. At a stable partition, the neighbor-color counts are fixed for each color. By induction an edge message depends only on the colors of its endpoints: exclude the receiving edge by subtracting one occurrence of its color from those counts. Hence each variable color always has equal beliefs and a common decision. Every such decision has form $Ax$. Infeasibility proves the claim. Feasibility only says some such word solves the checks. The decoder still has to find it. The construction uses the color-passing principle in lifted BP. [Kersting et al.](https://cdn.aaai.org/ojs/7759/7759-13-11288-1-2-20201228.pdf)

Let $J(s)$ be the minimum number of variables that must receive distinct individual labels before the resulting color quotient is feasible. This is a lower bound on the total number of distinct single-site symmetry breaks needed by an initially symmetric serial controller under the same assumptions. A successful path supplies its own feasible set of individualized sites; allowing both values of each site in the quotient can only relax feasibility. The statement about paths applies when all other update rules remain equivariant and any history distinguishes only the individualized sites. $J$ gives no corresponding bound on the number of rounds of a controller that biases many sites simultaneously.

The two-parameter family $D\ge a,\ J\ge j$ therefore has a physical interpretation and a serial-work guarantee. Increasing either threshold gives nested channels. For the isolated blocks, $J=m$. On the full unmodified graphs, one variable already made the quotient feasible in all 114 obstructed toric distance-3 syndromes, in 294/297 obstructed distance-4 syndromes observed across rates, and in every obstructed full BB syndrome in our records. The remaining three observed distance-4 syndromes required two variables. This explains why $J$ is valuable for identifying a particular cause of failure and gives limited resolution for deeper Beam paths on an ordinary connected graph.

On the unrestricted distance-4 torus at 6%, the obstruction covered 153/768 shots and all 153 failed SPA, catching 73.2% of its 209 failures. Requiring $D\ge2$ as well retained 111/768, all failures. In the exact distance-3 population the obstruction covered 11.31% of the syndrome mass. Requiring $D\ge2$ retained 10.26%, all failures. In the planted BB144 study, among the 140 obstructed observations SPA failed on **140/140**. Among observations first becoming feasible after two or three refinement rounds, it failed on **28/146** and **170/482** respectively. On the 6% unrestricted IID BB144 sample every observed quotient was feasible even though SPA failed on 124/768 shots. BP can stall without a global symmetry obstruction.

Two implementation controls set the scope of this result. On the $k=0$ cube, duplicating a single redundant check preserved every posterior and reduced SPA syndrome failure from 10.28% to 8.51%. For syndrome hex 30, $D=4.54450038436925$ in both presentations: the original failed after 50 sweeps and the duplicate presentation converged in three. That directly rules out a graph-independent posterior statistic determining exact BP difficulty across check presentations. On BB72, one 50-sweep min-sum run escaped an exact-arithmetic obstruction. At sweep 19, four sites in one equal-color cell had LLRs between $-5.72\times10^{-13}$ and $+3.60\times10^{-13}$. The implemented hard sign split the cell, producing a valid word. Across the binary records no SPA run and no ten-sweep min-sum run escaped such an obstruction. The recorded LLRs make the difference between mathematical and numerical symmetry observable.

## Four-state check and scope

We exhaustively repeated the definition with site-wise I/X/Z/Y marginals under IID depolarizing noise on three Bell pairs and on the [[7,1,3]] color code. Canonical BP4 and separate binary sector BP both used SPA, with damping 0 or 0.5 and a 50-sweep cap per graph. At 6% on the color code, the interval $[0.5,1)$ carried 4.17% of the mass (rounded). On it hard Pauli MAP had 100% syndrome failure, undamped BP4 had 85.71%, and undamped sector SPA had 0%. Total error for the sector decoder in this interval was 67.8%. On the Bell code both undamped methods failed on all positive-score intervals above one bit and succeeded throughout the lowest occupied interval. The score extends naturally to nonbinary local variables. Decoder responses retain their dependence on factorization and logical competition. Large-BB depolarizing and circuit-level extrapolations are open.

| Experiment design | Observations across rates | Posterior information |
|---|---:|---|
| Exhaustive X noise, six codes plus the redundant cube | 1,976 | Every physical word and logical class |
| Exhaustive depolarizing, Bell and color | 384 | Every Pauli word and logical class |
| Unrestricted toric distance 4 | 2,304 | All four full logical cosets for every sampled syndrome |
| Fixed-support components on five graphs | 3,456 | Factorized exact finite-noise and leader posteriors |
| Unrestricted IID BB72 and BB144 | 4,608 | Exact leader score where a word of weight at most four exists |
| Planted BB halves, with and without background | 1,536 | Exact leader score and exact posterior conditional on weight at most four |

The 14,264 observations include 165,392 decoder outcomes. The tables retain the number of distinct syndromes, original event mass and randomized-seed spread. The exact bit and Pauli baselines use one-site marginals, a deterministic modal decision, uniform random choices among tied modes, and independent draws from the entire one-site distributions. For interval estimates on sampled populations the syndrome draw is the sampling unit. An exhausted horizon contributes cap + 1 to the stage statistic and the actual executed work to the sweep statistic. These conventions keep a failed run in a cutoff's risk and work estimates.

**Practical definition.** For a controlled benchmark of how many independent degeneracies an algorithm resolves, use the restricted channel indexed by $m$ and report $D$ and physical level mass. For natural IID errors, publish coverage, conditional syndrome failure, total error and censored intervention depth against $D$ and $D_0$. Use $J\ge1$ to identify BP failures specifically attributable to an enforced geometric symmetry. The joint table preserves the difference between a guaranteed obstruction, a common failure outside it, and a class error despite convergence. Neither the measured ordering nor the theorem supports assigning a common round budget to all marginal decoders from a physical posterior cutoff alone.

Data, policies, arbitrary-interval queries and reproduction commands accompany this report in the study README. Related context includes degeneracy-driven BP failures, guided decimation and the BB code construction. [Poulin and Chung](https://arxiv.org/abs/0801.1241) · [Guided decimation](https://arxiv.org/abs/2312.10950) · [Bivariate bicycle codes](https://arxiv.org/abs/2308.07915)
