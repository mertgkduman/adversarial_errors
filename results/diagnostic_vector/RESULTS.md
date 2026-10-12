# Marginal-dynamics diagnostic vector

## Which metric retained the most?

- For the 720 Gross configurations with a six-iteration tail, sign-flip rate is best: mean retention AUROC 1.000 and strict directed recovery in 720/720 cases.
- Across the seven primary code examples, absolute time-mean is best: mean orientation-independent retention AUROC 0.959.
- Absolute time-mean is also nearly perfect on Gross (mean directed AUROC 0.9995; 648/720 strict), but color d=3 reverses its usual direction.

Retention AUROC is `max(AUROC, 1 - AUROC)`. It measures whether a scalar contains support information in either direction; it does not establish a universal operational direction.

## Vector

The raw per-qubit vector is:

1. absolute time-mean LLR;
2. mean absolute LLR;
3. RMS deviation;
4. period-two amplitude;
5. sign-flip rate;
6. lag-two RMS residual.

Each component is converted to a tie-aware within-trace percentile. The fixed directions are low absolute time mean, high oscillation magnitude, high sign-flip rate, and low lag-two residual. The features are combined into three equally weighted semantic groups—ambiguity, oscillation, and periodicity—then averaged. No support labels or fitted weights enter the vector construction.

## Results

- Gross, window 6: 720/720 strict recovery, precision@6 1.000, AUROC 1.000.
- Gross, window 20: 504/720 strict recovery, mean precision@6 0.900, mean AUROC 0.998.
- Existing primary examples, window 6: strict recovery for surface d=3, surface d=7, BB72, and the original Gross example (4/7).
- Color d=7 and d=11 have composite AUROC 0.837 and 0.927 but fail strict recovery.
- Color d=3 has AUROC 0.333 and remains the direction-reversing boundary exception.

This is support localization conditional on constructed adversarial errors. Negative controls are still required before treating the vector as a degeneracy detector.

## Artifacts

- `manifest.json`: definitions, fixed directions, grouping, provenance, and hashes.
- `summary.json`: aggregate and per-code evaluation results.
- `evaluation_metrics.csv`: every scalar, group, and composite evaluation row.
- `feature_vectors.npz`: retained raw, directed, grouped, and composite per-qubit vectors.
- `../../notebooks/diagnostic_vector.ipynb`: executed analysis.
- `../../notebooks/diagnostic_vector.html`: rendered analysis.
