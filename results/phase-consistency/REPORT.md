# When representative ambiguity makes phase decoding difficult

**A code-capacity study of independent marginal readout, logical risk and finite-horizon BP interventions**

A posterior can identify the correct logical class with certainty and still give poor instructions for assembling one physical correction. The independent-marginal consistency deficit gives this difficulty an operational unit. A deficit of five bits means that independent draws of the marginal bits need **32 complete proposals on average** to produce a word in the specified target set.

For BP interventions the answer depends on the update rule. On disjoint balanced modules, each additional module adds exactly one targeted pin and either three or five deficit bits. Under ordinary phase noise, a higher deficit can correspond to *less* Beam work. Two syndromes of the same stabilizer state even agree in deficit, entropy, total correlation and exact-mode repair distance, yet one admits **zero of 18** single-coordinate warm rescues and the other **seven of 18**. Both statements hold with zero logical uncertainty.

### Study population

All runs use perfect syndrome measurements, phase errors and the parent CSS matrices $H=H_X$, $G=H_Z$. The seven exhaustive cases supply every achievable syndrome at each of $p=0.02,0.06,0.10$. The larger natural-noise samples use independent BSC draws at the same rates. All 82,080 natural decoder outcomes were newly executed.

| Codes | Natural phase experiments | Additional uses |
|---|---|---|
| Six Bell pairs $[[12,0]]$, cube sphere $[[12,0]]$, toric stabilizer state $[[18,0]]$ | All 64, 128 and 1,024 syndromes per rate | Erasure calibration, equal-score search |
| Color $[[7,1,3]]$, toric $[[18,2,3]]$, HGP $[[18,8,2]]$, exploratory BB $[[18,4]]$ | All 8, 256, 32 and 128 syndromes per rate | Exact logical-risk control |
| Toric $[[32,2,4]]$ | 128 draws per rate, exact posterior on each sampled fiber | Transfer across distance |
| Toric $[[50,2,5]]$, $[[98,2,7]]$ | Structural experiments | Packing and support-rank laws |
| BB $[[72,12,6]]$, Gross $[[144,12,12]]$ | 256 draws per code and rate, observed logical outcomes | Published matrices, verified balanced modules, large-code BP diagnostics |

BB18 uses the bivariate-bicycle construction on a $3\times3$ torus. Its distance was not needed for this study. The HGP and BB18 rows are distinct constructions. Native SPA, BPGD, Beam, PriorTilt, Relay and four-path aSCED were run on all ten natural-noise codes. Min-sum baselines, update ablations and all-coordinate oracles supplement the module experiments. The [reproduction manifest](MANIFEST.md) identifies the exact source revisions, matrix hashes, configurations, seeds, data and commands.

## What the deficit measures

For a syndrome $s$, choose a posterior $q$ supported on an affine target $F$. Set $m_i=\Pr_q(E_i=1)$, form its product distribution $Q$, and define $A=Q(F)$ and $D=-\log_2 A$. Repeated independent complete proposals have $\Pr(T>R)=(1-A)^R$ and $\mathbb E T=2^D$. This statement concerns a proposal generator with a validity check. A deterministic BP update follows a different process.

* **D_ind_syndrome_exact** uses the physical BSC posterior given $s$, and targets $He=s$. For $k=0$ this is the successful-correction set.
* **D_ind_class_exact** uses the posterior conditional on $s$ *and* its maximum-mass logical class $c_\star$, and targets precisely that affine stabilizer coset. Exact rational class mass breaks numerical ties, then the lexicographically first packed logical label wins an actual tie. The row constraints are $H$ augmented by logical-X pairings. Their null space contains the phase stabilizers and has dimension $\operatorname{rank}G$, hence equals their row space.
* **D_ind_syndrome_bp** uses a specified BP belief state and targets $He=s$. The small exhaustive records use the first valid SPA readout or the 50-sweep cap. A separate five-sweep score is stored for toric distance four. Large BB uses a five-sweep bound and sampled product acceptance. Every stratum names its score and horizon.

Let $H_L=H(C\mid s)$, $H_D=\sum_c\pi_c H(E\mid s,c)$, and $H_{D,\star}=H(E\mid s,c_\star)$. The entropy chain rule gives $H(E\mid s)=H_L+H_D$. For the *same* $q,F$, total correlation equals $\mathrm{KL}_2(q\Vert Q)=\sum_i h_2(m_i)-H(q)$. Restriction and renormalization of $Q$ on $F$ give

$$\mathrm{TC}(q)-D=\mathrm{KL}_2(q\Vert Q(\cdot\mid F))\geq0.$$

If a marginal-mode word violates a parity constraint, the independent product gives that constraint acceptance at most one half. The parity of the coordinatewise modes has probability $(1+\prod_i |1-2m_i|)/2$ on the participating bits, including ties. Thus an invalid mode implies $D\geq1$. The uniform distribution on $\{000,111\}$ has $D=2$ and a valid all-zero tie readout.

Enumeration checked both targets and the entropy/KL identities on 4,920 exhaustive rate–syndrome records. A second packed calculation summed $2^{17}$ words for each of 262 distinct observed distance-four rate–syndrome pairs, and agreed with an independent small-torus enumerator in 20 comparisons. A Fourier parity sum cross-checked tractable small fibers. Single-check acceptance provides a lower bound on $D$; summing negative log acceptances is valid for checks with disjoint variable supports. All reported ranks and coset checks use GF(2).

For BB18 syndrome **a701** at $p=.06$, the MAP class has mass .8141. Its class-conditioned deficit is only .00367 bits. The exact syndrome-only deficit is 1.48235 bits. After 50 failed SPA sweeps the BP-belief syndrome deficit is 7.76689 bits. The selected-class entropy is .00639 bits, while the class-averaged representative entropy is .42738 bits. Applying a .99 logical gate excludes this example.

## Flagged erasures and structural cost

With known-zero outside coordinates eliminated, a uniform flagged erasure has a uniform posterior on a translate of $K=\ker H_\Omega$. Write $\nu=\dim K$, let $U$ be the union of kernel supports, and put $b=|U|-\nu$. Each coordinate in $U$ is fair by pairing words with a kernel translation. All other coordinates are forced. The product distribution assigns equal mass to $2^{|U|}$ words, of which $2^\nu$ are valid. Consequently **$D=\mathrm{TC}=b$**. For a fixed syndrome, deterministic tie rounding either succeeds or fails. Its $2^{-b}$ success rate averages over the achievable random syndromes.

Peeling only removes forced sites. Its residual core $C$ contains $U$ and preserves the kernel dimension. Hence $\operatorname{rank}H_C=|C|-\nu=b+|C\setminus U|$. A fixed BP tie readout on the core succeeds on a fraction $2^{-\operatorname{rank}H_C}$ of random syndromes. On nested supports, projecting the enlarged kernel onto its newly available sites has the old kernel as its kernel; each added independent freedom needs at least one newly ambiguous coordinate. Thus $b$ is nondecreasing. A complete stabilizer support contributes a kernel vector covering its sites, so generator unions have $C=U=\Omega$. Phase correctability requires $\nu=\operatorname{rank}G-\operatorname{rank}G_{\bar\Omega}$, which the experiments check individually.

We tested 584 supports; all achievable syndromes were enumerated on the 349 supports of size at most ten. Ten supports had globally forced sites that peeling left in the core. The larger-support evidence comes from exact ranks. For three disjoint Gross modules, one of 100,000 actual product draws satisfied the original checks. The exact deficit is 15 bits and the draw-based 95% interval is 14.13–21.91 bits. At three toric distance-five modules, 194 of 100,000 draws passed, compared with 195.31 expected. Eight fixed-syndrome cases also used 5,000 independent sequences each to test geometric survival.

![Direct product acceptance on parent-code modules, and coupled local-controller completion. Crosses give the frozen independent-module prediction from the measured single-module CDF.](structures/calibration.png)

## Balanced modules and finite BP updates

Every active restricted $H$ row in these modules is a two-variable parity check. The connected check graph has kernel spanned by the all-ones word. Selecting a syndrome with two weight-$w/2$ complements retains an entire fiber of the $p_0=0.1$ BSC. Both representatives have posterior $1/2$. The selected distribution is uniform over balanced patterns and the original positive prior $\lambda=\log 9$ is conditionally matched. The cube and toric modules have graph $C_4$ with half-pattern orbit sizes 4 and 2. Both published bicycle modules have graph $K_{3,3}$ with orbit sizes 18 and 2.

For flooding SPA or unnormalized min-sum these degree-two checks copy a signed incoming message. Gauge by $g_i=(-1)^{e_i}$ for either syndrome solution. With degree $d$ and balanced $g$, the total gauged outgoing message $V_t$ starts at zero and obeys $V_{t+1}=d\lambda\sum_i g_i+(d-1)V_t=0$. The gauged posterior LLRs also sum to zero. A valid hard word requires their signs all agree weakly. This forces all to vanish, at which point a constant raw tie word violates the balanced syndrome. Exact rational short traces and independent floating updates reproduced the trap. Persistent layered min-sum instead reached validity for 2/6 square patterns and 8/20 bicycle patterns within 12 passes. On the bicycle the forward order hit all eight on pass three; reversing the order gave four hits on pass one and four on pass four.

Packing disjoint **check neighborhoods** yields independent modules and certified zero logical uncertainty. At fixed graph and $M$ active modules, $H_D=M$, $D=(w-1)M$, and the mean independent proposal count is $2^{(w-1)M}$. A serial policy that pins one bit in an unresolved module and peels it needs exactly $M$ actions. Either bit value works. With $L$ modules independently activated with probability $q$ and a revealed mask, $M\sim\mathrm{Binomial}(L,q)$, $\mathbb E H_D=Lq$, and ideal plain BP fails with probability $1-(1-q)^L$. For example, at $L=6,q=.25$ the observed failure frequency was .8250 against .8220 predicted. Given $M\geq1$ baseline failure saturates.

A module-local clipped BP controller with fresh independent fields $\pm3\lambda$ per site preserves existing trajectories when extra modules are added. Coupled prefixes were checked bit for bit. For identical independent modules frozen on first success, completion by $t$ has probability $F(t)^M$. Without freezing, the hard words must be valid simultaneously. In 128 streams on four Gross modules at sweep 24, 8 had hit every module at least once, 3 had ever been simultaneously valid and 2 were valid at that sweep. This controller is an ablation. Its prefix result requires separate random streams, local state and a fixed update horizon. [Structural data and schedules](structures/README.md)

## Bias, coverage and native rescue

Recover a representative $e$ from the observed syndrome. For the balanced pair, $\Sigma=gg^\top/4$. A prior field $o$ changes the log odds of $e$ versus its complement by $A=g^\top o$, hence $L_i^{\mathrm{exact}}=g_i A$. Any nonzero $A$ gives valid exact rounding. The experiments checked 260 fields across all balanced patterns. For two modules, the same total response $\sum_j A_j^2/4=2.25$ gave different outcomes. Concentrating the field on one toric module left the pair unresolved. Covering both reached joint validity at sweep two. Both fields left the bicycle pair unresolved at sweep 12.

For the $K_{3,3}$ bipartition all nine check syndromes are one. Initialize the outgoing messages at $+\lambda$ **before** applying the field. At the first check sweep $t=0$, the uncontrolled posterior is $-2\lambda$; the scalar recurrence gives $L_t=-2\lambda(-2)^t$. A time-dependent field of sup norm $\delta$ gives $\|\Delta v_{t+1}\|_\infty\leq\delta+2\|\Delta v_t\|_\infty$ and $\|\Delta L_t\|_\infty\leq\delta+3\|\Delta v_t\|_\infty$. Starting at zero perturbation yields bounds $\delta(2^t-1)$ and $\delta(3\,2^t-2)$. If $\delta<2\lambda/3$, the raw signs stay uniform and every readout fails. A single-site field $\lambda/4$ selects a valid exact mode immediately. Both static and alternating fields stayed trapped under ideal BP, including all nine rationally checked sweeps. Above the bound the inequality gives no prediction.

| Native run on one balanced module | Toric $C_4$ | BB72 $K_{3,3}$ | Gross $K_{3,3}$ |
|---|---:|---:|---:|
| SPA / flooding min-sum | 0/24 each | 0/80 each | 0/80 each |
| BPGD finite clamp | 24/24 | 0/80 | 0/80 |
| Beam | 24/24 | 80/80 | 80/80 |
| PriorTilt, four indexed seeds | 90/96 | 0/320 | 0/320 |
| Relay, four indexed seeds | 96/96 | 320/320 | 320/320 |
| aSCED, full-graph prior-floor adaptation | 2/6 | 0/20 | 0/20 |

Across packed native runs on toric distance five, one through four modules of a fixed orbit took Beam 12, 21, 42 and 61 summed sweeps. The other orbit took 11, 22, 42 and 61. BPGD resolved one and two toric modules and failed at three and four under its cap. On Gross, Relay resolved both four-module orbit cases on 15/16 seeds each. For the bipartition orbit its mean capped sweeps grew from 16.8 at one module to 25.4 at four. On one Gross prefix the full-graph aSCED adaptation failed at one module, returned a correct supported word at two and three, and failed at four. This controller evaluates virtual checks on the full graph. These are observations on chosen prefixes with fixed local orbit.

The single-module counts enumerate four generator rows and balanced physical patterns, including complements. Each binary run represents one of 12 unique toric or 40 unique bicycle generator/syndrome cases per code. aSCED used one generator, four virtual-check paths and strictly positive Pauli priors, with $10^{-12}$ outside-support floors. Its outputs were checked on the full original graph.

The BB72 audited case shows the work behind these fractions. Beam used one exact pin, 12 summed sweeps and 420 directed edge updates. BPGD used five effective clamps, 30 sweeps and 1,080 updates. PriorTilt made 24 site changes on six distinct sites in eight rounds and 1,800 updates. Relay succeeded in 11 sweeps and 396 updates. Differential replay shows this Relay implementation carries posterior beliefs into each leg while reinitializing variable-to-check messages from the original prior. PriorTilt carries messages and replaces offsets. [Native work traces](work-audit/README.md)

## Choosing a qubit and propagating the change

Beam selects the smallest $|\sum_t L_{it}|$ on its root min-sum trajectory, with first-index tie breaking. PriorTilt marks sites whose **signed** last-five-sweep sum is strictly below $2\lambda$. Eligibility can be empty. The signed-window minimum is an explicitly introduced ranking surrogate. For the causal comparison we froze the same ten-sweep Beam state, enumerated every candidate coordinate and both exact pin values, and used identical warm propagation and stopping across selectors. Utility at horizon $h$ means that at least one of the two branches reaches a valid word within $h$ child sweeps. The oracle compares all coordinates in hindsight.

On each bicycle family, the matched-cardinality Beam and PriorTilt sets on that same history agreed on every nonempty case. In 72/80 single-module records both selected two coordinates; in the eight bipartition records the eligibility set was empty. Among the nonempty sets, all selected sites were in the ambiguous module, **zero** yielded a one-sweep rescue and **all** yielded a two-sweep rescue. In the mixed balanced-plus-clean experiment the two rules localized the active module whenever eligible. The Beam point selector localized it on all 20 records. On the torus one child sweep sufficed. On BB72 and Gross an indexed random coordinate gave one-sweep rescue on 47/80 and 55/80 single-module records, respectively, and a hindsight choice gave 72/80 on each. A successful location, a useful finite-horizon action and an effective native controller are three distinct observations.

![Native survival and one-sweep coordinate utility. Each child starts from the same frozen root. The coordinate oracle uses all observed action outcomes.](interventions/interventions.png)

The named LP16 fixture was unavailable in the inspected repositories. We searched five available small fixtures and tested every coordinate on 1,097 stalled syndrome cases. On the toric stabilizer state at $p=.10$, packed syndrome IDs **0002** and **0004** have the same exact weight spectrum, sorted marginals, $H_D=2.15581175$, $D=6.88128303$, $\mathrm{TC}=7.18451211$ bits, and exact-mode repair distance three. Starting at the 60-sweep SPA state, subtracting $2\lambda$ at one site and allowing 12 warm sweeps rescued 0/18 versus 7/18. Reversing check order preserved the counts. Independent float64 and extended-precision replays reproduced both counts. The two syndrome-colored Tanner graphs are nonisomorphic. This pair rules out a general determination of intervention utility by those static scalars. [Score sets, pair traces and conventions](interventions/README.md)

## Natural-noise cutoffs and logical risk

We defined a stratum by a fixed bit interval $[a,b)$ on one specified score and an optional exact gate $\pi_\star(s)\geq1-\epsilon$. Both depend only on the syndrome and declared channel, so the selection factor cancels in $P(E\mid s,\mathrm{selected})$. Small-code rates use exact original BSC syndrome mass and renormalize within the selected set. Sampled toric distance-four rows instead estimate channel mass by draw frequency, with exact class probabilities given the drawn syndrome. Published BB outcomes use the actual held-out physical-error class; their full-code logical confidence is unknown.

The toric stabilizer state gives an exhaustive within-code test. For deterministic Beam at $p=.06$, $T$ counts summed sweeps to a returned syndrome-valid word, with no hit assigned $T=\infty$. The work column is $\mathbb E[\min(T,90)]$ and censored runs remain in its denominator. Quantiles describe the weighted fixed-syndrome variation. There are no samples in the $[1,2)$ band.

| Deficit in bits | Channel mass | Mean capped sweeps | 10th–90th percentiles | No valid word by cap |
|---|---:|---:|---:|---:|
| $[0,0.5)$ | 84.46% | 1.66 | 1–3 | 0% |
| $[0.5,1)$ | 1.27% | 24.08 | 6–53 | 3.63% |
| $[2,4)$ | 9.21% | 10.29 | 2–17 | 0% |
| $[4,8)$ | 4.58% | 27.38 | 6–52 | 4.05% |
| $[8,16)$ | 0.48% | 42.43 | 23–73 | 7.65% |

The reversal from 24.08 to 10.29 is an exact population result for this decoder. Four-seed stochastic runs also showed substantial between-instance spread. In the $[0.5,1)$ band PriorTilt’s between-syndrome standard deviation of seed means was 16.13 sweeps; its root-mean-square within-syndrome seed deviation was 7.69 sweeps. A seed-noise correction estimated 15.67 sweeps of between-syndrome variation.

At $p=.06$, tightening the Beam gate from all syndromes to $\pi_\star\geq.99$ retained 45.31% of the toric distance-four draws and 32.86% of the exact BB18 channel mass. Expected valid wrong-class output fell from 11.82% to 0.40% and from 22.67% to 0.08%, respectively. Beam returned syndrome-valid words on all these distance-four draws. Strong gates can empty an entire code-rate cell, as for HGP18 at $p=.06$. Survival against summed sweeps and observed wall time is tabulated separately. [Conditional results and denominators](evaluation/gates.csv.gz)

![Beam survival in the occupied upper deficit bands. Work is summed over explored branches. Wall time is the observed CPU pipeline time and unresolved runs remain failures.](evaluation/natural-survival.png)

## Held-out prediction and transfer

We predicted a fixed instance’s restricted mean work divided by the decoder’s own cap. Separate fits target validity, correct logical return and baseline failure. A valid terminal output of the wrong class has no correct-return hit. Exact targets integrate the returned logical class probability. Weights use the selected physical distribution in each code–rate cell. The decoder-specific ridge fits use a fixed penalty and training-only standardization. Bins and budgets were fixed before evaluation. No monotonicity constraint was fitted.

Basic controls are $p$, code length, syndrome weight per qubit and logical risk; within-family fold models also include code identity. The early-response features come from a fixed five SPA sweeps on every input: residual syndrome weight, marginal minority mass and the disjoint-check BP-belief bound. The stopped-state BP deficit is a retrospective diagnostic. The four grouped folds keep all noise-rate occurrences of a syndrome together, or all syndromes sharing a three-round syndrome-colored graph fingerprint together. That fingerprint can group multiple orbits. Distinct holdouts address geometry, size, rate and family.

| Held-out design, ungated | Basic | + class deficit | + class entropy | Basic + early response | + class deficit and response |
|---|---:|---:|---:|---:|---:|
| Graph-fingerprint groups | .0699 | .0384 | .0325 | .0292 | .0277 |
| Leave one exact code out | .0649 | .0321 | .0278 | .0226 | .0219 |
| Leave one rate out | .0397 | .0214 | .0224 | .0156 | .0145 |
| Stabilizer states to encoded codes | .0717 | .0362 | .0349 | .0337 | .0313 |
| Toric distance three to four | .0373 | .0210 | .0288 | .0133 | .0146 |
| Surface fixtures to BB18 | .0310 | .0534 | .0709 | .0291 | .0281 |

Entries are held-out mean squared errors for capped work to validity, aggregated by held-out physical mass within code-rate cells across the six decoders. Entropy here is $H_{D,\star}$. On the graph holdout entropy alone added to controls helped more than the class deficit, while the family-transfer comparison reversed both gains. At the .99 confidence gate, graph-group MSE fell from .0483 for controls to .0270 with the class deficit and .0219 with deficit and response. For the four intervention decoders after native root rejection, the same gated comparison was .0291, .0284 and .0251. At the .99 gate class entropy with basic controls had graph-group MSE .0198. For ungated SPA syndrome failure, controls, added class deficit and deficit plus response gave Brier scores .1687, .0866 and .0602. For Beam the same scores were .00183, .00182 and .00184. The best predictor depends on the decoder and the outcome. The data support predictive association for selected populations and reject a universal monotone, homogeneous cutoff.

![Weighted within-band variation, effect of the logical gate and held-out Beam predictions. Error bars in the left panel are syndrome quantiles.](evaluation/natural-strata-gates-transfer.png)

## Published BB outcomes and decision

At $p=.06$, the following estimates come from 256 physical draws for each published BB code. PriorTilt and Relay ran four indexed seeds per draw. Each entry gives percentages of **syndrome-invalid / valid wrong class / valid correct class**. A successful correction can differ from the sampled error by any phase stabilizer.

| Decoder | BB72 | Gross144 |
|---|---:|---:|
| SPA | 12.5 / 13.7 / 73.8 | 11.7 / 2.3 / 85.9 |
| BPGD | 11.3 / 13.7 / 75.0 | 13.3 / 2.0 / 84.8 |
| Beam | 57.4 / 1.6 / 41.0 | 75.8 / 0.0 / 24.2 |
| PriorTilt | 12.5 / 28.5 / 59.0 | 40.5 / 2.1 / 57.4 |
| Relay | 21.4 / 9.9 / 68.8 | 33.6 / 0.6 / 65.8 |
| aSCED | 9.0 / 14.8 / 76.2 | 11.3 / 3.1 / 85.5 |

Beam resolved every isolated bicycle module but exhausted its specified natural-noise search budget frequently. These are results for the recorded decoder configurations. The SPA syndrome-invalid 95% Wilson intervals were 9.00–17.11% on BB72 and 8.33–16.24% on Gross. Full-code, within-class degeneracy on these two published BB codes remains unmeasured under unrestricted BSC noise. Learning early-response features on the small codes reduced published-BB held-out work MSE from .1869 to .1263 against rate, length and syndrome weight alone, with no logical-confidence gate.

**Online cost.** At $p=.06$, the paired median Gross CPU time was 0.362 ms for native SPA, 1.409 ms including an independently executed five-sweep diagnostic and disjoint-check bound, and 28.762 ms including 2,048 product proposals. On 63/256 Gross shots there were zero accepted proposals. The two-sided 95% binomial interval then gives $A\leq.00180$ and $D\geq9.12$ bits, with unbounded upper endpoint. These costs describe the recorded CPU pipeline, including duplicate sweeps. The pilot had two available logical CPUs and no GPU. The campaign timings precede a numerical guard for very confident finite LLRs. Replaying the guard on stored cases preserved the bounds and incurred additional overhead. A forced opposite bit at finite LLR 1000 now evaluates to 1442.70 bits. [Costs and sampling intervals](evaluation/cost-and-uncertainty.md)

**Recommendation.** Use the exact, unnormalized class-conditioned deficit in bits when the question is how costly it is to assemble a representative independently inside the selected class. State the class confidence beside it. For balanced revealed modules use module count for serial hard-pin cost, and record per-module projected field, coverage, first valid time and loss of validity for distributed control. For ordinary phase noise, condition on code, noise and decoder, then add a short BP response when estimating work. Keep the raw conditional curve and within-bin spread visible. The measured CPU overhead supports using these diagnostics for characterization; an online speed improvement requires a paired test of a controller that actually changes its work. Full-code BB confidence certification, a universal cross-family cutoff and extension to circuit-level detector models remain open.
