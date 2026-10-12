---
quick_id: 261011-vvb
status: complete
completed: 2026-10-11
implementation_commits:
  - 69de4a3
  - 963f48f
  - cb2fb85
---

# Color-code locality and numerical-control study

## Outcome

Extended binary BP and BP4 with deterministic message damping, then ran twelve 60-iteration color d=11 experiments spanning boundary and central stabilizers, multiple half-splits, clipping controls, and damping controls. The resulting traces show that the previously observed d=7/d=11 color plateau is a local boundary-check behavior rather than a uniform property of the code.

## Results

- Posterior symmetry remains exact: first-half and complementary representatives have elementwise-identical traces in every new run.
- Three undamped boundary weight-4 splits have median RMS deviations of `0.003105` for binary BP and `0.006312` for BP4, but split 1 is an irregular exception with RMS `2.815569` and `4.041727`.
- Five sampled central weight-6 splits are more consistently oscillatory, with median RMS deviations of `1.751782` for binary BP and `2.002252` for BP4 and median tail sign-flip counts of `8.33` and `5.00`.
- On the matched interior split, damping 0.5 reduces RMS deviation from `2.219356` to `0.075446` for binary BP and from `3.831334` to `0.113505` for BP4, but raises the nonzero tail bias to `1.538920` and `1.624129`; both remain syndrome failures.
- Lowering the message cap from 50 to 10 removes BP4 clipping events on the matched interior run without removing the large oscillation, so clipping is not its primary cause.
- All 24 new code-decoder outcomes finish in syndrome failure and never match the syndrome.

## Artifacts and verification

- Campaign: `examples/color_locality_controls.toml`
- Raw results: `results/color_locality_controls/`
- Standalone report: `results/adversarial-errors-report.html`
- Reviewed report snapshot: `results/html-report-snapshot.json`
- Report coverage: 19 total experiment instances, 76 representative/decoder outcomes, 149,720 complete trace rows, and 3,118 per-qubit time-averaged marginal rows.
- Tests: `./.venv/bin/pytest -q` — 36 passed.
- Replay: damped interior split-0 run reproduced with identical continuous and discrete traces.
- Report: completed source-backed build and offline export; summary, detailed 60-iteration page, representative selector, dynamic chart horizon, desktop layout, and 390px layout verified.

## Commits

- `69de4a3` — reproducible message damping for binary BP and BP4.
- `963f48f` — distance-11 color locality/control campaign and raw artifacts.
- `cb2fb85` — expanded reviewed snapshot and portable HTML report.
