---
status: complete
---

# Quick Task Summary: Literature Diagnostic Winner Map

## Outcome

Added a dedicated **Best-by-code map** subtab immediately after the Literature diagnostics summary. The page derives winners from the reviewed exhaustive mean directed-AUROC rows and preserves every tied maximum.

The page includes both directions of the mapping:

- code and decoder → tied best diagnostics with their mean AUROC and an absolute-strength interpretation;
- diagnostic → every binary-BP and BP4 code for which it ties for best, plus a tie-inclusive count out of 20 code–decoder contexts.

Color d=3 is explicitly labeled as a weak/reversed-direction exception: message sign changes is the relative winner at 0.542 for binary BP and 0.361 for BP4, so the BP4 result is below chance despite ranking first among the six tested diagnostics.

## Verification

- Winner-map calculation: 20 code–decoder contexts validated.
- Tie-inclusive counts: signed accumulation 15, message signs 13, hard flips 11, probability change 5, rewinding 4, uncertainty × instability 4.
- Data app build: passed.
- Portable offline export: passed and copied to `results/adversarial-errors-report.html`.
- Full test suite: 55 passed.
- Browser verification: the new subtab is navigable, both map tables render, Color d=3 values and the 15/20 signed-accumulation count match the reviewed rows, and the report returns to `complete` status.

## Commit

- `9bfcf77 feat(report): add literature diagnostic winner map`
