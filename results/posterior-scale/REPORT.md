# How far the physical-versus-class comparison scales

The complete **exact** two-row comparison now reaches **BB72 `[[72,12,6]]`** under homogeneous X-only code-capacity noise. The campaign evaluated six actual selected Beam branches and two qualified aSCED paths. Each branch was replayed or recovered from the pinned canonical archive at 6% physical noise. The same exact histograms were evaluated at 2%, 6%, and 10% with the branch held fixed.

The 34- and 36-constraint calculations give tight certified comparisons on selected **BB108 `[[108,8,10]]`** and **gross `[[144,12,12]]`** branches, respectively, at sufficiently low noise. The bounded and sampled method was run up through **LP Tanner `[[1054,140,20]]`**. The strongest support for its point estimates comes from calibration against BB72. Missing-mass bounds and residual diagnostics govern whether a larger-code point estimate supports a conclusion.

## The representative can sharpen while its class loses mass

This is an exact calculation for BB72 aSCED case 0 at 6% noise. The selected virtual path imposed even X-error parity on qubits 0 and 1. Zero-based coordinates are used throughout.

| Probability | Given the syndrome | Given the syndrome and selected parity |
| --- | ---: | ---: |
| Exact physical correction aSCED returned | **49.730%** | **99.006%** |
| Its complete logical class | **99.470%** | **99.017%** |

The path retained **50.230%** of the physical syndrome mass. It excluded the other tied leader. BB72 aSCED case 1 repeated the sign pattern, with the returned correction rising from **49.533% to 98.221%** while its class fell from **99.075% to 98.233%**. [Exact aSCED cases](bb72-asced-exact.jsonl)

## A branch can also make a very unlikely class look competitive

For BB72 Beam case 14 at 6% noise, the returned correction has weight five and the selected branch pins \(E_{39}=0\) and \(E_{54}=1\).

| Probability | Given the syndrome | Given the syndrome and selected pins |
| --- | ---: | ---: |
| Exact physical correction Beam returned | **0.19866%** | **48.78861%** |
| Its complete logical class | **0.19871%** | **48.79846%** |

The branch retained just **0.40718%** of the syndrome mass. The exact histogram contains weight-three representatives. Even one such representative has more than 48% of the original syndrome posterior, so the returned class was below the MAP class. This is an example of a branch producing a highly plausible correction under its own hypothesis. The syndrome-only columns give the physical match probability and the logical correctness probability under the actual observation. Completing both root branches yields a weight-three candidate. Its two minimum-weight representatives belong to distinct classes with exactly equal posterior mass. [Exact Beam cases](bb72-exact.jsonl) · [Sibling branch replay](BB72-BEAM-SIBLINGS.md)

## What controls the exact computation

For a binary syndrome equation of rank \(r_Z\), the affine set has dimension \(n-r_Z\). Within the returned logical class, its X representatives form a translate of the X stabilizer space, of dimension \(r_X\). These are different summation problems. We use the cheaper of the direct affine enumeration and its signed dual.

On BB72, a single syndrome has \(2^{42}\) physical X representatives. The dual has \(2^{30}\) terms. A Gray-code loop tracks the signed Hamming-weight histogram with one XOR update per step. Integer MacWilliams inversion returns the complete physical spectrum, with a rank check on its cardinality. The class uses a direct \(2^{30}\)-term affine histogram. Beam pins are eliminated before counting, which keeps its syndrome dual at rank 30 and reduces the conditioned class dimension. The two aSCED parity cases use a rank-31 dual. Each spectrum is reused at all three probabilities and evaluates to an exact rational number. [MacWilliams weight-enumerator identity](https://doi.org/10.1002/j.1538-7305.1963.tb04003.x)

| Code | Verified \((n,k)\) | X syndrome rank | Evidence produced |
| --- | ---: | ---: | --- |
| BB72 | (72, 12) | 30 | Exact syndrome and class probabilities before and after Beam and aSCED |
| 4D toric, \(L=2\) | (96, 6) | 45 | Bounded and sampled Beam comparisons |
| BB108 | (108, 8) | 50 | Bounded and sampled comparisons, including a weight-seven deep run |
| Gross | (144, 12) | 66 | Bounded and sampled comparisons, including a weight-seven and 36-constraint deep run |
| A5 | (180, 10) | 85 | Bounded and sampled Beam comparisons |
| HGP225 | (225, 29) | 98 | Bounded and sampled Beam comparisons |
| B1 | (882, 24) | 429 | Bounded and sampled Beam comparisons |
| LP Tanner | (1,054, 140) | 457 | Bounded and sampled Beam comparisons |

The six BB72 Beam cases took **13.0–17.3 seconds per case** for all four normalizers on one configured core while another study arm ran concurrently. An isolated first run took about eight seconds. Exact feasibility depends on the noise law, check ranks, and graph structure as well as code length. The 4D toric syndrome dual here would already require \(2^{45}\) terms with the same loop. Sparse tensor contraction is the next exact approach to evaluate when the interaction graph has a smaller separator. Full correlated depolarizing likelihoods and transient nonuniform priors remain outside this campaign's exact binary comparison. [Tensor-network construction of quantum weight enumerators](https://doi.org/10.1103/PRXQuantum.5.030313)

## Making the larger comparisons efficient

The estimator sums every syndrome-compatible error through a declared Hamming-weight cutoff with an ordered meet-in-the-middle search. It adds the returned correction and other verified representatives outside that cutoff. It samples the residual affine fiber by choosing unconstrained coordinates and solving the pivot coordinates exactly, so every proposal obeys its specified syndrome. A mixture over centers and information sets gives the final weights. The same draws are reused for all three physical rates and all four cells of the class-by-branch table.

The longer BB108 and gross passes extended the complete Hamming-weight search from five to seven. For each chosen syndrome this raised the known solution count from two to fourteen. The gross pass used **16,777,216 draws** across the two samplers, with four replicates per sampler. Its weight-seven pass took about **55.5 seconds** on one core, excluding code and archive loading. Topology-aware refinement integrates single-generator and connected two-generator stabilizer moves, then adds affine proposal components constrained to the returned class and to the returned class within the branch. The unconditioned components retain full support, and the importance weight uses the entire mixture density.

The six matched BB72 cases measure the approximation error against exact evidence. The two samplers use the same draw count for these rows. Errors are percentage points over the four posterior quantities per case.

| Physical rate | Single information set, median error | Mixture, median error | Single set, largest error | Mixture, largest error |
| --- | ---: | ---: | ---: | ---: |
| 2% | 0.073 pp | 0.023 pp | 0.431 pp | 0.077 pp |
| 6% | 0.560 pp | 0.211 pp | 3.868 pp | 0.734 pp |
| 10% | 1.002 pp | 0.554 pp | 9.511 pp | 1.988 pp |

On HGP225 case 10 at 6%, refinement integrated another **4,737** verified representatives and doubled the draw budget. The residual effective sample size for the selected class within the branch rose from **2.2 to 114.6**. The pooled estimate was **15.22% → 22.88%** for the returned representative and **34.51% → 48.72%** for its class. The four replicate estimates of the class increase ranged from 14.13 to 14.36 percentage points. The deterministic class-change bounds still spanned both signs. On LP Tanner, integrating **928** additional verified representatives supplied more exact mass. The off-class residual effective sample sizes were **1.0 and 2.9** after correcting an underflow in the original diagnostic. The full class posterior remains weakly bounded. [LP Tanner diagnostics](BB72-BEAM-SIBLINGS.md)

### A certified comparison on BB108

The stronger run on BB108 case 1 evaluated relaxed systems with 34 selected constraints, integrated the full support through weight seven, and included 2,635 individually verified additional representatives. It took **171.4 seconds** with two configured threads, of which **151.8 seconds** went to computing exact tail bounds on the relaxed systems. At 6% the physical posterior is certified to rise even with the unresolved high-weight mass. The displayed endpoints are rounded outward.

| Probability | Given the syndrome | Given the syndrome and the pins |
| --- | ---: | ---: |
| Exact physical correction Beam returned | **49.689–49.995%** | **99.203–99.987%** |
| Its complete logical class | **99.389–100%** | **99.217–100%** |

The 18-constraint version put the branch-conditioned representative between 6.09% and nearly 100%. The refinement reduces that interval to less than 0.8 percentage points. The class interval still allows a decrease or increase. This is an example where spending compute on a deterministic bound strengthens the result more directly than adding Monte Carlo draws. [BB108 certification](bb108-tight-bound.jsonl)

### A 13-minute certified comparison on the gross code

The detailed gross case used a 36-constraint relaxation, complete enumeration through weight seven, and **3,147** additional verified representatives. It ran for **12 minutes 52 seconds** using two configured threads. Computing the relaxed tail bounds accounted for about 12 minutes 20 seconds. At 2% noise, the outward-rounded bounds give a close replica of the simple physical-versus-class comparison.

| Probability | Given the syndrome | Given the syndrome and the pin |
| --- | ---: | ---: |
| Exact physical correction Beam returned | **49.981–50.000%** | **99.947–100.000%** |
| Its complete logical class | **99.962–100%** | **99.947–100%** |

At 6% the same budget certifies a boost of at least 13.47 percentage points for the physical correction. Its original range is **35.408–49.995%** and its branch range is **63.470–99.987%**. The class direction remains unresolved. The 10% intervals are wider and overlap, giving less precision on the size of the physical-representative boost. The same check structure and computation therefore support very different precision depending on the physical rate. [Gross certification](gross-tight-bound.jsonl)

Relaxing selected syndrome or logical checks gives independently computed upper bounds on the missing mass. The exact representatives give lower bounds. The point estimates, their independent-replicate ranges, effective sample sizes for each residual cell, and certified intervals are all saved. In particular, when a branch contains the returned representative, conditioning multiplies its posterior by the reciprocal of the branch mass. The class's direction depends on whether the branch retains a larger fraction of that class than of the syndrome distribution. Broad intervals on the largest codes leave that direction unresolved even when a point estimate looks extreme.

The campaign used **106,954,752 importance draws**, each reused across the three rates. The audit re-evaluated the exact rational normalizers and checked the probability certificates against every matched exact BB72 result. The new enumerator also reproduced the previous exact toric `001800` comparison. [All comparisons and bounds](comparisons.csv) · [Exact calibration](bb72-calibration.csv) · [Audit receipt](verification.json)

## Replay

```bash
g++ -std=c++20 -O3 -march=native -fopenmp -shared -fPIC \
  scripts/affine_weight_histogram.cpp -o /tmp/affine-weight.so
export PYTHONPATH="src:$SURVEY_PIN/src"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMBA_NUM_THREADS=1
"$SURVEY_PYTHON" scripts/run_posterior_scale.py \
  --survey "$SURVEY_PIN" --library /tmp/affine-weight.so \
  --code bb72 --seeded-iid --cases 6 --rates .02 .06 .10 \
  --output /tmp/bb72-exact.jsonl
"$SURVEY_PYTHON" scripts/run_posterior_scale.py \
  --survey "$SURVEY_PIN" --library /tmp/affine-weight.so \
  --code gross --cases 1 --rates .02 .06 .10 --approximate \
  --refine --weight-cutoff 7 --relaxation-checks 36 --threads 2 \
  --draws 1048576 --replicates 4 --output /tmp/gross-tight-bound.jsonl
```

The pinned kernel is `0ab0db56a0f4ee3e310241a71ec5b259fe1027f1`. Selected cases illustrate mechanisms. They were chosen among winning nonroot branches and provide no population-rate estimate.
