---
quick_id: 261012-qlc
title: Add B1 lifted-product code and run exhaustive half-stabilizer BP/BP4 experiment
status: complete
created: 2026-10-12
---

# Goal

Implement the published B1 quasi-cyclic generalized-hypergraph/lifted-product code exactly, exhaustively evaluate every canonical half of every weight-6 X/Z generator with binary BP and BP4, and extend the existing even-weight candidate report with B1 results.

# Source-locked construction

- Parameters: `[[882,24,d]]`, `18 <= d <= 24`, lift `ell=63`.
- `A` is the published 7x7 monomial matrix with diagonal `x^27`, cyclic first subdiagonal `x^54`, and cyclic second subdiagonal `1`.
- `B=(1+x+x^6)I_7`.
- Both binary CSS check matrices are `441 x 882`, with generator row weight 6 and column weight 3.
- Primary source: arXiv:1904.02703v3, Appendix B, file `matrices/ghpc_3_3_N882_K24.tex`.

# Tasks

- [x] Add and validate a deterministic B1 constructor, including dimensions, commutation, ranks, weights, and stable identity.
- [x] Extend the exhaustive runner to B1 while retaining every pair record and complete trace shard; avoid redundant rank work for generators already known to be declared rows.
- [x] Run 8,820 canonical half-pairs (4,410 per sector) with the existing p=0.05, 20-iteration binary/BP4 protocol and windows 6/20.
- [x] Rebuild the executed HTML report with B1 comparisons, inspect figures, verify counts/traces/metrics, and open the report.
- [x] Record completion in the quick-task summary and project state with atomic commits.

# Verification

- Constructor tests reproduce `n=882`, `k=24`, 441 checks per sector, row weight 6, column weight 3, and CSS commutation.
- All 8,820 pairs pass equal-syndrome, complement, equal-prior, disjointness, partition, and declared-row membership proofs.
- Each pair has 40 metric rows; every trace index resolves to a finite binary and BP4 trace.
- The notebook executes top-to-bottom and the updated visualizations remain legible.
