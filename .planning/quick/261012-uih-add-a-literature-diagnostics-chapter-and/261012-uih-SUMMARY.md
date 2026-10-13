---
quick_id: 261012-uih
status: complete
completed: 2026-10-12
---

# Literature BP-dynamics diagnostics

## Result

Implemented six source-locked dynamics diagnostics: Beam Search signed LLR accumulation, BP–Tesseract tail probability variation and uncertainty × instability, the Multistage Rewinding composite, a clearly labeled per-qubit adaptation of the MS-PI message-sign trigger, and BP-SF hard-decision flip count. Binary BP uses the scalar definitions directly. BP4 uses an explicit CSS X-sector projection, with pure opposing checks for its residual and message terms.

Exhaustively evaluated all 19,249 canonical non-complementary halves of every eligible X stabilizer in 10 code instances. Hard-decision flips win 11 of the 20 code–decoder comparisons, signed accumulation wins five, and message-sign changes win four. No diagnostic is code-invariant. Surface, BB72, Gross144, 4D toric, and B1 have perfect mean-AUROC diagnostics; larger color codes favor signed accumulation; X-cube favors signed accumulation for binary BP and message-sign changes for BP4.

Color d=3 is the decisive exception. Its best binary directed AUROC is 0.542 and every BP4 score is below chance in the prescribed direction. Signed accumulation has directed AUROC 0.167 but direction-free retention 0.833 for both decoders, showing that the score retains support information while reversing direction.

## Verification and artifacts

- All 55 tests pass; opt-in batched instrumentation preserves legacy trace outputs.
- All 230,988 per-pair metric rows are finite, have AUROC in `[0,1]`, and reconcile exactly to all 120 code/decoder/metric summary rows.
- The campaign covers 19,249 pairs and 19,240 distinct syndromes; every pair passed the existing equal-posterior proof bundle.
- The reviewed report contains 38,498 complete pair/decoder rows and 1,526 representative per-qubit vectors, plus all source definitions and aggregate distributions.
- The Data App build completed successfully, the literature summary and color d=3 sub-tab were inspected, and the narrow viewport keeps tables internally scrollable.
- Implementation commit: `da4fdb8`; published-results commit: `e222f5f`; report commit: `ae5c1fb`.

Primary report: `results/adversarial-errors-report.html` (also open at `http://127.0.0.1:4173/?view=1`).
