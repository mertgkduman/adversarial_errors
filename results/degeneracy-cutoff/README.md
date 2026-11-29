# Using the degeneracy cutoff study

The [report](REPORT.md) and [printable study](degeneracy-cutoff.pdf) define the posterior score, the graph obstruction, and the populations used below. The 18 compressed JSONL files contain 14,264 syndrome/rate/design observations and 165,392 decoder outcomes, including archived aSCED outcomes. The same syndrome can recur across physical draws. Four policy seeds on the same draw do not create four independent syndromes.

## Populations

| Query population | Codes | Rate and sampling |
|---|---|---|
| exact | bell (six Bell pairs, [[12,0]]), cube ([[12,0]]), toric-state ([[18,0]]), toric ([[18,2,3]]), color ([[7,1,3]]), hgp3 ([[18,8,2]]) | Every binary X error, at 2%, 6%, 10%. Respectively 64, 32, 256, 256, 8, 32 syndromes per rate. The extra cube-redundant rows cover all 32 at 6%. |
| exact-pauli | bell3 ([[6,0]]), color ([[7,1,3]]) | Every depolarizing Pauli word at the same three rates. Each code has 64 syndromes. |
| surface-iid | toric4 ([[32,2,4]]) | 768 physical draws per rate at 2%, 6%, 10%. Every observed posterior is fully summed. |
| flagged | bell, toric5 ([[50,2,5]]), toric7 ([[98,2,7]]), bb72 ([[72,12,6]]), bb144 ([[144,12,12]]) | X noise only on declared disjoint stabilizer supports, 6%, 96 draws per level. The block counts are 6, 5, 8, 4, 8 respectively. Sampling is uniform within each level over the balanced components and their half-patterns. |
| bb-iid | bb72, bb144 | Original IID X noise at 2%, 4%, 6%. All 768 draws per code/rate contribute to overall risk. A complete search through weight four certifies the full-code zero-temperature score on a subset. |
| bb-weight4 | bb72, bb144 | Subset of the same IID draws with sampled weight at most four. Scores, class posteriors and risk use the physical noise law conditioned on that event. Decoders retain the original per-site BSC prior. |
| bb-targeted | bb72, bb144 | At 6%, 384 random halves from declared X generators and 384 halves plus one outside bit, per code. Scores use the complete radius-four conditional posterior. Class success integrates over that posterior given each planted syndrome. The planting law determines the syndrome frequency only. |

For the exhaustive populations, a row's weight is the exact syndrome probability. Averaging over finite policy seeds still samples the stochastic policy. For unrestricted toric IID the population coverage is sampled and class risk is integrated exactly conditional on each syndrome. The BB IID success check compares to the actual drawn logical label. The separate finite weight-limited analysis integrates class success over its stated posterior. For unsupported BB scores, raw features are empty. For supported BB scores, raw finite-noise fields always refer to the weight-limited posterior; only D0 carries over to unrestricted IID. The interval tool enforces that distinction. Deterministic zero is the binary hard marginal tie rule; Pauli MAP resolves equal maxima in local encoding order I,X,Z,Y. Random-tie MAP samples uniformly among exact modes at each site; random marginal sampling uses the full probability vector at each site. Equality of marginals is tested within numerical tolerance.

## Arbitrary cutoff queries

From the repository root, with the Python interpreter containing pandas and NumPy:

```bash
../survey_bp/.venv/bin/python scripts/analyze_degeneracy_cutoff.py \
  --population surface-iid --code toric4 --method SPA --p .06 --lo 2 --hi 20
../survey_bp/.venv/bin/python scripts/analyze_degeneracy_cutoff.py \
  --population bb-targeted --code bb144 --method Beam --p .06 --lo 4.99 --hi 5.01
../survey_bp/.venv/bin/python scripts/analyze_degeneracy_cutoff.py \
  --population surface-iid --code toric4 --method SPA --p .06 --lo 2 --min-pins 1
../survey_bp/.venv/bin/python scripts/analyze_degeneracy_cutoff.py \
  --population bb-iid --code bb72 --method SPA --p .04 --score D0 --lo .001
```

Bounds use stored floating-point scores and include the lower endpoint only. Use a small enclosing interval for an analytically exact score affected by rounding. Omit the upper bound for a tail. The optional graph filter accepts `--geometry obstructed` or `--geometry open` for binary experiments. Mass always uses the reference population as denominator. Zero selected rows carry zero empirical mass and no conditional risk estimate. Increasing numerical resolution can leave very few or zero observations. For BB IID, unscored cases remain in the reference count and are reported separately.

## Decoders and outputs

Binary kernels come from the sibling survey checkout at commit `0221ba3afd7035e8e50ab041b9b4d7df30d02ce7`. SPA uses the paper flooding sum-product kernel, 50 sweeps. MS10 and MS50 use 10 and 50 min-sum sweeps with fresh V2C messages. BPGD uses the most-reliable order, five sweeps per block and at most nine blocks including the initial one (also capped by block length in qubits). Beam uses canonical traversal with recorded compiled min-sum updates, width 2, depth 4, ten initial sweeps, five per child, at most 16 extra units, stopping at the first valid solution. PriorTilt and Relay use ten initial sweeps and eight rounds of five; PriorTilt uses the canonical single-phase defaults and Relay uses affine-memory parameters 0, −0.24, 0.66 in the native order. Two indexed policy seeds per unrestricted BB draw and four per other binary observation are recorded for both randomized controllers. Policy seed base 26112911. Reused aSCED records on the five original exhaustive small codes evaluate four parallel virtual-check assignments with up to 20 BP4 sweeps each. Pauli runs use canonical sector and quaternary log-domain SPA with damping 0 and 0.5. The damped policy is fixed in advance. The binary controller comparisons use their own native inner kernels and budgets.

Each raw record includes the code, population, physical rate, weight, shot index, syndrome, score components, class probabilities and a list per native method. Each entry is [valid class signature or null, stage or null, actual sweeps]. Empty-string signatures denote a valid result for a $k=0$ code. Stage is the number of plain sweeps for standalone binary BP, added branch depth for Beam, or extra fixation/bias rounds for the other serial controllers. Failures are coded at the applicable cap + 1. aSCED and Pauli-sector/BP4 rows use null for stage. Beam sweeps sum all evaluated branch work and aSCED sweeps sum the four parallel paths. The stage, sweep work and syndrome-valid probability columns therefore answer different questions.

- [Bins](bins.csv) gives the predeclared posterior intervals, counts, mass, risks, stages, budget survival and within-interval spread. [Cutoffs](thresholds.csv) gives precision and recall, with identification bounds when BB scores are missing. [Populations](populations.csv) includes unscored BB shots.
- [Independent-component levels](levels.csv) gives the same summaries indexed by the exact number of balanced blocks. [Component certificates](component-certificates.csv) checks all half placements on those supports.
- [Rank comparisons](associations.csv), [within-bin variation](homogeneity.csv) and [held-out Brier results](transfer.csv) compare score definitions. Weighted Spearman uses weighted midranks on per-syndrome seed averages with ties rounded at ten decimal places. The fixed grid starts at 0, 0.5, 1, 2, 4, 8 and 16. The adjacent-drop count only compares occupied cells carrying at least 1% of reference mass. Near-exact score groupings on sampled data may contain single observations. A zero within-cell empirical variance there requires replication before interpreting it as population homogeneity.
- [Graph certificates](equitable.csv) lists one record per binary graph/observed syndrome. The first feasible refinement depth is −1 for a permanent obstruction. Pin counts refer to the optimum of the relaxed color feasibility test. [Graph-conditioned results](geometry.csv) and the [joint channel table](joint-channel.csv) include decoder validity, logical risk and work. Bin indices in the joint table start at zero on the fixed grid. The [numerical witness](floating-point-witness.json) records the min-sum escape.
- In tables, invalid is the probability of syndrome failure, error is total decoding error, and after-j is the probability the method still has no valid result by stage j (only meaningful up to that method's budget). Work counts actual executed sweeps. The quantiles summarize the distribution of per-draw policy-seed means. Reported sampling standard errors use draws as clusters; for stratified challenges they describe the pooled draws and are approximate. The exact exhaustive tables omit sampling SE. Blank rank correlations indicate constant outcomes or scores. For method class-product the endpoint is returning to the *revealed* class; its two risk columns coincide and are not an ordinary physical decoder's error rates.

## Reproduction

Use the survey checkout and the same checked-in project scripts. Fixed RNG and explicit priors determine all draws. Raw gzip headers can record different creation times on a rerun; compare the decompressed records.

```bash
export PYTHONPATH=src:scripts:../survey_bp/src
export OPENBLAS_NUM_THREADS=1 NUMBA_NUM_THREADS=1
py=../survey_bp/.venv/bin/python
for c in bell cube toric-state toric color hgp3; do "$py" scripts/study_degeneracy_cutoff.py small "$c"; done
for c in bell toric5 toric7 bb72 bb144; do "$py" scripts/study_degeneracy_cutoff.py flagged "$c"; done
for c in bb72 bb144; do "$py" scripts/study_degeneracy_cutoff.py bb "$c"; "$py" scripts/study_degeneracy_cutoff.py targeted "$c"; done
"$py" scripts/cutoff_surface.py
"$py" scripts/cutoff_pauli.py
"$py" scripts/analyze_degeneracy_cutoff.py
"$py" scripts/cutoff_equitable.py
"$py" scripts/cutoff_diagnostics.py
"$py" scripts/plot_degeneracy_cutoff.py
"$py" scripts/verify_degeneracy_cutoff.py
```

The small runs reuse aSCED results in the existing intervention-symmetry archive. The other controllers are executed by this campaign. The checkout's toric generator uses periodic boundaries. BB matrices use the built-in checked constructions. The toric packed enumerator verifies its results against the independent word-by-word implementation on distance 3. To render the Markdown, use Pandoc on PATH and a Python interpreter with the Typst binding:

```bash
python scripts/typeset_intervention_report.py --directory results/degeneracy-cutoff \
  --title 'A degeneracy channel for marginal decoding' --filename degeneracy-cutoff.pdf \
  --page-before 'When a scalar really does count interventions' --page-before 'Transfer to unrestricted codes' \
  --page-before 'The same five bits on a full BB graph' --page-before 'A second cutoff with a BP guarantee' \
  --page-before 'Four-state check and scope'
```
