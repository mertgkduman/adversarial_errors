---
quick_id: 261013-tbl
title: Measure top-1 degeneracy-support recovery
status: complete
date: 2026-10-13
---

# Goal

Measure how often each implemented diagnostic places a qubit from the full
half-stabilizer degeneracy support first, across the exhaustively enumerated
error populations already used by the project.

# Tasks

1. Add a reusable, tie-aware top-1 support evaluator with deterministic,
   optimistic, conservative, and fractional tie interpretations.
2. Replay or reuse every exhaustive half-stabilizer campaign and score both
   binary BP and BP4 using direct marginal/vector and literature diagnostics.
3. Write compact per-instance, aggregate CSV/JSON, and Markdown results with
   chance baselines, code/decoder/metric winners, and clear population limits.
4. Add tests for top-1 behavior, verify result integrity, update GSD state, and
   commit the implementation and results atomically.
