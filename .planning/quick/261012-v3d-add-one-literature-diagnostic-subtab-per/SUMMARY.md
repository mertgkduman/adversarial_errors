# Quick Task Summary: Literature Diagnostic Metric Tabs

## Outcome

Added six metric-centric subtabs to the report's Literature diagnostics chapter:

- Signed LLR accumulation
- Mean absolute probability change
- Posterior uncertainty × instability
- Composite rewinding score
- Message sign changes
- Hard-decision flip count

Each page places binary BP and BP4 results together, retains all 20 code–decoder aggregate rows, shows headline cross-code results, gives a readable formula and interpretation, links the primary paper, distinguishes exact implementations from adaptations, and documents the paper's tuning and evaluated code families.

## Literature verification

The report copy was checked against the primary arXiv versions of Beam Search Decoder, BP–Tesseract, Multistage Rewinding, MS-PI, and BP-SF. In particular:

- BP–Tesseract's final-20% window, 50-iteration serial sum-product setting, and representative τ/p_gated optimum are recorded.
- Multistage Rewinding's 0.5/0.3/0.2 score weights and principal 11-stage, width-64, top-K=1 setting are recorded.
- MS-PI is clearly labeled as an edge-update trigger whose per-qubit count is our ranking adaptation.
- BP-SF's all-zero initial comparison and representative candidate/trial settings are recorded.
- Every BP4 diagnostic is labeled as an X-sector projection or adaptation where appropriate.

## Verification

- Data app build: passed.
- Portable offline export: passed.
- Full test suite: 55 passed.
- Browser verification: all six subtabs present; each has formula, paper settings, paper codes, both decoder summaries, and a paginated 20-row table.
- Final browser state: report status complete and Literature diagnostics summary open at the localhost preview.

## Commit

- `5e425e3 feat(report): add per-metric literature tabs`
