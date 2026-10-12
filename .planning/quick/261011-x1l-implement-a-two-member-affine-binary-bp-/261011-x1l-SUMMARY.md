---
quick_id: 261011-x1l
status: complete
completed: 2026-10-11
implementation_commits:
  - f29569e
  - 73404ea
  - 56a2ded
---

# Two-member affine binary-BP ensemble

## Outcome

Implemented and ran a deterministic two-member affine binary-BP ensemble across all seven primary codes. Each member appends one distinct rank-raising, weight-one splitter row with odd overlap on the selected stabilizer. BP runs on both augmented matrices and the ensemble averages per-iteration `P(error=1)` before converting back to diagnostic LLRs.

## Delivered

- Added validated affine-member construction, oracle-conditioned virtual syndromes, full member traces, probability-space marginal averaging, ensemble hard decisions, and stable identities.
- Added an optional `affine_binary` experiment decoder and a reproducible seven-code campaign covering surface d=3/d=7, color d=3/d=7/d=11, BB72, and Gross144.
- Added 40-test coverage for construction rank, distinct matrices, nonlinear marginal averaging, virtual-syndrome complement behavior, experiment artifacts, and replay.
- Added all affine outcomes, member traces, averaged probabilities, reconstructed LLRs, tail marginals, and support diagnostics to the HTML report.
- Rendered the affine series with its own green chart color and documented the oracle-conditioning limitation throughout the summary and code pages.

## Results

- Every affine run reaches the original syndrome by iteration 2 or 3.
- Six of seven first-representative runs recover the injected error exactly.
- Color d=3 reaches the syndrome but returns a logical failure.
- First-representative tail `|time mean|` is 35.985891 for surface d=7 and 36.043653 for BB72 and Gross144; color d=7/d=11 produce 3.961039/8.201019.
- Tail `mean |LLR|` equals `|time mean|` to numerical precision in all seven runs, showing stable confident evidence rather than sign cancellation.

## Verification

- `./.venv/bin/pytest -q` — 40 passed.
- Replayed all seven affine manifests exactly (`trace_equal` and `discrete_equal`).
- Recomputed all 14 representative probability traces from the two retained member LLR traces and matched the stored ensemble probabilities/LLRs at `1e-12` tolerance.
- Source-backed report build and 91.3 MB portable export succeeded.
- Verified summary and surface d=7 detail content in the live browser, including the green affine series, complete member columns, no alerts, and no document-level overflow at 319 px.

## Commits

- `f29569e` — affine binary-BP ensemble implementation and tests.
- `73404ea` — seven-code affine campaign artifacts and results note.
- `56a2ded` — reviewed report data, affine visualizations, and portable HTML.
