# What the four controllers change

The renewed code-capacity experiment ran Beam, Relay, aSCED, and PriorTilt on **every reachable X-only syndrome** of Steane and the distance-three toric code. At physical error rates 2%, 6%, and 10%, that gave **792 syndrome–rate cases** with exact physical probabilities and exact logical-class posteriors. Each Relay case ran with four preset random seeds. A separate 24-case Steane replay tested continuing after the shared root found a valid syndrome.

The decoder saw only the syndrome and its configured priors. The evaluator enumerated the binary physical error space, then used the full conditional posterior to score every generated syndrome-valid candidate on its **original** logical class. A syndrome-valid candidate outside the physical X-only class support has success probability zero.

## A valid correction can end the search before the best class is found

On Steane the shared Beam and Relay root matched the syndrome in all eight cases at every rate. On one syndrome it returned the wrong class relative to the exact MAP decision. Beam and Relay therefore inherited a logical failure probability of 9.106% at 6% physical noise, while the Bayes-optimal value was 5.697%. Replaying their extra units after the first valid result, with the initial correction retained as an incumbent, still produced no MAP-class candidate on that syndrome. The gate explains why the extra units were idle in the standard runs. The continuation experiment also exposes candidate discovery as a limitation under these budgets.

PriorTilt and aSCED reached the Bayes-optimal result on Steane at all three rates. The PriorTilt no-offset control uses the same native hard decision rule and sweep cap. At 6% physical noise it had 9.903% total failure, including 5.004 percentage points of syndrome failures. The offset arm returned the MAP class on all eight syndromes.

## On the toric code the gains came from finding candidates

The shared Beam and Relay root failed to match 150 of the 256 syndromes at each noise rate. Continuing plain min-sum to a 50-sweep ceiling left those same syndromes unresolved. The table gives **exact physical failure probabilities**, weighted by the physical probability of every syndrome and logical class.

| Code | X error rate | Bayes optimum | 50-sweep BP | Beam | Relay mean of four seeds | aSCED | PriorTilt |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Steane | 2% | 0.765% | 2.431% | 2.431% | 2.431% | 0.765% | 0.765% |
| Steane | 6% | 5.697% | 9.106% | 9.106% | 9.106% | 5.697% | 5.697% |
| Steane | 10% | 13.064% | 16.843% | 16.843% | 16.843% | 13.064% | 13.064% |
| Toric | 2% | 0.888% | 2.564% | 0.902% | 0.914% | 1.619% | 1.449% |
| Toric | 6% | 8.832% | 17.819% | 8.990% | 9.045% | 14.924% | 11.802% |
| Toric | 10% | 22.593% | 37.458% | 22.925% | 23.034% | 32.309% | 27.333% |

Beam returned a valid correction on all 256 toric syndromes. At 6%, Beam selected a MAP class on 238 syndromes, and disordered Relay did so on 233–245 syndromes depending on seed. Relay seed failure probabilities ranged from 8.932% to 9.227%. The zero-memory restart and fixed positive memory controls both matched the 50-sweep BP outcome at all three rates. This is evidence for the disordered-memory intervention relative to these particular controls. The fixed arm used \(\gamma=0.1\), so the comparison leaves the effects of negative values, spatial variation, and resetting the field between legs open.

For each syndrome, the audit computed the best physically weighted logical class among all valid candidates the controller generated. The gap from Bayes optimality decomposes into the mass lost because a better class never appeared and the mass lost in final selection among generated candidates. In this pilot the measured selection losses were below the audit tolerance of \(10^{-10}\) on every syndrome. The observed excess error arose during candidate discovery. On larger codes with more diverse candidate lists, final selection can be measured separately with this same decomposition.

## Most of the toric improvement occurred on exact ties

At 6% X-only noise, **14.27%** of the physical error distribution belongs to logical classes with multiple equally likely leading representatives. The class label here is the actual physical error's class. An error belongs to the exact-tie cohort even when BP returns a correction in a different class.

| Decoder | Failure within exact ties | Failure with a unique leading representative | Share of net improvement contributed by exact ties |
| --- | ---: | ---: | ---: |
| 50-sweep BP | 98.55% | 4.38% | — |
| Beam | 39.37% | 3.93% | 95.6% |
| Relay, four-seed mean | 39.22% | 4.02% | 96.5% |
| aSCED | 80.05% | 4.08% | 91.1% |
| PriorTilt | 57.59% | 4.18% | 97.1% |

The net improvement is the reduction in total physical failure probability from the 50-sweep BP control. The exact-tie cohort accounted for **86.2–99.0%** of that improvement across the four toric controllers and three rates, including the finite Relay seed average. This is a repeatable pattern within the toric pilot and a concrete hypothesis for more code families.

## What changed on one common toric syndrome

For syndrome `001800` at 6% X-only noise, the physical MAP class held **82.92%** of the probability and its two leading representatives started at **50:50** conditional on the pair. The following are the actual event models and final candidates for this one illustrative case.

| Method | Posterior and result |
| --- | --- |
| Beam | Pinning bit 3 to zero retained **55.97%** of the physical syndrome mass and left one member of the pair. The conditional mass of the physical MAP class fell to **74.38%**. Beam returned a valid correction in that class. |
| Relay, seed 0 | The Leg 3 entry prior gave the first representative **96.21%** of the pair probability. The leg-end factorized BP score gave it **99.99995%**. All eight legs returned invalid syndromes. The exact physical pair stayed tied. |
| aSCED | A virtual path retained **96.53%** of the physical syndrome mass and both leaders, but produced an invalid correction. aSCED selected a valid correction in a class with only **8.03%** of the original posterior probability. |
| PriorTilt | The first three rounds kept the pair at **50:50**, while the first round already raised the effective mass of the original MAP class to **94.87%**. Round 4 drove the first representative's pair probability to **0.068%** and returned the MAP class. |

Across all 256 toric syndromes at 6%, aSCED separated at least one originally tied class on **243** syndromes and selected a MAP class on **176**. A class can become easier to distinguish while the decoder still fails to produce a valid correction in it. One measurable distinction is between **changing the relative probability of representatives** and **finding the class with the largest summed physical posterior**.

[Toric 6% event archive](surface-.06/0.06-syndromes.jsonl.gz) · [Exact tie and unique-leader cohort rates](gap-cohorts.csv) · [Audit receipt](verification.json)

## What a larger campaign could establish

1. **Find which interventions reach a class the root could not.** Replay all four methods on identical BB72, gross, HGP225, and 4D toric syndromes from the existing archives. Include a fixed IID sample for prevalence and a separate sample enriched for certified ties, root stalls, wrong-class root hits, and small logical-class margins. Evaluate repeated rates within a code and hold out syndrome families when checking whether an observed pattern predicts improvement.
2. **Test whether Beam and aSCED win by splitting a tie or by the geometry of the reduced graph.** A bit pin separates a pair when its two representatives disagree at the pinned position. The analogous aSCED rule is that the representatives have different virtual parity signatures. Compare the observed choice with admissible alternatives matched for rank or retained mass and edge-update budget. Record whether a useful candidate existed in an evaluated branch, whether pruning discarded it, and whether the selected path actually satisfied its virtual checks.
3. **Isolate Relay's memory contribution.** Log the affine prior at each sweep as well as the terminal BP score. Permute each realized memory field across qubits to measure how sensitive that syndrome is to the assignment. Compare an assignment aligned with previously unstable coordinates against random assignments with the same strengths. Run independent signed-versus-positive and posterior-transfer-versus-reset controls. The four-seed pilot measured leg-entry priors and leg-end beliefs.
4. **Test whether PriorTilt benefits from where it tilts.** For any named pair, the change in log odds is the dot product of the offset with the difference of the representatives. Match the number and magnitude of nonzero offsets in a randomized-location control. Measure whether that overlap predicts rescuing a class after controlling for the amount of message-passing work. The common-syndrome example shows that class mass can move several rounds before the leading pair separates.
5. **Choose exact certificates that answer the specific comparison.** On larger codes, certify tied representatives or certify targeted class rankings where feasible. Keep interval bounds for unresolved rankings. Pair-conditional odds remain calculable on named representatives when a complete syndrome normalizer is too expensive. Repeat the patterns that survive across budgets and code families under fresh IID draws before drawing a population conclusion.

The canonical pilot pinned the same survey revision as the earlier study. Beam and Relay used the controlled CSS adaptation with a common 10-sweep root, five sweeps per extra unit, and up to eight units. PriorTilt and its no-offset control had a 30-sweep ceiling. aSCED used four qualified 20-sweep paths, with an unsplit BP4 control under the same profile and a second unsplit control under the same maximum check-to-variable update budget. Relay's four public seeds fix the experimental randomness. Per-seed outcomes are available, and the four-seed average describes those runs.

[Beam paper](https://arxiv.org/abs/2512.07057) · [Relay paper](https://arxiv.org/abs/2506.01779) · [aSCED paper](https://arxiv.org/abs/2605.06547) · [PriorTilt paper](https://arxiv.org/abs/2611.13373)

## Replay

Use the pinned `survey_bp` checkout and its qualified Python environment. From the project root:

```bash
export PYTHONPATH="src:$SURVEY_PIN/src"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMBA_NUM_THREADS=1
for code in color surface; do
  for rate in .02 .06 .10; do
    "$SURVEY_PYTHON" scripts/run_controller_mechanisms.py --survey "$SURVEY_PIN" \
      --code "$code" --rates "$rate" --output "$OUT/$code-$rate"
  done
done
"$SURVEY_PYTHON" scripts/run_controller_mechanisms.py --survey "$SURVEY_PIN" \
  --code color --continue-after-match --output "$OUT/color-gate-ablation"
"$SURVEY_PYTHON" scripts/audit_controller_mechanisms.py "$OUT" --survey "$SURVEY_PIN"
```
