# Literature BP-dynamics diagnostics

## Scope

- 19,249 canonical non-complementary half-stabilizer pairs from every eligible X generator in 10 code instances.
- Binary BP and BP4, `p=0.05`, 20 fixed parallel-schedule iterations, no early stopping.
- Six diagnostics: signed LLR accumulation, final-20% probability variation, uncertainty × instability, multistage rewinding score, a per-qubit MS-PI message-sign adaptation, and BP-SF hard-decision flips.
- The BP4 forms are explicitly X-sector projections; the MS-PI score is an adaptation of its published sign-reversal trigger.

## Main result

There is no code-invariant winner. Hard-decision flip count has the highest mean directed AUROC in 11 of 20 code–decoder comparisons, signed accumulation in five, and message-sign changes in four. Surface, BB72, Gross144, 4D toric, and B1 each have at least one perfect mean-AUROC diagnostic. Larger color codes favor low signed accumulation, while X-cube favors signed accumulation for binary BP and message-sign changes for BP4.

Color d=3 is the counterexample. Its best binary directed AUROC is 0.542 and every BP4 score is below chance in the prescribed direction. Signed accumulation has directed AUROC 0.167 but direction-free retention 0.833 under both decoders: it preserves support information while reversing the literature-motivated direction.

Across all pairs, weighted mean directed AUROC is highest for signed accumulation under binary BP (0.9590) and message-sign changes under BP4 (0.9628). These pooled figures are dominated by the 12,474 X-cube pairs and must not be read as code-balanced model selection.

## Artifacts

- `manifest.json`: experiment contract, provenance, source URLs, and all code-level summaries.
- `<code>/pairs.csv.gz`: complete validated pair population.
- `<code>/metrics.csv.gz`: all 12 diagnostic/decoder rows for every pair.
- `<code>/representative.npz`: full scalar traces and all six per-qubit scores for the first pair.
- `<code>/summary.json`: aggregate distribution and ranking statistics.

The report's **Literature diagnostics** tab contains the cross-code summary, source-locked definitions, one sub-tab per code, representative per-qubit vectors, and the complete per-pair results.
