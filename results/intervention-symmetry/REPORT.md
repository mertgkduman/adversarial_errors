# How BP interventions resolve physical ambiguity

An error-prone qubit, a qubit that distinguishes two posterior leaders, and a qubit whose modification makes BP converge can be three different qubits. We measured each distinction on stabilizer states, encoded codes and three published memory circuits.

On the 12-edge cube at 6% X noise, Beam’s cumulative score put its first choice on an ambiguity-carrying qubit **95.1%** of the time on stalled, tied draws. The final absolute LLR did so **42.7%** of the time, equal to a uniform qubit. A unit soft bias on Beam’s choice nevertheless solved **0%** by five more sweeps. Physically pinning that choice and checking both branches solved **94.0%**. Spreading the same unit soft-bias norm along a known leader difference solved **98.8%**. These are paired experiments on the same syndromes. They distinguish the information in a score from the effect of the action taken with it.

![Score localization and finite-horizon response](localization-and-horizon.png)

The left panel uses stalled, tied cases common to the two root policies. The right panels use tied cases at the PriorTilt trigger. Cube percentages weight the complete physical population. The 32 BB72 challenges have equal design weight. “Aligned” uses the leaders as an oracle. Success means the first syndrome match by that horizon belongs to the evaluated class.

## Populations, comparisons and ground truth

| Problem | Ground truth | Experiments |
|---|---|---|
| Six independent Bell pairs, 12 qubits, k=0 | All 4,096 binary errors and 64 syndromes | Independent exact qubit-exchange symmetries and simultaneous ambiguities |
| Cube surface, 12 qubits, k=0 | All 4,096 errors and 32 syndromes | Cube edges carry qubits, vertices carry X stars and faces carry Z checks |
| X-completed periodic toric state, 18 qubits, k=0 | All 262,144 errors and 256 syndromes | Both original logical X operators added as stabilizers |
| Periodic toric [[18,2,3]] | All 262,144 errors and 256 syndromes, four binary classes per syndrome | Same binary decoding graph as the completed state |
| Steane [[7,1,3]] | All 128 errors and eight syndromes, two binary classes per syndrome | Small encoded control with asymmetric root stopping |
| BB [[72,12,6]] | 32 selected within-class leader sets | Complete search through weight three for each syndrome and logical signature. All selected classes have exactly two leaders |
| Released BB144, BB70 and GB102 memory-X circuits | Exact equal-odds detector-error-model (DEM) pairs | 12 certified clean challenges per code and 96 planted-background trials per code |

The five exhaustively enumerable codes use independent X errors at 2%, 6% and 10%. BB72 uses 6%. We enumerated the achievable syndromes at each rate. For each syndrome we ran the controllers once per specified seed, then weighted each drawn class by its exact physical probability. This gives exact finite-population means for deterministic policies and conditional means for the seeds actually used. PriorTilt uses four indexed seeds per syndrome in the code-capacity comparisons. Relay uses one indexed random field per leg. The BB72 construction selects half-stabilizer challenges and supplies no IID prevalence estimate. All reported percentages below use 6% unless a circuit rate or another rate is given.

At k=0 there is exactly one stabilizer coset per syndrome. Three success measures are informative: matching the syndrome, returning a minimum-weight representative, and returning the actual sampled word. The first implies logical success. The last concerns physical identification. On the toric state Beam was syndrome-valid on **100%** of draws and matched the sampled physical word on **85.9%**. The best possible single physical guess achieved **86.0%**. With the original two logical qubits, Beam’s binary decisions and physical identification rate stayed the same, but only **91.0%** of draws were logically corrected. [Physical recovery](physical.csv) · [Decoder outcomes](outcomes.csv)

## The target symmetry and its finite-time response

Take two different equal-weight leaders a and b in the drawn class and write d = b − a over the reals. For a binary prior LLR field L + δ, the exact change in their log probability ratio log[P(a)/P(b)] is **d·δ**. If only these two words are under consideration, their normalized probabilities are logistic(d·δ) and its complement. These are conditional-on-pair probabilities. A temporary field leaves the physical channel used to draw the error unchanged.

For M leaders, a qubit whose value is one in u of them separates **u(M−u) / choose(M,2)** of all unordered pairs when pinned. We define a *carrier* as a qubit with 0 < u < M. This distinguishes “can break some tie” from “separates a uniformly chosen tied pair.” A gate supports a potentially separating direction if it intersects the pair difference. The actual vector on that gate can still satisfy d·δ = 0. For a virtual parity row h, the corresponding test is h·(a XOR b) modulo two. Different parity values put the two representatives into different paths.

A physical tie can also be enforced by a symmetry of the *decoder*. If a qubit permutation exchanges a and b, permutes the Tanner checks, preserves the observed syndrome and leaves the initial state and updates invariant, then every equivariant flooding sweep preserves their exchange. Consequently their factorized BP log-score gap is zero. We checked 48 cube symmetries, 72 lattice symmetries of the periodic torus, check-row permutations on Steane, and independent twin exchanges on Bell pairs. On population-weighted tied pairs, an exchange was witnessed for **100%** on Bell and cube, **82.9%** on the toric state and **63.8%** on the encoded torus. Every witnessed exchange had equal root factorized scores to numerical tolerance. The toric percentages refer to this tested group. The encoded torus already had different terminal root belief scores on **16.6%** of physically tied pairs. [Geometric checks](geometric.csv)

Finite update horizon adds another test. An offset changes the pair likelihood immediately. Check messages on the first subsequent flooding sweep still come from the old edge state. Later beliefs combine the field with feedback through the graph. A finite-horizon candidate requires the *whole hard word* to match the syndrome. We record the exact field projection d·δ, the diagnostic d·B(t) from marginal LLRs, and the first valid word separately. Multiplying loopy BP marginals is a diagnostic score, not a calibrated joint posterior.

## How well do the scores locate ambiguity before branching?

The following comparison conditions on a tied drawn class and failure of both native roots to converge. Beam minimizes the absolute value of the **signed sum over all root sweeps**. PriorTilt gates on the last five signed posterior sums being strictly less than twice the channel LLR. The “signed minimum” column ranks the smallest such sum, a diagnostic way to turn the gate statistic into a single choice. The native gate can select many sites. Precision is the fraction of eligible sites that are carriers; recall is the fraction of carriers that are eligible. Both average first within each case. The top-choice columns use the implemented index tie break.

| Code | Uniform qubit hit | Beam cumulative hit | Final absolute LLR hit | Signed minimum hit | Gate precision | Gate recall | Sites eligible |
|---|---:|---:|---:|---:|---:|---:|---:|
| Bell state | 22.0% | 100% | 100% | 100% | 100% | 100% | 22.0% |
| Cube state | 42.7% | 95.1% | 42.7% | 95.1% | 88.3% | 100% | 47.6% |
| Toric state | 27.8% | 98.8% | 38.4% | 91.4% | 93.0% | 100% | 31.9% |
| Encoded toric | 29.0% | 85.6% | 39.6% | 81.9% | 84.1% | 88.3% | 31.1% |
| BB72 challenges | 8.3% | 90.6% | 62.5% | 28.1% | 19.1% | 40.1% | 18.6% |

On the cube the two cumulative directions tie for top-choice accuracy. On BB72 the sign and accumulation window matter. Taking the absolute value of the last-five sum instead of its signed minimum raises top-choice hits from **28.1% to 62.5%**. Using Beam’s full-window absolute sum reaches **90.6%**. A uniform pick within the PriorTilt gate cuts **19.1%** of BB72 pairs. Steane has zero mass in the common stalled-and-tied cohort at 6%, so it has no entry here. The common-cohort masses are 51.23%, 10.28%, 12.21% and 11.44% on the Bell, cube, toric state and encoded torus, respectively.

Ordering can matter even before intervention. Uniformly sharing a score tie within absolute tolerance 10⁻⁹ changes the cube’s cumulative hit from 95.1% to **88.3%**. Exact syndrome marginals provide an independent comparison. Choosing the site closest to posterior probability one half, sharing numerical ties, hits a carrier on **100%** for each of the three k=0 cohorts. On the encoded torus that drops to **82.1%** given only the syndrome and returns to **100%** if the drawn class is revealed. The ranking results depend on physical rate. From 2% to 10%, Beam’s cumulative hit moves from **99.6% to 98.1%** on the toric state and from **94.3% to 80.1%** on its encoded counterpart. [Ranking metrics, AUC and denominators](scores.csv) · [Exact marginals](physical.csv)

## What each actual controller breaks, and when

| Controller | Native action in the code-capacity experiment | Exact symmetry test and timing |
|---|---|---|
| BPGD | Five SPA sweeps per block; most reliable unused site by maximum absolute terminal belief; persistent messages; set its prior to +25 or −25 according to the hard sign; at most eight blocks | A finite bias favors one physical assignment. Recompute d·δ from all assigned priors after each block. An assignment at the budget boundary has no downstream update and is excluded. Choosing a very reliable spectator preserves the pair |
| Beam | Ten initial min-sum sweeps, least absolute cumulative sum, warm-start masked child, five sweeps per child, width two, depth two, first valid result | In a visited child a pin on a differing bit leaves at most one member of the pair. A pin on an agreeing bit can retain or discard both. A child whose syndrome remains invalid has still split the pair. The two hypothetical branches together partition their parent |
| aSCED | Qualified fixed X and Z virtual checks of weight two, four virtual syndromes, up to 20 compiled BP4 sweeps per path | Separation happens at path construction exactly when the pair has unlike virtual signatures. For X-only physical faults only the Z virtual parity distinguishes the pair. A path can discard both. Original and extended validity are recorded independently |
| Relay | Reset edge messages at each leg; carry the preceding node posterior. At each sweep use L + γ ⊙ (B(previous) − L). Draw independent site strengths in [−0.24,0.66] per leg, with up to eight five-sweep legs | A heterogeneous γ field can break a Tanner exchange even if the entry field has zero pair projection. The first effective field with nonzero d·δ gives local likelihood separation. The first nonzero d·B(t) measures the subsequent message response |
| PriorTilt | Ten initial min-sum sweeps. Each five-sweep round tests signed sums, then chooses −0.5 × low with probability 0.1 or −0.8 × high otherwise. Extrema include node beliefs, outgoing messages and zero. Messages continue, offsets are replaced at each boundary, up to four rounds | A site in the gate is eligible for a bias. A pair separates under the round prior when the signed offsets do not cancel on its difference. Beliefs can split later under a pair-neutral field, or retain a split after a new offset cancels it |

These are the repository’s canonical code-capacity profiles. The separate circuit experiment below uses the paper’s root horizons and degree-filtered Beam selection. The code-capacity aSCED BP4 solver gives unused Y and Z letters probability 10⁻¹² each to keep LLRs finite. The physical population and parity tests are exactly binary. [BPGD source paper](https://arxiv.org/abs/2312.10950) · [aSCED source paper](https://arxiv.org/abs/2605.06547) · [PriorTilt source paper](https://arxiv.org/abs/2611.13373)

### Observed separation under native updates

Each cell gives **first action / ever during the visit**, conditional on the method acting on a tied drawn class. Average uniformly over unordered leader pairs inside that class. For Relay and PriorTilt the unit is an update sweep; for Beam and aSCED it is a visited path; for BPGD it is an assignment subsequently consumed by BP. These are mechanism frequencies. The controllers perform different amounts of work.

| Problem | BPGD | Beam | aSCED | Relay | PriorTilt |
|---|---:|---:|---:|---:|---:|
| Bell state | 0.0 / 2.6% | 90.4 / 95.5% | 35.4 / 35.4% | 100 / 100% | 15.2 / 63.0% |
| Cube state | 0.5 / 22.6% | 81.6 / 86.5% | 53.8 / 53.8% | 25.8 / 100% | 33.6 / 69.8% |
| Toric state | 0.0 / 0.4% | 92.7 / 94.0% | 30.0 / 30.0% | 61.0 / 100% | 37.8 / 77.5% |
| Encoded toric | 1.1 / 15.7% | 80.4 / 80.5% | 24.7 / 24.7% | 65.2 / 100% | 40.6 / 76.1% |
| BB72 challenges | 0.0 / 37.5% | 90.6 / 90.6% | 0 / 0% | 100 / 100% | 16.4 / 97.7% |

BPGD preferentially fixes reliable sites; its first assignment seldom distinguishes the competing leaders. A later assignment can reach them. In aSCED the signatures stay fixed across siblings. For these binary inputs a qualifying pair already separates on the all-zero virtual path, hence the equal first/ever columns. The specific qualified BB72 batch separated none of the 32 pairs, yet returned the target class on **14/32**. Logical success can use a representative that does not require separating the particular pair. [Action and activation rates](native.csv) · [Timing](timing.csv) · [Class/leader outcomes](outcomes.csv)

Across the *whole* IID population the fractions returning the correct class were as follows. Randomized results average the recorded seed panel. These percentages answer a different question from the conditional split table.

| Code | BPGD | Beam | aSCED | Relay | PriorTilt |
|---|---:|---:|---:|---:|---:|
| Bell state | 48.8% | 97.8% | 62.0% | 100% | 76.8% |
| Cube state | 89.8% | 100% | 96.0% | 100% | 98.2% |
| Toric state | 87.5% | 100% | 94.5% | 99.9% | 97.6% |
| Encoded toric | 82.0% | 91.0% | 85.1% | 91.0% | 88.5% |
| Steane | 94.3% | 90.9% | 94.3% | 90.9% | 90.9% |
| BB72, challenge fraction | 37.5% | 0% | 43.8% | 100% | 47.7% |

## Matched directions and the finite update horizon

At the end of a failed PriorTilt root, clone all V2C messages. Fix the first two enumerated leaders in the evaluated class. Give one clone the field d/‖d‖ and another |d|/‖d‖. Both fields have identical support and Euclidean norm. Equal leader weights guarantee d·|d| = 0. The aligned field immediately changes the pair log odds by ‖d‖. We also ran the opposite orientation, three amplitudes (0.25, 1, 4), a zero field, one-site fields, and the actual first PriorTilt offset. We held each field constant for 20 sweeps and marked the *first* valid candidate. Continuation after a first match is used only for belief diagnostics. A native PriorTilt round changes field after five sweeps. Holding it fixed longer is a counterfactual.

| Problem | Balanced, norm 1, valid by 5 / 20 | Aligned, norm 1, valid by 5 / 10 / 20 | Aligned, norm 4, valid by 5 | Soft +1 on Beam’s site, valid by 5 / 10 |
|---|---:|---:|---:|---:|
| Bell state | 0 / 0% | 72.6 / 72.6 / 72.6% | 72.6% | 72.6 / 72.6% |
| Cube state | 0 / 0% | 98.8 / 98.8 / 100% | 100% | 0 / 68.2% |
| Toric state | 0 / 0% | 86.5 / 98.6 / 100% | 100% | 0 / 81.6% |
| Encoded toric | 0 / 13.0% | 69.6 / 78.6 / 93.1% | 93.7% | 0 / 84.2% |
| BB72 challenges | 0 / 0% | 0 / 90.6 / 90.6% | 90.6% | 0 / 0% |

On BB72 the norm-one aligned field changes the exact pair odds on **32/32** cases at entry, solves **0/32** by sweep five and **29/32** by sweep ten. The latter 29 also have the correct class. A norm-four field reaches 29/32 by sweep five. In contrast, the same selected Beam qubit can be physically fixed and both branches checked out to 20 sweeps without producing a valid word on any of the 32 cases. This comparison isolates a real horizon and direction effect. It does not estimate the performance of a deeper BB72 tree. [Soft-field horizons](horizons.csv) · [Warm-start hard-pin horizons and work](pin-horizons.csv)

**A concrete trace.** On cube syndrome `3c` the leaders differ on sites 0, 5, 8 and 11. Beam picks site 0. PriorTilt’s gate contains exactly those four sites. A norm-one aligned field changes a 50:50 pair into **88.1:11.9** under the effective prior (log odds 2). BP’s factorized log odds are 2, 6 and 14 at sweeps 1, 2 and 5. The first valid word appears on sweep 4. The equal-norm balanced field leaves both the exact odds and factorized log odds at 50:50 through sweep 20 and never produces a valid word. The growing factorized score under a fixed field illustrates why it should not be interpreted as the posterior probability of the physical pair. [Cube trace archive](cube-0.06.jsonl.gz)

On BB72 syndrome `000004b001`, six sites distinguish the two leaders. Beam picks one of them (66). PriorTilt’s first realized field changes two of the six, but their projections cancel. Its round-end **belief** log odds nevertheless reach 1.101. The next round’s effective-prior log odds are −4.402 and the round-end belief log odds are −11.336. Zero direct projection on a pair leaves room for indirect BP feedback through other sites. The aligned norm-one probe on this case produces its first correct word at sweep seven. [BB72 trace archive](bb72-0.06.jsonl.gz)

### How much can a decoder do without the leaders?

We selected the two qubits with smallest absolute Beam cumulative score and assigned unit-norm fields with equal or opposite signs. No true error, logical label, or pair support enters this selection. On the cube, opposite signs give **58.5%** valid by sweep five versus **0%** for equal signs. At ten sweeps the comparison is **98.8% versus 14.6%**. On the toric state the five-sweep result reverses to **0% versus 30.0%**; by twenty sweeps it is **55.8% versus 47.8%**. On the encoded torus the corresponding *correct-class* rates are **0% versus 26.9%** at five and **39.1% versus 35.9%** at twenty. Ranking two useful qubits does not tell the decoder whether their signs in a competing pair agree. The deployment horizon changes which direction wins.

The first-split branch experiment uses each chosen bit in both directions, inherits the canonical edge messages, and chooses the lightest valid returned word, preferring branch zero at equal weight. On cube the cumulative, signed-window, uniform-random and oracle pair-cut choices give **94.0%, 94.0%, 55.0% and 98.8%** correct by five sweeps per child. On the encoded toric code they give **73.1%, 69.3%, 10.0% and 83.7%**. The oracle maximizes the fraction of tied pairs separated; on the toric state it achieves **87.0%**, below Beam’s **94.0%**. Even an exact best single-bit separator optimizes a different objective from finite-horizon decoding. The two-branch experiment has a different stopping rule and budget from native first-convergence Beam. [Label-blind fields](blind.csv) · [Individual child outcomes](pin-branches.csv.gz)

### An exactly solvable control for PriorTilt

For an odd Bell check, the two one-fault alternatives are equally likely. On its two sites the stalled root posterior LLRs are zero, the outgoing messages equal the channel LLR L, and both sites pass the native gate. The two possible first-round offsets are 0 and −0.8L. With independent ideal Bernoulli choices of probability π = 0.1, the chance that the two offsets differ is **2π(1−π) = 0.18**. If there are m odd checks, every pair must be resolved to match the full syndrome. In this round the chance is **0.18ᵐ**. On the first sweep, the incoming messages still use the old prior and both sites make the same hard decision. On the second sweep, unequal offsets give opposite posterior signs. We verified for every nonzero Bell syndrome and all four realized seed streams that the round converged exactly when every odd check had unequal offsets. The finite indexed random streams need not reproduce the ideal probability exactly. [Verification by number of odd checks](bell-round-one.csv)

A graph-aware, label-blind rule identifies the two identical columns of each odd check and gives them opposite signs, using total norm one. All **4,032/4,032** syndrome/permutation trials converged in one sweep, including all 64 trials with six simultaneous ambiguities. Alternating signs in index order also appears perfect in the original adjacent-column layout. In randomly permuted order with m odd checks, only 2ᵐ of the choose(2m,m) balanced sign assignments give opposite signs on *every* pair. With three odd checks the theory predicts 40%; we observed **486/1,280 = 38.0%**. With six we observed **2/64**, compared with a prediction of 6.93%. The structural rule survives relabeling because it uses the check columns. Its derivation assumes independent Bell checks. [Relabeling trials](bell-relabel.csv)

### Relay separates pairs through feedback inside the leg

We cloned the state at entry to the first Relay leg. One run used its actual fixed vector of memory strengths γ and recomputed the effective prior every sweep. A second froze the entire first effective prior while keeping the same reset messages. Their first sweep was checked for agreement. A third averaged γ with its image under an involution exchanging the two leaders. On each selected exchange this last field preserves the permutation at every update. The table uses the *same* stalled, tied first pairs admitting a tested exchange for all three arms.

| Code | Dynamic field splits pair by 5 | Frozen entry splits pair by 5 | Correct by 5, dynamic / frozen / exchange-averaged |
|---|---:|---:|---:|
| Bell state | 100% | 100% | 87.5 / 100 / 0% |
| Cube state | 100% | 25.8% | 90.3 / 25.8 / 39.0% |
| Toric state | 100% | 61.6% | 55.7 / 16.8 / 0.1% |
| Encoded toric | 100% | 63.3% | 51.0 / 17.0 / 0% |

Every exchange-averaged run preserved the selected pair’s score equality, yet **39.0%** of cube draws were solved within five sweeps on this cohort. A symmetric valid hard word, possibly a different representative, can recover the state. On cube syndrome `3c`, Relay enters with zero projected field and zero projected belief. Across the next three sweeps the effective-field projections are **−1.501, −0.359, −1.554**, and the corresponding belief projections are **−1.501, −3.200, −5.113**. The projection appears *after* entry. It is therefore insufficient to model Relay by a single tilt chosen at the start of each leg. [Feedback ablation and denominators](relay-feedback.csv)

## Transfer to the circuits where Beam and PriorTilt were benchmarked

We used the archived memory-X circuits for BB144 [[144,12,12]], BB70 [[70,6,9]] and GB102 [[102,22,9]], with 8,784, 3,850 and 6,528 binary DEM mechanisms, respectively. Here qubit localization becomes **fault-mechanism** localization. We used the source-configured first Beam level (40 root sweeps, original degree filter and node-zero initialization, 30 sweeps per child) and the first PriorTilt round (60 root sweeps, six sweeps with the released first-phase coefficients for that code/rate). Both stop on a valid output. These truncations measure the intervention at its first opportunity. The published decoders permit additional branches and rounds. [PriorTilt paper](https://arxiv.org/abs/2611.13373)

At p=0.001 we found 12 certified equal-posterior leader sets per circuit. Each pair of candidate two-fault paths has the same detector and observable signatures. We enumerate all one- and two-fault competitors for each selected signature and compare exact odds as rational numbers derived from the DEM probabilities. The cube of the largest single-fault odds lies strictly below the leading pair’s odds, excluding three or more faults. The discovery procedure favors pairs sharing a detector; it is a challenge set. All **36/36** clean cases returned the correct observable in both roots. A certified physical tie alone does not predict intervention activation.

At the highest published rates for these codes we selected 12 clean witnesses per code anew and generated eight independent backgrounds per witness, conditioned on the four distinguished sites being unoccupied. Both alternatives receive the same background. This preserves their exact likelihood ratio and observable class. Other configurations can now lead their class, and the background can contain additional ambiguities. The counts below describe 96 challenges per circuit. Each policy’s denominator is its own number of stalled roots.

| Circuit and rate | Beam pins a planted carrier / Beam stalls | Tilt gate intersects pair / Tilt stalls | Actual tilt field splits pair / Tilt stalls | Valid by 6 extra sweeps, native tilt / zero / aligned / balanced |
|---|---:|---:|---:|---:|
| BB144, 0.005 | 5/89 | 68/87 | 44/87 | 0 / 0 / 0 / 0 out of 87 |
| BB70, 0.002 | 4/15 | 12/12 | 8/12 | 2 / 1 / 0 / 0 out of 12 |
| GB102, 0.002 | 3/11 | 4/5 | 4/5 | 0 / 1 / 1 / 1 out of 5 |

On BB144 the gate covers only **0.69%** of mechanisms on the average activated trial. It touches the planted pair in **78.2%** and splits it in **50.6%**, without a single six-sweep convergence. Beam returned the correct observable on **11/89** stalled roots after its first branch level. These experiments identify what happened to one known pair. They give neither an IID logical error rate nor a ranking of full-budget circuit decoders. In particular, an action elsewhere can address a more consequential fault in the background. [Per-trial circuit results](circuit.csv) · [BB144 effective-field traces](circuit-BB144-background.json)

## Interpretation

The strongest transferable quantity in this study is the *reliability ranking* on stalled code-capacity roots. Beam’s cumulative score beat the terminal absolute LLR on cube, both toric constructions and BB72. PriorTilt’s eligible set achieved full carrier recall on the three stabilizer-state cohorts while admitting very different fractions of each graph. Its first realized direction often preserved a pair that the gate had located. Gate precision, direction and response time therefore deserve separate measurements.

A rule that generalizes exactly within this study is to orient verified exchange partners oppositely on independent Bell components. On larger graphs, blindly opposing the two highest-ranked qubits changed from helpful to harmful at five sweeps depending on the code. The cube experiments instead support a narrower mechanism: preserving a specific graph exchange guarantees equality of its two factorized scores; removing the exchange permits resolution, with a response that depends on update history and the other ambiguities. BB72 and BB144 show why a universal decoder improvement does not follow from pair separation alone.

The full records retain every syndrome or sampled challenge, the score windows, masks and candidates, the per-sweep Relay fields, PriorTilt fields and belief histories, and the matched perturbation outcomes. Each aggregate names its denominator. The reproduction instructions describe the budgets, file formats and verification checks. [Reproduction and data index](README.md)
