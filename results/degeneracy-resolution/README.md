# Query posterior-similarity ranges and replay exact cases

The study compares BP, tuned BP, Q-BP, tuned Q-BP, Beam, aSCED, and PriorTilt in code capacity. It uses the canonical `survey_bp` kernel at `0ab0db56a0f4ee3e310241a71ec5b259fe1027f1` and the ten codes from the [original study](../degeneracy-channel/FINDINGS.md). The [findings](FINDINGS.md) summarize failure overlap. The [results report](REPORT.md) includes the coverage of exact ties by decoder and the outcomes across posterior-similarity ranges.

## Get a failure rate between two similarities

Run these commands from the repository root. The query uses Python's standard library.

```bash
python scripts/query_posterior_similarity.py query results/degeneracy-resolution/similarity.sqlite \
  --population near_tie --code bb72 --channel x_product --decoder qbp_tuned \
  --interval 0.900 0.905 --interval 0.990 0.995

python scripts/query_posterior_similarity.py query results/degeneracy-resolution/similarity.sqlite \
  --population dense --code bb72 --channel depolarizing --decoder qbp_tuned \
  --p 0.09 --interval 0.90 1.00

python scripts/query_posterior_similarity.py query results/degeneracy-resolution/similarity.sqlite \
  --population advanced_iid --code bb72 --channel x_bsc --decoder asced \
  --interval 0.98 1.00
```

Similarity is `R = exp(-gap)`, the runner-up physical posterior divided by the leading physical posterior within the injected logical class. At a fixed homogeneous error rate, the log gap is the integer weight difference times the channel's log-odds step. The query checks membership on that lattice, so an interval between adjacent scores is empty even for shots with unresolved weights. With X-only product noise the log gap is the difference of the two representatives' summed qubit log costs. `R = 1` denotes a perfect tie. Intervals contain the left endpoint. The right endpoint is included with `--closed` and at similarity 1. A zero-width interval queries that exact score. Use `--axis log_gap` to enter log-odds cutoffs directly.

The zero-syndrome identity class supplies a reference on the same axis. Its runner-up is a minimum-weight nonidentity stabilizer supported by the noise law. The physical ratio for a stabilizer of weight `w` is `(p/(1-p))**w` for X-only noise or `(p/(3*(1-p)))**w` for depolarizing noise. This reference uses the stabilizer group, which can include shorter products than the listed generators.

- `definitely_inside` gives the count and empirical failure rate for shots whose entire certified interval is inside the selection. Failure includes invalid syndrome and valid syndrome with wrong logical class. Both are reported separately.
- `exact_gap_inside` restricts that count to shots with a point-valued certificate. `unresolved_membership` counts shots that could be in or out because a bound crosses the selected interval. `candidate_estimate_inside` is the exploratory rate using the best representatives encountered by the search.
- `gap_identification_failure_rate` gives the sharp empirical range allowed by the unresolved memberships. It expresses uncertainty about which observed shots qualify. Sampling uncertainty is additional. Empty intervals produce a null rate. A bin with one trial has a denominator of one.
- `gap_identification_fraction_of_failures` gives the fraction of all observed failures that the interval contains, with lower and upper bounds when membership is unresolved.

The [0.001-wide bin table](near-tie-bins-0.001.csv.gz) has 650 rows per code and decoder, including empty bins. The query accepts arbitrary cutoffs and reads the retained scores, with no dependence on those bins.

## Choose the population

| Population | Physical model and sampling | Decoders |
| --- | --- | --- |
| `dense` | 81 marginal-rate nodes from .015 to .115, spaced .00125. Each code and law has 384 independent errors per node, or 256 for B1 and LP Tanner. Pooling within a code and law gives the equal-rate-grid mixture. `--p` selects the physical rate, which is 1.5 times the marginal rate for depolarizing noise. | Four BP variants |
| `advanced_iid` | Four dense shots per node, or two for B1 and LP Tanner, sampled without replacement. Each draw uses the full archived node's digest as a seed and applies no filter on gaps or outcomes. The rows retain the four paired BP outcomes. | All seven |
| `near_tie` | Exact product-prior challenges. A certified low-weight logical coset is chosen uniformly from its code's case bank and its target similarity is drawn uniformly on [.35, 1). The nominal rate is .06. The three controllers run on a preselected subset. | All seven |
| `reference` | The original three-rate homogeneous IID study. | Outcome columns retained in the original IID archives |

The near-tie rate answers how a decoder performs under the named challenge distribution. It is conditional on the selected code, coset bank, and prior construction. For homogeneous noise use either IID population. BP tuning used the nearest frozen policy from the original training at marginal rates .02, .06, and .10. Beam and PriorTilt use both CSS sectors for depolarizing IID draws. Qualified aSCED uses the canonical quaternary graph and four virtual paths.

## Locate the trajectory evidence

| Artifact | Contents |
| --- | --- |
| [Uniform tie coverage](trajectory-coverage.csv) and [case index](trajectory-cases.csv) | Naturally observed separation during the decoder's run and after continuing BP to the fixed iteration cap. |
| [Pair-belief trajectories](pair-belief-trajectories.jsonl.gz) | Every sweep's stabilized factorized pair odds. Shared coordinates are canceled before the sum. |
| [Exact normalized path overlays](exact-normalized-paths.jsonl.gz) | Path-conditioned or effective-prior leading weights over the full syndrome or planted class where enumerable. |
| [Tie-preserving coverage](preserved-tie-coverage.csv) and [witnesses](preserved-tie-witnesses.jsonl.gz) | An independent experiment which changes outside-support priors while keeping two globally leading representatives tied. |
| [Graded replay outcomes](controlled-traces.csv) | Three distinct near-tie replays per code and decoder, selected near three target similarities with preference for successful corrections. |
| [Fixed splitter coverage](splitter-coverage.csv) | Exact aSCED tie cases selected for opposite virtual labels under the fixed splitter. The HGP225 cohort uses mixed Pauli representatives under depolarizing noise. |
| [Steane controller splits](color-controller-splits.csv) | Higher-rate, tie-preserving Beam and PriorTilt examples on the smallest code. |
| Local shard directories | `trajectories/`, `preserved-ties/`, `near-trajectories/`, `splitter-targets/`, and `color-controller-ties/` contain per-qubit marginals, candidates or assignments, original and updated pair probabilities, and generation receipts. |

For BP the pair calculation uses its product of marginals as a decoder score. For Beam and aSCED the probability is exact conditional on the path and the named pair. PriorTilt reports the pair under its effective prior. Uniform traces save all qubit marginals through the cap and mark each operational stopping point. For finalized pair odds use the stabilized pair-belief archive, including on long traces with large absolute log scores.

## Rebuild or reconcile

The local SQLite index and raw archives are on the research filesystem. The compact tables and scripts are versioned. Rebuild the index at a fresh output path from the retained shards.

```bash
result=results/degeneracy-resolution
python scripts/query_posterior_similarity.py build --output /tmp/posterior-similarity.sqlite \
  --directory reference results/degeneracy-channel/runs syndromes.csv.gz \
  --directory dense "$result/population" '*.csv.gz' \
  --directory advanced_iid "$result/advanced" '*.csv.gz' \
  --directory near_tie "$result/near-tie" near-ties.csv.gz
python scripts/verify_similarity_resolution.py "$result" --index /tmp/posterior-similarity.sqlite
```
