# Same-class degeneracy and Beam continuation

For X-only IID noise, let w₁ and w₂ be the weights of the most probable and second-most probable distinct physical corrections in one syndrome and logical class. Their posterior similarity is (p/(1−p)) raised to w₂−w₁. A tie gives similarity one. A small similarity means the first representative strongly dominates the runner-up **within that class**. The class posterior itself sums the mass of every representative.

The resumed experiments identify a code-dependent relationship. The exact surface gain lies entirely in tied incumbent classes. In the independent BB72 comparison, 20 of 21 rescues begin in a class with a positive gap. The 4D toric sibling policy rescues both kinds.

## Exact population on surface and Steane

The small-code census counts every X error, its syndrome, stabilizer class, and weight. It integrates all 128 Steane patterns and all 262,144 periodic-surface patterns at each of three noise rates, with no Monte Carlo error. The 24 integrated policy/rate results reproduce the earlier independent exact tables.

On the periodic surface code, the 16-sweep depth-gated frontier changes 12 syndromes at each tested rate. **All 12 incumbents have an exact physical tie**, and all replacements have larger class posterior. These syndromes also have two exactly tied MAP logical classes. The replacement moves from a lower-mass class into one of the MAP classes. At 6%, the old class holds 12.50% and the selected class holds 39.96% on each of the 12 syndromes.

| X noise | Exact gain of the depth gate | Extra edge work with depth alone | Extra work if it also requires an exact incumbent tie |
| --- | ---: | ---: | ---: |
| 4% | 0.0670 pp | 1.338% | 1.262% |
| 6% | 0.1455 pp | 2.503% | 2.356% |
| 9% | 0.2431 pp | 3.980% | 3.733% |

The extra tie condition retains the whole gain at all three rates. It saves roughly 6% of the depth policy's additional edge work. Those costs treat the exact class gaps as already available. On Steane, the released first-split quota improves one syndrome, also with a tied incumbent. At 6% its selected class rises from 15.93% to 84.07%, and the logical MAP classes are clearly separated. The simultaneous occurrence of a within-class tie and a between-class tie on surface is specific to its changed syndromes. [Small-code syndrome records](degeneracy/exact-small-syndromes.csv)

## Exact BB72 holdout changes

Every logical outcome change from the two previously studied methods was recomputed exactly. Each change has a distinct-syndrome control from the same method, p, and first-hit depth. Control selection prefers the same initial logical outcome and closest incumbent weight. The matched samples diagnose the changes. Population prevalence uses the full IID cohort.

| Method | Rescues | Tied incumbent | Positive-gap incumbent | Positive-gap returned class | Matched controls |
| --- | ---: | ---: | ---: | ---: | ---: |
| Released quota two | 11 | 1 | 10 | 11 | 11 |
| Canonical opposite-root continuation | 10 | 0 | 10 | 10 | 10 |

Every rescue chooses a class with **higher exact unconditional syndrome posterior**. For all ten canonical rescues, the incumbent is already a minimum-weight representative of its own class. The two leading representatives in each of the old and returned classes differ by four weight units. The correction benefits from reaching a more probable class, even though a physical tie within either class is absent.

For example, at **4% noise**, independent shot **66** first finds weight five at depth two. Opposite-root continuation finds weight three. Its class posterior increases from **0.171% to 98.615%** when comparing the two chosen classes under the original syndrome. Both within-class similarities are approximately 0.0000030.

The physical and logical conditioning can still look very different. At **6%**, independent shot **3152** has a gap of four in both classes. The first leaf has only 0.407% of the syndrome probability. Its returned weight-five vector has 0.199% physical posterior under the original syndrome and 48.789% inside that leaf. The opposite root retains 99.387% of syndrome mass. Its weight-three correction has 48.760% physical posterior under the syndrome and 49.060% inside the root branch. Its class moves from 48.767% under the syndrome to 49.068% inside the branch. Both exact histograms and the replayed LLRs are saved. [BB72 exact posteriors and trajectories](degeneracy/bb72-exact.jsonl.gz)

## 4D toric and HGP225 at 4%

The larger-code mechanism sample includes every paired logical change at 4% from the canonical 4D toric immediate sibling at cap four and the HGP225 depth-gated frontier at cap 16. Each has a matched opportunity where the injected shot's success status stayed the same. A parity-constrained integer program bounds the leading and second weight in the incumbent, returned, and injected classes. Each of the two solves per class was capped at 0.75 seconds. Verified feasible witnesses bound the weights from above. The solver's integer lower bounds and class weight parity bound them from below. An interval containing zero and a positive gap remains unresolved.

| Case group | Number | Incumbent tie | Incumbent positive gap | Unresolved |
| --- | ---: | ---: | ---: | ---: |
| 4D toric rescues | 25 | 6 | 7 | 12 |
| 4D toric regressions | 2 | 1 | 1 | 0 |
| 4D toric matched controls | 27 | 5 | 4 | 18 |
| HGP225 rescues | 16 | 0 | 0 | 16 |
| HGP225 matched controls | 16 | 0 | 1 | 15 |

Four HGP225 rescues have a certified positive gap in the returned, injected class. The incumbent gap is unresolved in all 16. The 4D toric results already establish that an exact-tie-only gate would skip some observed rescues. The bounds are too incomplete to estimate which gap group has the higher rescue rate on either larger code. [Larger-code bounds and physical witnesses](degeneracy/large-incumbent-gaps.jsonl.gz)

## What the archived populations can tell us

The archive contains 10,752 IID observations with a gap or a gap interval in the *injected* class. The 293 selected tie cases have their own cohort. This label is different from the incumbent-class property above. The stratum comparisons use the same code, noise rate, and first-hit depth. The raw denominators distinguish a second physical correction, a lighter physical representative, a paired rescue, and a paired regression.

Overlap after stratification is small on the larger codes. For native quota two, just four exact-tie shots share a stratum with 137 certified positive-gap shots. For the canonical depth-gated frontier, only three exact ties share strata with 24 certified positive-gap shots. Neither overlap comparison establishes an incremental predictor of logical gain. The archive's logical changes under released quota are also sensitive to the small-code implementation behavior documented in the native quota study. [Matched stratum estimates](degeneracy/stratified-tie-contrast.csv)

The threshold table reports every relevant integer gap cut at each rate, translated to a posterior-similarity cutoff. It separates definite membership and ambiguous membership and brackets the eligible-shot baseline and continued error fractions. These bounds allow for either membership choice for every unresolved shot. The interval bins also support two-sided similarity windows. [Similarity cuts](degeneracy/archived-similarity-thresholds.csv) · [Gap interval bins](degeneracy/archived-weight-gap-bins.csv)

The separating variables are now measurable. First-hit location tracks where search spent work. Within-class similarity tracks ambiguity among stabilizer-equivalent vectors. The class-mass difference measures whether a change is expected to help logical decoding. Their relationship depends on the code, kernel, and branch choice.
