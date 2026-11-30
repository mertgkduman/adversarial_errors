# Tuned decoder failure study

The [report](REPORT.md) compares the failure criteria before and after tuning. The experiment uses the code-capacity draws and certified posteriors in the [parent study](../degeneracy-cutoff/README.md). Names for $D$, $D_0$ and $J$ retain their earlier definitions.

## Experiments and policy grids

The raw files are named by engine and parent filename. Each compressed JSON line is [code, physical error rate, parent draw ID, outcomes]. Outcomes map decoder family and setting to a list of [returned logical signature or null, executed sweeps]. Null means the correction violated an original check. The empty string is a valid class at $k=0$. A Z/ prefix identifies an X-noise BP4 correction with a nonzero Z logical signature. The raw files and parent syndromes can be joined by source, code, rate and draw ID.

| Family | Compared settings | Budget |
|---|---|---|
| BP | Original paper SPA, native min-sum, canonical SPA with damping 0, .2, .5, min-sum with damping 0, .3, normalized min-sum with scale .75 and damping 0, .3 | 50 sweeps |
| BP4 and depolarizing sector BP | The same seven canonical check/damping/scale combinations, with undamped canonical SPA as default | 50 per graph. Sector BP has two graphs. |
| Beam | Default width 2, depth 4, five sweeps per child, first solution. Alternatives are width 1/depth 8, width 2/depth 6 with three sweeps per child, and continuing up to two solutions with minimum-weight selection | 10 root sweeps plus at most 80 summed child sweeps. All candidates are checked on original coordinates. |
| BPGD | Default most reliable with 5 × 9 sweeps/blocks, most reliable with 3 × 15, uniform with either allocation, top-gap random (gap 1 in LLR units) with 5 × 9 | At most 45 sweeps, and at most one block per variable |
| PriorTilt | Four (probability, low coefficient, high coefficient, eligibility multiplier) settings: (.1,.5,.8,2), (.5,.5,.8,2), (.5,1,1.4,2), (.25,.8,1.2,4) | 10 root sweeps plus 8 × 5 |
| Relay | Uniform memory intervals [−.24,.66], [−.7,.95], [.1,.95], [−.9,.2], initial memory zero | 10 root sweeps plus 8 × 5 |
| aSCED | Qualified two-row splitter of weight two, four virtual syndromes, minimum-weight selection among original-valid outputs. Compare native, damped SPA (.5) and normalized min-sum (.75) inner updates | Up to 20 sweeps per path, 80 summed |
| Marginal decision | Exact syndrome-only per-site posterior. Scale identity probability by 1, 1.5 or .67 before argmax. Also try a site-index tie order at scale 1 or .67. On ties it chooses the site index modulo the number of tied symbols. | Marginals computed offline. Sweeps recorded as zero. |

The code-capacity X cohorts cover Bell, cube, the duplicate-check cube, toric state, toric distances 3 and 4, color and HGP, two IID and two planted BB cohorts, and the restricted component benchmarks including toric distances 5 and 7. The depolarizing cohorts are exhaustive Bell and color. Rates are the parent grids of 2%, 6%, 10% for the small codes and unrestricted toric, 2%, 4%, 6% for IID BB, and 6% for restricted and planted designs. Binary controllers run on every X observation. BP4 and aSCED run on every ordinary small/toric observation, and on the first 192 draws per BB code/rate/design. This takes 96 pure halves and 96 halves with background in each planted BB sample. The restricted binary graph and duplicate-check control use their binary engines. Sector BP runs on both depolarizing populations. Marginal decision rules use every available exact finite-noise posterior, including the weight-at-most-four BB channel. Two indexed seeds per stochastic policy and observation share draws across settings where supported. Independent deterministic policies need one run. Default binary results reuse the earlier archive, taking its first two seeds for the randomized controllers.

## Estimation

For each population, code, rate, family and optimization target, three folds select a setting and the fourth supplies its outcome. Sorting the distinct parent syndromes by a fixed SHA-256 key, then dealing them into four folds, keeps repeated syndromes together. Settings are selected on physical probability-weighted risks. Ties to 12 decimal places are resolved by the other error endpoint, then mean executed sweeps, then grid order. Two targets are available. **Invalid** denotes failure to match the original syndrome. **Error** includes both invalidity and a wrong logical class. Subtracting invalid from error gives the unconditional probability of a valid wrong-class output. For the ordinary BB IID cohort the drawn error supplies the logical class; exact finite-noise cohorts integrate over class probabilities. The BB weight-at-most-four sample selects its own decoder. The full-code BB certified subset uses the decoder selected on the whole IID training set and then restricts criterion calibration and evaluation to classified cases.

Each fixed criterion predicts *increasing* risk using weighted isotonic regression, fitted to that outer fold's chosen configuration on training syndromes. Rounded training knots are interpolated linearly and extended by constants at the boundaries. The constant comparator learns the training-fold event rate. D+J and D0+J fit two curves, dividing the training examples at J > 0, with a pooled-curve fallback on unseen strata. The two fitted curves need not be ordered relative to each other. Depth is the first feasible color-refinement round; value 999 sorts permanent obstructions last. Dsyn uses syndrome-only product marginals. Class risk is one minus the largest posterior class mass. H is within-class physical entropy, R the class-weighted top-two probability ratio, and logM the class-weighted log minimum multiplicity. For full IID BB, every shot supplies syndrome weight and geometry, while only certified shots supply full-code D0. The finite weight-limited scores form a different estimand.

The Brier loss for predicted failure probability $q$ and conditional failure rate $y$ is $q^2+(1-2q)y$. This is the expected squared error on a Bernoulli outcome. The train-selected column also chooses a predictor (including a constant) inside the training fold using inner held-out Brier loss for the already selected decoder setting. The outer evaluation remains blind. Family and design tables report the individual fixed predictors as well; declaring their observed winner adds selection uncertainty. A separate operating-point calculation selects an increasing raw-score threshold by maximizing sensitivity plus specificity minus one on training data. In a tie it admits the least mass. A single-outcome training fold admits no samples. Fold-specific thresholds are combined only after counting held-out true and false positives.

The macro comparison assigns equal weight to each eligible code/rate/family cell and compares criteria on common rows within each design. It is a benchmark average. Differences in the incident physical rate matter for any particular code. Small codes with eight syndromes, highly probable zero syndromes, rare residual failures, and BB samples of 192 can produce unstable settings or rankings. Policy sampling, code presentations and repeated rates do not supply independent code families. Paired cluster standard errors in the risk table describe fixed fitted settings and exclude uncertainty from retraining. For exhaustive populations the outcome probability is integrated over the stated physical noise distribution; deterministic rates still depend on the fold partition used to choose settings.

## Data and reproduction

- [Held-out risks](risks.csv.gz) contains both targets, baseline and tuned risks, actual sweep work and paired differences. [Deployment settings](refit.csv.gz) gives the grid optimum after fitting to all available cases and its in-sample risk. [Grid search](grid.csv.gz) records every training fold.
- [Criterion rankings](ranking.csv.gz) gives cell-level Brier loss, gain over a constant and weighted AUC of the held-out calibrated predictions. [Macro comparison](macro-ranks.csv) and [sensitivity analysis](sensitivity.csv) compare matched designs and code exclusions. [Cutoffs](cutoffs.csv.gz) gives each raw threshold and held-out counts; [operating points](cutoff-metrics.csv) gives their aggregated admission probability, recall and precision.
- [Per-draw predictions](oof.csv.gz) contains tuned settings, outcomes and predictions on every outer test fold, for both optimization objectives. The [inventory](inventory.csv) gives the specific settings and draw counts by source and family.

Run the following from the project root with the sibling survey checkout at `0221ba3afd7035e8e50ab041b9b4d7df30d02ce7`.

```bash
export OPENBLAS_NUM_THREADS=1 NUMBA_NUM_THREADS=1 PYTHONPATH=src:scripts:../survey_bp/src
py=../survey_bp/.venv/bin/python
for f in results/degeneracy-cutoff/*.jsonl.gz; do
  case "${f##*/}" in pauli-*) ;; *) "$py" scripts/tune_cutoff.py binary "$f" || exit 1;; esac
  case "${f##*/}" in flagged-*) ;; *) "$py" scripts/tune_cutoff.py pauli "$f" || exit 1;; esac
done
"$py" scripts/tune_marginal.py results/degeneracy-cutoff/*.jsonl.gz
for f in results/tuned-cutoff/*.jsonl.gz; do "$py" scripts/rank_tuned_cutoff.py "$f" || exit 1; done
"$py" scripts/summarize_tuned_cutoff.py
"$py" scripts/query_tuned_cutoff.py --population surface-iid --code toric4 --p .06 \
  --family BP --target error --criterion D --lo 2 --hi 4
```

Queries give the parent reference size, scored rows, admitted mass and held-out risks for arbitrary half-open intervals. For BB IID use D0 for the full-code score, and request the bb-weight4 population explicitly for finite-noise D. For a matched comparison with BP4 or aSCED on BB, restrict other families to the same first 192 parent IDs in the per-draw file.

The zero syndrome stays with a single fold, so a training fold can have no identity-syndrome example even when identity is common. The sensitivity table scores the same held-out predictions on nonzero syndromes and reweights within each code/rate/family. Omitting one code there changes the benchmark average, without retraining a model across codes. The fixed-five-bits table partitions tuned BB144 challenge outcomes by background flip and by the graph obstruction. The figure's BB IID points use 768 draws for the binary families and 192 for BP4 and aSCED.
