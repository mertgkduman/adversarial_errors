# A replayable stress channel for depolarizing BP decoding

**Perfect syndrome measurements, eleven CSS code instances, and an independent search on the published BB72 and Gross144 codes.**

A naturally drawn syndrome can defeat a tuned collection of symmetric BP updates and still admit a correct answer from an intervention decoder. How often that happens depends strongly on the code and on how the syndrome was drawn. At 6% depolarizing noise, Beam correctly decoded **41 of 41** Gross144 planted half-stabilizer draws that defeated the symmetric screen. It correctly decoded **0 of 13** independently sampled natural stress draws at the same rate. Joint four-state aSCED recovered one of those thirteen.

### Operational definition

Each qubit independently has probabilities $(1-p,p/3,p/3,p/3)$ for the identity and the three nonidentity Paulis. We measure both CSS check sectors perfectly. For each code and rate, let $B_p(s)=1$ if every tested symmetric setting fails to produce an original-syndrome-valid word within its declared horizon. The stress channel draws from

$$P_{\mathrm{stress}}(e)=P_p(e)\,\mathbf{1}\{B_p(S(e))=1\}/P_p(B_p(S)=1),$$

when the denominator is positive. The selection only needs the syndrome, code and noise rate. Consequently the physical and logical posteriors given an admitted syndrome are the original depolarizing posteriors. The simulator uses the sampled error privately to score corrections. It counts any stabilizer-equivalent output as logically correct. An invalid syndrome and a valid wrong logical class are recorded separately.

The screen tests seven homogeneous flooding settings in **joint four-state BP** and the same seven in **binary CSS-sector BP**. Each sector uses the matched component rate $2p/3$. Joint BP retains the on-qubit X/Z correlation. Sum-product uses damping 0, .2 or .5. Min-sum and normalized min-sum (scale .75) each use damping 0 or .3. Two additional binary implementations use the survey's paper SPA and min-sum conventions. Each elementary setting gets 50 sweeps for BP4 or up to 50 per binary sector. A final deterministic rule accepts if X and Z succeed even under *different* binary settings. These give 16 elementary settings and one derived readout.

Separately, we tuned the deployed elementary setting for validity on 96 independent training draws per code and rate, breaking ties by executed work and then fixed setting order. On 8,448 held-out draws, default BP4 SPA produced 1,033 invalid and 582 valid-wrong outputs. The selected setting produced 811 invalid and 733 valid-wrong outputs. Selecting settings with the test syndrome's hash fold excluded from training gave 818 invalid and 726 valid-wrong. The stress screen includes every setting irrespective of tuning results. [Configurations and reproduction](README.md)

For a same-code comparison outside the stress set, every Gross144 draw in the initial independent 6% cell was a nonmember. There aSCED was logically correct on 253/256, BPGD on 245/256 and Beam on 101/256.

## How often the channel occurs

The table gives the number of natural draws admitted by the full screen, out of **256 per cell**. The plant column gives admissions out of **96 deliberate draws** from a separate generator that samples an even-weight check and a half of its support. The planted decoder uses the same full graph and depolarizing priors at 6%. Its performance is conditional on that designed input population. Repeated draws of the same syndrome remain in channel-mass estimates.

| Code | Natural 2% | Natural 6% | Natural 10% | Planted 6% |
|---|---:|---:|---:|---:|
| Three Bell pairs $[[6,0]]$ | 31 | 80 | 127 | 96 |
| Six Bell pairs $[[12,0]]$ | 60 | 121 | 191 | 96 |
| Cube sphere $[[12,0]]$ | 4 | 7 | 11 | 96 |
| Toric stabilizer state $[[18,0]]$ | 0 | 1 | 5 | 0 |
| Color $[[7,1,3]]$ | 0 | 0 | 0 | 0 |
| Toric $[[18,2,3]]$ | 0 | 16 | 16 | 96 |
| Toric $[[32,2,4]]$ | 3 | 7 | 17 | 96 |
| Exploratory BB $[[18,4]]$ | 1 | 10 | 17 | 96 |
| HGP $[[18,8,2]]$ | 0 | 4 | 28 | 96 |
| BB $[[72,12,6]]$ | 0 | 0 | 2 | 88 |
| Gross $[[144,12,12]]$ | 0 | 0 | 16 | 41 |

**Empty and rare channels require different conclusions.** Exhausting all 64 reachable color-code syndromes at each rate gave exactly zero admissions. For three Bell pairs, 63 of the 64 syndromes entered at every rate. Exchange symmetry makes the two Pauli decisions on a pair equal. They cannot reproduce a nonzero pair syndrome. A pair has zero syndrome with probability $(1-p)^2+p^2/3$, giving exact channel mass $1-[(1-p)^2+p^2/3]^3$. At 6% this is 30.7316%, consistent with 80/256. On the published BB codes, larger natural samples were needed to resolve their nonempty channels. [Counts, distinct syndromes and intervals](mass.csv)

![Natural channel probabilities with 95% Wilson intervals](channel-mass.png)

## Rescue inside and outside the channel

BPGD and Beam use native decimation or exact sector pinning. PriorTilt and Relay use their native randomized updates, with four indexed seeds per draw. These four methods operate on the two CSS components separately and combine their outputs. aSCED uses four qualified virtual-check paths on the joint four-state graph. All candidates are checked against the complete original syndrome.

In the initial natural study, 775/8,448 draws entered. The figures below give **syndrome-valid / logically correct**, as percentages of all runs within each stratum. The mix of codes affects these averages. Bell pairs and small surface fixtures contribute many of the inside cases. Results for each code, rate and stratum are available in the outcome table.

| Method | Inside, 775 draws | Outside, 7,673 draws |
|---|---:|---:|
| BPGD | 31.7 / 31.1 | 90.7 / 82.3 |
| Beam | 97.2 / 87.0 | 90.6 / 80.1 |
| PriorTilt | 70.1 / 63.7 | 95.4 / 80.9 |
| Relay | 94.0 / 86.2 | 95.0 / 84.2 |
| aSCED | 41.0 / 35.2 | 99.0 / 90.7 |

**Published BB codes.** A fresh fixed-size natural search screened another 40,960 draws. Every accepted address received the same five interventions. The interval is a 95% Wilson interval on channel mass. The tested one-seed methods contribute one outcome per draw, and each randomized method contributes four correlated outcomes per draw.

| Code and total noise | Stress draws / screened | Channel mass (95% interval) | Logically correct rescues |
|---|---:|---:|---|
| BB72, 6% | 8 / 16,384 | .0488% (.0247–.0963%) | aSCED 4/8, BPGD 2/8, Beam 1/8, PriorTilt 10/32, Relay 8/32 |
| Gross144, 6% | 13 / 16,384 | .0793% (.0464–.1357%) | aSCED 1/13, all others 0 |
| BB72, 10% | 20 / 4,096 | .488% (.316–.753%) | All five methods 0. PriorTilt produced 32/80 valid wrong-class outputs |
| Gross144, 10% | 199 / 4,096 | 4.858% (4.241–5.560%) | aSCED 11/199 and PriorTilt 2/796 |

On BB72 at 6%, PriorTilt produced a valid word on 27/32 runs and a correct logical class on only 10/32. The eight underlying draws give little precision for ranking algorithms. The comparable Gross144 planted cohort gave Beam 41/41 logically correct, BPGD 34/41 and aSCED 13/41. [Expanded counts](expanded-summary.csv) · [All strata and work](outcomes.csv)

![Valid and logically correct rescues in the expanded natural search](bb-rescue.png)

## Which failures have a symmetry proof?

We refine a syndrome-colored Tanner graph by check bits, edge Pauli types and neighbor colors. With identical priors, a homogeneous permutation-equivariant flooding update maintains equality on each resulting message color in exact arithmetic. A common deterministic tie rule therefore produces the same symbol on sites of each color. Restrict the syndrome equations to such words by summing check columns within a site color over GF(2). An inconsistent restricted system proves that *every* such readout fails, for any number of sweeps. We check the joint graph and both binary sectors separately, allowing independent stopping in each sector. Failure to find this certificate leaves the cause unresolved.

Five of the eight expanded BB72 stress draws at 6% admit both proofs. At least one tested intervention recovered the correct logical class on each of those five BB72 draws. aSCED alone recovered four, and PriorTilt recovered all five at least once across its four seeds. On the other three, every intervention and seed either remained invalid or returned the wrong class. These eight draws support a case-level comparison. They give little precision for estimating certificate-conditioned rescue rates. None of the thirteen Gross144 draws at 6% admit both proofs. At 10%, none of the 20 BB72 or 199 Gross144 draws admit both proofs. A binary-sector certificate alone exists on one of the twenty BB72 draws. Thus finite persistent failure can be frequent even when the color constraints permit a valid word.

**A decoder can break the ideal symmetry numerically.** Eight BB72 planted draws outside the operational channel have a verified ideal obstruction. Native damped SPA found a valid word. In a separate 4D toric strip, all settings failed at the primary horizon. An extended float64 BP4 replay first split equivalent beliefs at sweep two by about $10^{-14}$ in absolute LLR. Undamped BP4 first split the hard decisions at sweep 68 and found a valid word at 82. With damping .5 the hard split and valid word both occurred at sweep 56. These measurements are the reason the finite membership flag and the exact certificate are exposed separately. [Witnesses, numerical trajectories and proof](symmetry/README.md)

**Symmetry and representative degeneracy answer different questions.** Under isotropic depolarizing noise and $p<.75$, equal-weight Pauli words have equal physical posterior at fixed syndrome. Multiplying by a stabilizer preserves weight when its support contains as many identity sites as sites matching that stabilizer's local Pauli. Either of the other two Paulis remains nonidentity. Among the eight expanded BB72 stress draws at 6%, one had a certified global minimum-weight tie within one class linked by an original generator, and another had tied leaders in distinct classes. On two more draws the minimum weight was exactly four. The remaining four had minimum weight above four. All 212 expanded Gross144 stress draws across both rates had minimum weight above four. These searches establish physical leader facts within their enumerated range. They leave total posterior class mass on the published BB codes unknown.

The small exact four-state calculation also separates logical mixing from representative ambiguity. At 6% on a toric distance-two witness the exact syndrome-product deficit was 1.08314 bits. Two logical classes tied at posterior mass .487279 each. Within the deterministically selected MAP class the exact deficit was only .00808 bits, despite the two verified symmetry obstructions. The product here uses independent **qubits** with four-state marginals. [Exact posterior data](symmetry/exact-small.json)

## Using and storing the channel

A fresh natural draw is addressed by generator version, shared master seed, code/check-matrix hash, total error rate, stream and draw index. A versioned SHAKE256 stream and rejection into equal integer bins reproduce both the Pauli error and both syndrome sectors. A syndrome digest supports joins and integrity checking. The catalog stores increasing accepted indices as variable-length gaps. Sampling fresh addresses estimates the physical conditional law. Replaying stored indices gives a finite stress benchmark.

For the four expanded cohorts, the **240 accepted addresses occupy 268 bytes** across the index payloads. Storing those original syndrome words with one bit per measured check would take 4,068 bytes. The Pauli errors at two bits per qubit would take 8,136 bytes. Shared manifests, fingerprints, outcomes and optional detailed proof traces are additional. A hash alone cannot reconstruct a syndrome. For a single short codeword an isolated packed vector can take less space than a standalone digest. [Storage accounting](storage.csv)

For example, BB72 at 6%, fresh address **2078**, fails the entire portfolio and has both exact symmetry certificates. The CLI can replay its full input, accept a measured syndrome directly, draw fresh conditioned samples, or restrict sampling to the certificate-positive subset. Reachability is checked on externally supplied syndromes. Verified stream digests and original-space outcome checks cover every collected address and a replay subset, respectively. [Commands and file map](README.md) · [Example addresses](example-seeds.csv) · [Verification](verification.json)

Use the **operational filter** for testing what happens after the specified symmetric implementations exhaust their budgets. Use the **certificate-positive subset** for statements about exactly symmetry-preserving updates. Use the planted cohort to probe a specific representative ambiguity, and the independent natural cohorts to estimate deployable rescue rates.
