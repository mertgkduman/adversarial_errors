# A short min-sum baseline for depolarizing QLDPC stress tests

Joint four-state flooding min-sum with normalization **0.8**, damping **0.25**, and first-valid stopping is an effective shared baseline across this non-surface code panel. On 26,112 independent draws it corrected **22,355** physical errors up to stabilizers. Allowing each code to select its own parameters raised that to **22,384**. Untuned joint min-sum corrected **20,440** at the same caps. The code-specific baseline averaged **3.29 BP sweeps per draw**.

### The empirical channel and the deployment rule

Each physical qubit undergoes independent depolarizing noise with probabilities $(1-p,p/3,p/3,p/3)$. Both CSS syndrome sectors are measured perfectly. A frozen decoder $B(s)$ returns its first valid correction or signals failure after a fixed cap. A correction is successful whenever it differs from the physical error by a stabilizer, including cases where their weights differ.

For simulation, let $F$ be the set of physical errors on which the baseline fails. It contains two disjoint sets. On $I$, the baseline produces no syndrome-valid candidate. On $W$, it returns a valid correction in the wrong logical class. The empirical stress channel samples $P_p(e\mid F)$ when $P_p(F)>0$. Selection on $I$ preserves the physical posterior given each admitted syndrome. At a syndrome with a valid baseline, selection on $F$ retains only physical errors outside the returned logical class and renormalizes their probabilities. Both the code and the frozen baseline version belong to the channel definition.

For deployment, return the baseline candidate immediately if valid. Otherwise run a specified rescue $R$ using only the observed syndrome and public parameters. For every physical error and rescue seed, the improvement in the binary logical-success indicator is

$$\mathbf{1}_{\mathrm{cascade\ correct}}-\mathbf{1}_{\mathrm{baseline\ correct}}
=\mathbf{1}_{I}\,\mathbf{1}_{R\ \mathrm{correct}}.$$

All baseline successes are inherited. Every valid wrong-class output is also inherited. This gives a non-negative logical success gain for each shot, while resource use can increase and a flagged failure can turn into an undetected logical error. On the seven-qubit color code, two actual 6% draws produced the same syndrome 111111 and the same baseline correction IIIYIII. It corrected the error at address 50118 and gave a logical error at 50345. This pair illustrates why a physical-error stress catalog can distinguish cases a syndrome-only runtime decision must treat identically. [Replays](examples.json)

## Tuning across codes

We froze the cap at 10 sweeps for $n\leq64$, 15 for $65\leq n\leq128$, and 20 above 128. Each binary sector was individually capped. All methods used the same fixed tie rule within their decoder family, homogeneous parameters, flooding, and no per-site perturbations. In finite arithmetic identical mathematical operations can round differently. The study evaluates the specified implementations without asserting exact graph-symmetry obstructions.

For each code, 18 configurations competed on the same training draws at total physical rates 2%, 6% and 10%. We evaluated joint Pauli min-sum with the depolarizing prior and binary-sector min-sum with matched component prior $2p/3$. Both used normalization 1, .8 or .65 and damping 0, .25 or .5. The local policy maximized equally weighted training logical success across rates. Ties went to smaller summed executed sweep count and then fixed grid order. Binary and joint sweeps have different processing costs. The shared policy selected weights using equal weight per code and rate. We used disjoint physical draw addresses for training and evaluation.

The last three columns give **all baseline logical failures**, including invalid and valid-wrong outputs. The denominator $N$ applies separately at each rate. Small exploratory distances were verified by exhaustive increasing-weight searches in both CSS sectors. The distance interval for GB254 is the available bound.

| Code | Cap | Local normalization, damping | $N$ per rate | 2% | 6% | 10% |
|---|---:|---|---:|---:|---:|---:|
| Color [[7,1,3]] | 10 | 1, .5 | 1,024 | 24 | 74 | 166 |
| BB [[18,4,4]] | 10 | 1, .5 | 1,024 | 13 | 142 | 338 |
| HGP [[18,8,2]] | 10 | 1, .25 | 1,024 | 334 | 702 | 864 |
| BB [[72,12,6]] | 15 | .8, .25 | 768 | 0 | 41 | 180 |
| BB [[90,8,10]] | 15 | .8, .25 | 768 | 0 | 17 | 142 |
| BB [[108,8,10]] | 15 | 1, .25 | 768 | 0 | 8 | 136 |
| Generalized bicycle [[126,12,10]] | 15 | .8, .25 | 768 | 0 | 6 | 122 |
| Gross [[144,12,12]] | 20 | .8, .25 | 768 | 0 | 2 | 87 |
| Generalized bicycle [[154,6,16]] | 20 | .8, .25 | 768 | 2 | 1 | 84 |
| Generalized bicycle [[254,28,14–20]] | 20 | .65, .25 | 384 | 0 | 2 | 160 |
| BB [[288,12,18]] | 20 | .8, .25 | 384 | 0 | 0 | 27 |
| HGP [[450,32,8]] | 20 | .8, .25 | 256 | 2 | 6 | 46 |

Every trained winner used joint Pauli messages. Leaving any one code out of shared training selected the same .8/.25 setting. The local policies corrected 68 shots missed by that shared setting and missed 39 shots it corrected. At BB108 the shared setting corrected 12 more than the local one. Tuning also traded successes relative to plain joint min-sum: the local settings alone corrected 1,989, and plain joint min-sum alone corrected 45. These paired results support a simple shared default. [Paired controls](paired-controls.csv) · [Code-specific settings](settings.csv) · [Cell estimates and intervals](cells.csv)

## Which failures can the cascade recover?

In the primary panel, the baseline was logically correct on 22,384/26,112 shots. The remaining 3,728 formed the stress sample. Only 1,331 required rescue, so **94.90% of all shots bypassed each advanced decoder**. The other 2,397 stress cases already had a valid correction in the wrong class. We tested each advanced method as its own alternative after the same frozen baseline. PriorTilt and Relay each used one reproducible controller seed per address. The estimates describe that deployment protocol.

| Rescue | New correct on 1,331 calls | New valid wrong | Still invalid | Final correct on 26,112 | Mean total sweeps per draw |
|---|---:|---:|---:|---:|---:|
| BPGD | 68 | 137 | 1,126 | 22,452 | 6.58 |
| Beam | 58 | 402 | 871 | 22,442 | 8.80 |
| Relay | 64 | 285 | 982 | 22,448 | 6.89 |
| PriorTilt | 69 | 329 | 933 | 22,453 | 6.96 |
| aSCED | 283 | 249 | 799 | 22,667 | 7.11 |

The initial baseline averaged 3.29 sweeps. Rescue sweeps sum both CSS sectors or the qualified aSCED paths. These counts describe decoder work and can differ in cost per sweep. The aggregates weight physical draws as collected. In particular the short-distance HGP contributes many wrong-class outcomes. The table does not establish latency or an optimal policy for every family. [Per-code cascade counts and work](cascades.csv)

**Independent confirmation.** After examining the primary results we froze a larger study of three codes, with a new 8% noise point between the training rates. Each row lists the number of baseline failures and their two observable/evaluation categories. Rescue columns count additional *logically correct* outputs on the routed cases.

| Code | $p$ | Draws | Stress | Routed invalid | Locked wrong | BPGD | Beam | Relay | PriorTilt | aSCED |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BB72 | 6% | 8,192 | 344 | 86 | 258 | 8 | 1 | 12 | 8 | 28 |
| Gross144 | 6% | 8,192 | 39 | 39 | 0 | 13 | 2 | 7 | 6 | 11 |
| HGP450 | 6% | 2,048 | 27 | 14 | 13 | 6 | 0 | 0 | 1 | 5 |
| BB72 | 8% | 2,048 | 262 | 90 | 172 | 3 | 0 | 1 | 2 | 20 |
| Gross144 | 8% | 2,048 | 74 | 67 | 7 | 7 | 0 | 1 | 0 | 19 |
| HGP450 | 8% | 1,024 | 61 | 31 | 30 | 8 | 0 | 0 | 0 | 9 |
| BB72 | 10% | 2,048 | 490 | 171 | 319 | 3 | 0 | 1 | 1 | 24 |
| Gross144 | 10% | 2,048 | 247 | 225 | 22 | 12 | 0 | 2 | 2 | 50 |
| HGP450 | 10% | 512 | 81 | 50 | 31 | 2 | 0 | 0 | 0 | 7 |

At 6% the BB72 stress probability was 4.20% (95% Wilson interval 3.79–4.66%). Only one quarter of those failures triggered rescue. On Gross144 the stress probability was 0.48% (0.35–0.65%), and all 39 triggered rescue. Thus a baseline-first benchmark can have quite different opportunities for improvement even on closely related codes. [Confirmation design](confirmation-design.json) · [Confidence intervals](cells.csv)

## What the last sweeps bought

We replayed the frozen local settings at five-sweep checkpoints. Every previously valid correction remained identical, and the final original-space classifications and work matched the archived run. At 10% noise the gain from 5 to 10 sweeps was 1,597/8,704 shots across the full panel. Among codes eligible for 15 sweeps the extension from 10 to 15 gained 389/5,632. Among the five codes with a cap of 20, the final five sweeps gained **87/2,560** at 10%, **7/2,560** at 6%, and **0/2,560** at 2%. Early stopping limited the additional mean work in these last three comparisons to .837, .028 and .008 sweeps per physical draw. Changing the baseline cap would also change which cases reach each rescuer. [Horizon study](horizons.csv)

![Held-out logical failure rates for all codes and cascades on BB72, Gross144 and HGP450](short-ms-performance.png)

Use the shared .8/.25 four-state min-sum when a single short reference is needed. Preserve the code-specific frozen settings to reproduce the empirical stress sets in this study. Publish both the total logical failures and the syndrome-invalid fraction. The latter gives the largest possible improvement in this baseline-first architecture. A correction outside the stress set is already settled, and a valid wrong-class correction illustrates the cost of making that guarantee. [Sampling and deployment commands](README.md) · [Replay checks](verification.json)
