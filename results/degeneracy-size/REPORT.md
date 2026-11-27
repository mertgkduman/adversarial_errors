# How code size changes the degeneracy channel

For periodic surface codes under 6% independent X noise, the probability that the two leading physical corrections in the drawn logical class are tied grows from **14.27% at distance 3** to **75.78% at distance 9**. Over the same endpoints the ideal logical block error falls from **8.83% to 2.01%**. One can increasingly trust the choice of logical class while having several equally probable choices for its physical correction.

The study covers **16 code instances and 163,840 fresh IID error draws**. Four complete finite populations provide exact anchors. Across the periodic surface family there is also a proof that, at *any* fixed positive flip probability below one half, the probability of a tied physical leader tends to one. A separate elementary bound exhibits a range in which ideal logical error simultaneously tends to zero. [Proof and finite certificate](THEORY.md) · [Size and ideal-risk plot](surface-size-and-risk.png)

## The two views of the channel

Write $R=P(e_2\mid s)/P(e_1\mid s)$ for the runner-up divided by the leader in the actual class of the drawn error. Fixing a cutoff $t$ gives the channel probability $P(R\ge t)$ at each physical rate. Fixing a target mass $u$ gives the largest cutoff that covers at least $u$. A discrete atom can cover more than requested. The probability averages over physical errors, so two classes at the same syndrome can contribute different amounts. [All attainable cutoffs](coverage.csv) · [Fixed-cutoff data](fixed-cutoff.csv) · [Fixed-coverage data](fixed-coverage.csv)

On this periodic square lattice the only attainable ratios are $1,q^2,q^4$, with $q=p/(1-p)$. At 6% physical noise these ratios are **1, 0.00407424 and 0.00001660**. For this noise law any cutoff between 0.01 and 1 selects exactly the ties. At a cutoff of 0.001, all nonidentity classes qualify and their aggregate mass is exactly computable at every measured distance.

| Periodic code | Tied leaders | Mass at cutoff 0.001 | Largest cutoff covering 50%, point estimate | Ideal logical error |
|---|---:|---:|---:|---:|
| [[8,2,2]] | 7.53% | 39.04% | 0.00001660 | 21.29% |
| [[18,2,3]] | 14.27% | 67.16% | 0.00407424 | 8.83% |
| [[32,2,4]] | 23.43% | 86.19% | 0.00407424 | 9.96% |
| [[50,2,5]] | 33.98% | 95.46% | 0.00407424 | 5.71% |
| [[72,2,6]] | 47.20% | 98.84% | 0.00407424 | 5.52% |
| [[98,2,7]] | 55.34% | 99.77% | 1 | 3.63% |
| [[128,2,8]] | 65.76% | 99.96% | 1 | 3.01% |
| [[162,2,9]] | 75.78% | 99.996% | 1 | 2.01% |

Distances 2–4 are population-exact. For distances 5–9 the integer gap and four class sums are exact per draw up to floating-point evaluation of the sums. Tie prevalence and ideal risk use independent Monte Carlo draws. At distance 9 the tie band is **70.25–80.76%** and the ideal-risk standard error is **0.30 percentage points**. The middle-cutoff column is population-exact throughout. At distance 6, the tie band of 43.70–50.72% straddles half, so the inverse confidence set includes both 0.00407424 and 1. At distance 7 its lower confidence limit exceeds half. Distances 3 and 4 give a genuine finite-size reversal in ideal logical error. The simpler asymptotic statement does not require improvement at every consecutive distance. [Surface projections](surface-slices.png) · [Inverse cutoff by size](inverse-by-size.png) · [Ideal-risk estimates](ideal-logical-error.csv)

A fixed *numerical* cutoff and a fixed *weight gap* answer different questions. For example, at $t=0.005$ the entire gap-two population enters once $p\ge\sqrt{0.005}/(1+\sqrt{0.005})$, about **6.60%**. This jump occurs even when the mass in each weight-gap group varies smoothly. Comparing contributions at fixed integer gap isolates the change in the population from the change in the posterior scale.

## Why the effect grows

At low noise and fixed $d\ge3$, the leading term in tie probability is $6d^2p^2$. It counts all two-edge halves of a star. At fixed $p$ and increasing $d$, a separate argument gives the limit. A unique minimum has at most one occupied edge at any lattice vertex. A five-by-five-vertex patch admits eight syndrome patterns that **no matching on the patch can realize**. Any one of them forces at least two equal-weight corrections in every compatible class. The chance of observing one on independent patches tends to one as the lattice grows. At 6%, these eight rare patterns have probability only about one in 844,000 per patch. They prove the limit while the enumerations measure the much larger effect at useful sizes. [Derivation, multiplicity bound and ideal-decoding comparison](THEORY.md) · [Patch counts](patch-certificate.json)

## Bivariate bicycle and hypergraph-product codes

At 6% physical noise the size effect also appears in the five BB instances and in the cyclic simplex HGP sequence. The table gives the range of the **tie-mass estimate** over all gap assignments consistent with the computational certificates. The next column also includes sampling uncertainty. The exact small HGP entry is the probability in the full error population.

| Code | Tied leaders at 6% | 95% band at 6% | Tied weight-three inputs |
|---|---:|---:|---:|
| BB [[72,12,6]] | 11.09% | 8.29–14.35% | 720 |
| BB [[90,8,10]] | 12.57% | 9.53–16.11% | 900 |
| BB [[108,8,10]] | 15.77–15.90% | 12.38–19.76% | 1,080 |
| BB [[144,12,12]] | 18.17–18.43% | 14.55–22.52% | 1,440 |
| BB [[288,12,18]] | 37.24–38.15% | 32.51–43.08% | 2,880 |
| HGP [[18,8,2]] | 3.45% | exact | 276 |
| HGP [[98,18,4]] | 12.95–13.35% | 9.86–16.97% | 980 |
| HGP [[450,32,8]] | 49.61–55.60% | 44.63–60.51% | 4,500 |

At 4% the large-instance searches resolve every sampled gap on BB288 and HGP450. The corresponding tie estimates are **14.69%** and **21.09%**. At 9% HGP450 retains a wide tie-mass range of approximately 12–98%. The 6% data support a substantial increase between the smallest and largest instances in each family. Whether a majority of HGP450 inputs have tied leaders at 6% remains open. Several neighboring BB bands overlap, and the published BB sequence varies in dimension and polynomial recipe as well as length. These measurements do not isolate distance as the sole cause. [BB projections](bb-slices.png) · [HGP projections](hgp-slices.png)

The leading low-noise mechanism differs quantitatively across families. All eight BB/HGP instances have minimum X stabilizer weight six. Three flips are required for a leading tie. Exhaustive triple enumeration gives exactly $10n$ tied triples in all five BB instances, and in the length-98 and length-450 HGP codes. HGP18 has overlapping weight-six stabilizers and gives 276 distinct tied triples. For BB, the number of tied triples grows linearly with $n$ while their *fraction among all triples* falls from 1.21% at length 72 to 0.0731% at length 288. These observations are compatible because a fixed physical rate also changes the error-weight distribution with block length. [Exact shell coefficients](shells.json)

## What was measured

| Family | Coverage of the physical population | Noise-rate coverage |
|---|---|---|
| Periodic surface $d=2,3,4$ and cyclic HGP18 | All quotient classes and complete integer weight spectra. Direct physical enumeration independently checked the three instances of length at most 18. | 136 rates from 0.5% to 14%. Spectra evaluate at arbitrary rates. |
| Periodic surface $d=5,6,7,8$ | 3,072, 1,536, 768 and 768 IID draws per rate respectively. Every drawn class has an exact integer gap. | 14 rates from 0.5% to 14%. |
| Periodic surface $d=9$ | 512 IID draws per rate, with exact per-draw integer gaps. | 2%, 4%, 6%, 9%, 12%. |
| Five BB sizes and cyclic HGP98, HGP450 | 768 IID draws per code/rate, exact low-weight shell census and bounded search for individual gaps. | 14 rates from 0.5% to 14%, with deeper certification at selected rates. |

The cyclic HGPs are self-products of full circulant checks for classical simplex codes of lengths 3, 7 and 15. Their growing constituent distances give quantum distances 2, 4 and 8. HGP450 is the repository's C2 instance. The BB instances use the repository recipes for the published codes. All logical comparisons in this study use one X sector under perfect syndrome measurements. The new numerical study uses no BP or controller decisions. [HGP construction](https://arxiv.org/abs/0903.0566) · [BB constructions](https://arxiv.org/abs/2308.07915) · [Methods, verification and reproduction](README.md)
