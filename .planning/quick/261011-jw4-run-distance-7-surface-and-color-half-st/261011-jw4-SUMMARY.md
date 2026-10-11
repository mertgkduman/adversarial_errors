---
quick_id: 261011-jw4
status: complete
completed: 2026-10-11
---

# Distance-7 surface and color experiments

Ran the existing half-stabilizer protocol at distance 7 for the `[[98,2,7]]` toric surface code and `[[37,1,7]]` triangular 6.6.6 color code using p=0.05, 20 fixed BP/BP4 iterations, and a six-iteration tail window.

## Results

- Surface d=7: binary tail mean magnitude `0.00259096`, period-two amplitude `0.809455`; BP4 tail mean magnitude `0.000304789`, period-two amplitude `0.555758`. Both finish in syndrome failure and never match the syndrome. Binary is unclipped; BP4 records 416 clipping events.
- Color d=7: binary tail mean magnitude `0.871498`, BP4 `0.895572`, with period-two amplitudes `0.006197` and `0.014027`. Both finish in syndrome failure, never match the syndrome, and are unclipped.
- First/complement traces remain elementwise identical for both d=7 codes and both decoders.
- Relative to d=3, the d=7 surface tail mean shrinks about 21x for binary BP and 46x for BP4; the d=7 color tail mean shrinks by about 64–70% but retains a nonzero bias.

## Artifacts and verification

- Campaign: `examples/distance7.toml`
- Raw results: `results/distance7/`
- Standalone report: `results/adversarial-errors-report.html`
- Reviewed report snapshot: `results/html-report-snapshot.json`
- Tests: `PYTHONPATH=src uv run pytest` — 33 passed
- Report: desktop and 390px layouts verified; both d=7 pages, complete tables, charts, controls, and console logs checked.

## Commits

- `9ff8922` — distance-7 campaign and raw experiment artifacts
- `9abcefd` — expanded reviewed snapshot and standalone HTML report
