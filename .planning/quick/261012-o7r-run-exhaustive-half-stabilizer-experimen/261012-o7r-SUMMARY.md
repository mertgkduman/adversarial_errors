---
quick_id: 261012-o7r
status: complete
completed: 2026-10-12
---

# Exhaustive even-weight candidate experiment

## Result

Added deterministic periodic 4D toric L=2 and X-cube L=3 CSS constructors and exhaustively enumerated every non-complementary half of every X/Z generator. All 13,997 pairs passed equal-syndrome, complement, row-space, disjointness, partition, and equal-prior validation.

Ran binary BP and BP4 for 20 fixed parallel iterations at p=0.05. The campaign retained complete traces for 13,943 unique syndromes and separately scored every pair at tail windows 6 and 20. Batched kernels reproduce the original single-instance decoders to absolute tolerance 1e-12.

4D toric is strongly localizable, especially under BP4: window-6 absolute time-mean strictly recovers all supports. X-cube weight-12 cube checks are much harder: absolute time-mean is the best fixed-direction scalar, but no tested score strictly recovers the full support across the population. The fixed diagnostic vector does not dominate the best scalar and loses information when a component's useful direction reverses.

## Verification and artifacts

- 50 tests passed.
- Exact expected counts: 1,280 4D-toric pairs and 12,717 X-cube pairs.
- Metrics rows reconcile at 40 rows per pair; all full trace arrays are finite and every unique-syndrome index is covered.
- Executed notebook and rendered HTML contain no execution errors.
- Four report figures were visually inspected for legibility.
- Large local results occupy approximately 582 MiB and remain reproducible but Git-ignored.

Primary report: `notebooks/even_weight_candidates.html`.
