---
quick_id: 261011-kjt
status: complete
completed: 2026-10-11
---

# Color-code distance-11 experiment

Ran the half-stabilizer protocol on the `[[91,1,11]]` triangular 6.6.6 color code using p=0.05, 20 fixed binary BP/BP4 iterations, and a six-iteration tail window. The deterministic weight-4 boundary generator was split into two weight-2 errors with exactly equal syndrome and prior.

## Results

- Binary BP: union-support tail mean magnitude `0.871386`, RMS deviation `0.145572`, period-two amplitude `0.00620131`; no syndrome match; final weight-2 syndrome failure; 688 clipping events.
- BP4: union-support tail mean magnitude `0.895569`, RMS deviation `0.229124`, period-two amplitude `0.0140278`; no syndrome match; final weight-2 syndrome failure; 1,260 clipping events.
- The first/complement traces are elementwise identical for both decoders (maximum delta `0`).
- Relative to color d=7, the d=11 tail mean changes by only `-0.0129%` for binary BP and `-0.00034%` for BP4. This supports a finite-horizon local plateau for the selected boundary generator, but clipping makes an amplitude/damping sweep necessary before treating the plateau as robust.

## Artifacts and verification

- Campaign: `examples/color_distance11.toml`
- Raw results: `results/distance11/`
- Standalone report: `results/adversarial-errors-report.html`
- Reviewed report snapshot: `results/html-report-snapshot.json`
- d=11 report coverage: 3,640 complete trace rows and 182 time-averaged per-qubit rows.
- Tests: `PYTHONPATH=src uv run pytest` — 33 passed.
- Report: desktop and 390px layouts verified with the summary progression table and d=11 detail page; no failed resources or runtime exceptions after the final cache-bypassing reload.

## Commits

- `24e7ddf` — distance-11 campaign configuration and raw experiment artifacts.
- `53c5705` — expanded reviewed snapshot and standalone HTML report.
