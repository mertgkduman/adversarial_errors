# Exhaustive 4D toric and X-cube results

The campaign validated and scored 13,997 non-complementary half-stabilizer pairs with binary BP and BP4 at error rate 0.05 for 20 fixed iterations. It retained 13,943 unique-syndrome traces; 54 X-cube Z-sector pairs reused an identical deterministic decode.

## Main findings

- 4D toric L=2, weight-6 generators: at tail window 6, BP4 low absolute time-mean has AUROC 1.0 and strict full-support recovery on all 1,280 X/Z pairs. The composite vector reaches AUROC 1.0 with 99.38% X and 97.19% Z strict recovery.
- X-cube L=3, weight-12 X cube generators: no tested diagnostic strictly recovers the full support across the 12,474-pair population. Low absolute time-mean is best: binary/BP4 mean AUROC 0.7575/0.8165 at window 6 and 0.9387/0.9450 at window 20.
- X-cube L=3, weight-4 Z vertex-plane generators: low absolute time-mean reaches mean AUROC 0.9870 for both decoders, but strict recovery is usually prevented by boundary ties.
- The fixed diagnostic vector is not uniformly better than one metric. It helps 4D toric at window 6, but trails low absolute time-mean in both X-cube sectors. `mean_absolute` is strongly informative in the opposite direction for these candidates, showing that diagnostic direction/fusion is not code-invariant.

## Files

- `manifest.json`: experiment contract, code validation, and case summaries.
- `<code>-<sector>/pairs.csv`: every pair and its trace mapping.
- `<code>-<sector>/metrics.csv`: all per-pair ranking results (local generated artifact).
- `<code>-<sector>/trace_shards/*.npz`: complete traces and derived time averages (local generated artifacts).
- `<code>-<sector>/summary.json`: complete aggregate tables.
- `../../notebooks/even_weight_candidates.html`: rendered analysis report.

The large metrics and trace-shard files are deliberately ignored by Git but remain in the workspace and are exactly reproducible with `scripts/run_even_weight_candidate_sweep.py`.
