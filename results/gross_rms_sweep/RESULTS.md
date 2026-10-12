# Gross-code binary RMS sweep

## Result

The six-iteration tail RMS is not a general Gross-code support diagnostic. It strictly separates the selected weight-6 stabilizer support in 72 of 720 configurations (10%). All 72 successes are translations of canonical split 0, the same split used by the original baseline; the other nine split classes fail at every translated generator.

Across the seven existing primary-code traces, the same strict RMS criterion succeeds only for surface d=7 and the original Gross instance. Surface d=3 is partial; color d=3, d=7, d=11, and BB72 fail strict recovery.

Longer-window period-two amplitude is more promising for Gross: it reaches 70% strict recovery over all 20 iterations, with mean precision@6 of 0.867 and mean AUROC of 0.949. It remains split- and window-dependent.

## Scope

- 72 X-sector weight-6 Gross stabilizer generators.
- 10 non-complementary half-splits per generator; 720 configurations total.
- Binary BP with p=0.05, 20 fixed iterations, clip 50, and no damping.
- Primary RMS window: iterations 15–20.
- Strict recovery means every support score is larger than every outside-support score by more than 1e-12.

These results measure support localization conditional on constructed adversarial errors. They do not measure the false-positive rate of a degeneracy detector under ordinary noise.

## Artifacts

- `manifest.json`: configuration, code validation, provenance, and artifact hashes.
- `summary.json`: aggregate results for all metrics and windows.
- `instance_metrics.csv`: per-instance support-ranking results.
- `traces.npz`: retained LLR traces, support masks, syndromes, generator/split indices, and pair hashes.
- `../../notebooks/gross_rms_diagnostic.ipynb`: executed reproducible analysis.
- `../../notebooks/gross_rms_diagnostic.html`: rendered notebook.

All 720 pair hashes and syndromes are unique. Direct BP reruns for instances 0, 137, and 719 reproduce the retained traces exactly.
