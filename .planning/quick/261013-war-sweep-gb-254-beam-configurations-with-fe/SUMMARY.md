---
quick_id: 261013-war
status: complete
commit: e7e4a74
completed: 2026-10-13
---

# GB-254 Earlier-Branching, Wider-Beam Sweep — Summary

## Outcome

Earlier branching exposes a strong GB-254 policy difference that the paper-scale 30-iteration, width-8 architecture hid. The selected configuration uses two initial min-sum iterations and beam width 32. Across the three requested low-rate campaigns, signed LLR accumulation is the safer branch selector.

## Architecture screen

- Population: 135 paired challenge errors, with 15 uniformly sampled supports at each weight 4–12.
- Fixed settings: 20 iterations per branch round, 10 rounds, min-sum, warm starts, first-valid return, and signed-LLR path pruning.
- 30×8 and 8×32: zero discordant logical outcomes.
- 4×32: both policies improve by one error but remain tied.
- 2×16 and 2×32: four discordant outcomes each; message-sign changes has one rescue and three regressions.
- The predeclared tie-break selects 2×32 after equal outcome and path discordance.

## IID results

| Physical X rate | Paired trials | Signed-LLR failures | Message-sign failures | Message-sign / signed failures | Rescues | Regressions | Paired exact p |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.1% | 1,722,554,598 | 50 | 165 | 3.30× | 0 | 115 | 4.815e-35 |
| 0.25% | 11,180,520 | 50 | 81 | 1.62× | 1 | 32 | 7.916e-9 |
| 0.5% | 236,753 | 50 | 65 | 1.30× | 0 | 15 | 6.104e-5 |

Pooled across 1,733,971,871 paired iid errors, message-sign branching has 162 regressions and one rescue (pooled paired exact p = 2.805e-47). All three points remain well inside observed error suppression for both selectors.

## Validation

- Exhaustively decoded all 2,731,390 errors through weight 3 under both selected policies; every error succeeds logically.
- Recomputed every summary failure count from 585,378 archived policy rows.
- Verified every recorded result artifact against its SHA-256 hash.
- Full pytest suite passes.
- Data-app build and portable offline export pass.
- Visually inspected the completed `Earlier & wider` report subtab, its tables, source-backed cards, and cleared build status.

## Deliverables

- `scripts/run_gb254_beam_architecture_sweep.py`
- `results/gb254_beam_architecture_sweep/`
- `results/beam-metric-report-snapshot.json`
- `results/beam-metric-comparison-report.html`
- `tests/test_gb254_beam_architecture_sweep.py`

## Interpretation

The decisive intervention is the two-iteration root, not beam width by itself: widths 16 and 32 tie on the balanced screen. In this early-branch regime, message-sign changes remains useful for half-stabilizer support diagnosis but is a worse operational branch selector than signed LLR accumulation for GB-254 first-valid beam decoding.
