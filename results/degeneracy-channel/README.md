# Degeneracy channel study at code capacity

For measured results, see [the findings](FINDINGS.md) and [the full research report](report/REPORT.md). The raw catalogue has one row per sampled error, with the measured syndrome and the injected logical class retained separately. Within every code, channel, and physical rate, `syndromes.csv.gz` is sorted by the representative log-odds gap, beginning with ties. `thresholds.csv.gz` evaluates all observed cutoffs, including the empty channel. The same binary BP, tuned BP, joint Pauli BP, and tuned joint Pauli BP are scored on each error.

- [Pooled syndrome and logical-class catalogue](syndrome-classes.csv.gz). One record per code, channel, physical rate, syndrome, and observed logical class. Witnesses and exact certificates are pooled across rates, with rigorous gap bounds and separate IID and challenge counts.
- [Exact decoder overlap](exact/exact-decoder-overlap.csv). Complete physical error enumeration for both Steane channels and X-only distance-three toric noise, using the selected policies from the campaign.
- [Exact syndrome-level degeneracy mass](exact/exact-syndrome-degeneracy-mass.csv) and [syndrome-only overlap](exact/exact-syndrome-observable-overlap.csv). These quantify the observable probability that a syndrome came from a class inside each channel cutoff.
- [BB72 MILP audit](exact/milp-audit-bb72.csv) and [cross-code MILP audit](exact/milp-audit-cross-code.csv). These retain exact certificates and unresolved optimizer bounds on selected larger-code cases.

## Definition and evidence

Fix a channel law and a physical syndrome. Within the injected stabilizer coset, rank distinct representatives by their original physical probability. The gap is the log odds of the best against the runner-up. The conditioned noise ensemble at threshold tau consists of the original physical errors whose class gap is at most tau. The decoder sees only the original syndrome and its configured prior. The injected logical class is available to the experiment evaluator.

For X-only IID noise at rate p the log-odds unit per extra bit is log((1−p)/p). For depolarizing noise it is log((1−p)/(p/3)) per extra nonidentity Pauli. The zero-syndrome identity class provides a reference gap determined by the lightest nonidentity stabilizer. The exact result requires the full stabilizer group or an independent minimum-weight certificate. A measured generator witness alone gives an upper bound on that minimum weight.

Small classes use the complete stabilizer span. Where memory permits on larger codes, packed syndrome and logical signatures index all weight-zero through weight-two patterns. For codes of at most 250 qubits with a complete pair index, a targeted meet-in-the-middle lookup also covers weight three. Lower layers certify a global top-two gap when both leading representatives are found there. Larger weights retain distinct one- and two-generator candidate witnesses and interval bounds on the true gap. A candidate-list ranking can present false ties and miss true ones. Reported exact and candidate-inclusive results have separate denominators. The MILP supplement uses original syndrome and logical commutation constraints plus an exclusion of the first representative to audit both optima on a bounded exploratory sample.

Cutoff optimization uses the maximum training Youden J with ties broken toward the smaller cutoff. BP profile tuning minimizes training failures, then total sweeps, then the stable policy label. Evaluation draws have a distinct seed. The training and evaluation streams can contain the same error or syndrome as expected under IID sampling. Rates with no failures or no successes in the training set have no estimable training cutoff. Challenge injections are selected distributions. On odd-weight generators the floor-half cohort puts the two representatives at adjacent weights.

## Kernel and controller scope

Plain decoding uses canonical compiled float64 log-domain sum-product and first syndrome match within 30 sweeps per sector or joint attempt. The training grid adds damping, min-sum, and normalized min-sum. Binary BP decodes both CSS sectors on depolarizing shots under the physical marginal of 2p/3. Joint BP4 on X-only shots uses a positive floor of 10⁻¹² on Z and Y for kernel admission. Scoring and physical posterior calculations still use the true X-only channel.

Beam uses the canonical controlled CSS min-sum controller with width 2, ten root sweeps, five sweeps per branch, two rounds, and up to eight extra units. Its unbranched control uses the same root. The aSCED arm uses a qualified two-splitter ensemble and up to 20 BP4 sweeps per path, with the same scalar profile on the unsplit 20-sweep control. Scalar aSCED is evaluated through 250 qubits. PriorTilt uses the canonical recurrence with a ten-sweep root and four five-sweep tilt rounds. Its no-offset control has the same maximum of 30 sweeps per sector. These are code-capacity mechanism measurements using declared controller budgets. The branch work and number of complete check/variable updates can differ across arms. [Beam Search](https://arxiv.org/html/2512.07057) · [aSCED](https://arxiv.org/html/2605.06547v2) · [PriorTilt](https://arxiv.org/html/2611.13373v1)

A beam path clamps the listed bit assignments. Each aSCED virtual path restricts the candidate to its listed parity equations. The retained mass is the original posterior probability of those restrictions within the recorded normalization support. Four aSCED virtual assignments are checked to partition that support. A decoder can select an original-valid aSCED candidate from a path where the candidate did not satisfy all virtual checks. Both validity flags are retained. PriorTilt adds log-odds offsets to the selected CSS sector. A physical representative with that sector's error indicators x is reweighted by exp(−offset·x) and renormalized. This is the effective tilted model for one round. Under depolarizing noise, the X and Z traces are sector-specific reweightings of the joint support.

An exact-syndrome trace normalizes over all syndrome-compatible physical errors. An exact-planted-class trace does so within the injected stabilizer class. A candidate-list trace normalizes over one shared list of witnesses drawn from the injected class and decoder-discovered original-valid classes. An empty list intersection means no retained candidate in that support satisfies the path. This coincides with a true zero-mass path only in the exact-syndrome scope. Ratios and identities store original and conditioned leaders, their ties, posterior masses, and proposal probabilities. Inspected path trials are stratified by cohort, gap, and plain-decoder outcome. Their rates are conditional on that selection.

## Replaying the study

Use a checkout of `survey_bp` at the pinned **`0ab0db56a0f4ee3e310241a71ec5b259fe1027f1`** revision and the qualified survey Python environment. Give Numba a per-campaign cache directory. The recorded campaign was produced at `adversarial_errors` revision **`fa81fc8a1d607efce22389a30a88d7db6e20c749`**. For exact resume of those run directories, use that producer source and the original `run.json` settings. The current runner provides stricter import provenance and resume checks for a fresh run.

```bash
export PYTHONPATH="src:$SURVEY_PIN/src"
export NUMBA_CACHE_DIR="$STUDY_CACHE"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMBA_NUM_THREADS=1
"$SURVEY_PYTHON" scripts/run_degeneracy_channel.py \
  --survey "$SURVEY_PIN" --output "$OUT/runs/bb72" --codes bb72 \
  --train 768 --shots 3072 --large-shots 1024 --challenges 72 --paths 16
"$SURVEY_PYTHON" scripts/report_degeneracy_channel.py \
  --output "$OUT/report" "$OUT"/runs/*
```

Pass the same source and options plus `--resume` to skip strata with complete manifests. Reproduce other shards by substituting the code key in the command. The levels are 0.02, 0.06, and 0.10 for the X-sector marginal, giving physical depolarizing rates 0.03, 0.09, and 0.15. Source hashes, code identities, cohort seeds, selected policy configurations, sweep caps, and path receipts are recorded per shard.

For any inclusive log-odds cutoff, use `scripts/catalogue_degeneracy_classes.py --cutoff TAU --output OUTPUT.csv.gz RUN_DIR ...`. Include the two `--milp` audit files to reproduce the catalogue's additional certifications. Membership is reported as inside, outside, or unresolved from the saved gap bounds. The exact-syndrome supplement reports the full posterior mixture over classes where its enumeration fits.
