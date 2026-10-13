---
quick_id: 261012-qlc
status: complete
completed: 2026-10-12
---

# B1 exhaustive lifted-product experiment

## Result

Implemented the published B1 quasi-cyclic lifted-product CSS code with parameters `[[882,24,d]]`, `18 <= d <= 24`. The source-locked construction uses lift 63 and the polynomial matrices from Appendix B of Panteleev and Kalachev. Both sectors contain 441 weight-6 checks and every qubit has column weight 3.

Exhaustively enumerated all 4,410 non-complementary half-stabilizer pairs in each sector. All 8,820 pairs have distinct syndromes and passed stabilizer-membership, equal-syndrome, complement, disjointness, partition, and equal-prior validation. Each syndrome was run through binary BP and BP4 for 20 fixed iterations at `p=0.05`, preserving the complete traces and 40 metric rows per pair.

The full-window low absolute time-mean is a perfect B1 support diagnostic in this experiment: AUROC, precision at stabilizer weight, strict recovery rate, and minimum per-instance AUROC are all 1.0 for both sectors and both decoders. The six-iteration window is strong but not universal. The fixed composite vector is worse because `mean_absolute` is highly informative in the opposite direction for B1, reinforcing that diagnostic direction and fusion are code-dependent.

## Verification and artifacts

- 51 tests passed.
- Constructor checks reproduce `n=882`, `k=24`, 441 checks per sector, row weight 6, column weight 3, and CSS commutation.
- Exact B1 count: 8,820 pairs and 8,820 unique syndrome traces per decoder.
- Every stored trace pointer resolves to finite 20-iteration binary and BP4 arrays; all metric counts reconcile.
- The executed notebook validates with no error outputs, and all four updated report figures were visually inspected.
- The combined exhaustive result tree contains approximately 3.0 GiB of local artifacts; large metric and trace files remain Git-ignored but reproducible.
- Implementation commit: `cd74056`; published-results commit: `b8c5ab3`.

Primary report: `notebooks/even_weight_candidates.html`.
