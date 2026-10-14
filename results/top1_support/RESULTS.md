# Top-1 degeneracy-support recovery

This campaign asks a weaker, decoder-relevant question than complete support recovery: after applying each metric's predeclared direction, is the **first-ranked qubit** in the full stabilizer support (injected half union complement)?

## Population and scoring

- 63,529 exhaustive half-stabilizer pairs across 22 code/sector cases and 19 distinct codes.
- Binary BP and BP4, p=0.05, 20 fixed parallel iterations, clip 50, no early stopping.
- `deterministic_top1_rate` uses descending score and the smallest qubit index for an exact tie, matching the project's stable ordering.
- `fractional_tie_top1_rate` gives a tied support leader weight `support leaders / all leaders`; it is the expected hit rate under random tie-breaking.
- `any_tied` is optimistic and `all_tied` is conservative. Ground truth is used only to evaluate the selected position.
- Macro rates weight every code/sector case equally; micro rates weight every exhaustive pair equally and are dominated by the largest code families.

## Main findings

- **Binary BP macro winner:** `sign_flip_rate w20` finds a support qubit first in 91.60% of an equally weighted code/sector population (92.16% with fractional tie credit).
- **BP4 macro winner:** `message_sign_changes` reaches 90.96% (90.97% fractional-tie).
- **Pair-weighted micro winner:** `hard_decision_flip_count` for binary BP at 96.40%, and `hard_decision_flip_count` for BP4 at 95.45%.
- At least one metric is perfect on 18/22 binary cases and 18/22 BP4 cases. The main exceptions are color d=7/d=11 and X-cube.
- The weaker top-1 target changes the conclusion from complete-support recovery: sign/message/hard-decision dynamics become more reliable cross-code branch signals than RMS or the fixed composite vector.

## Overall metric ranking

### BINARY

| Metric | Family | Direction | Macro top-1 | Micro top-1 | Fractional ties (macro) | Tie incidence | Chance (macro) |
|---|---|---:|---:|---:|---:|---:|---:|
| `sign_flip_rate w20` | marginal | high | 91.60% | 95.15% | 92.16% | 64.46% | 8.39% |
| `hard_decision_flip_count` | literature | high | 91.38% | 96.40% | 91.56% | 62.92% | 8.39% |
| `abs_time_mean w20` | marginal | low | 91.25% | 91.68% | 91.31% | 10.07% | 8.39% |
| `ambiguity w20` | marginal | high | 91.25% | 91.68% | 91.24% | 1.30% | 8.39% |
| `signed_llr_accumulation` | literature | low | 91.25% | 91.68% | 91.31% | 5.70% | 8.39% |
| `message_sign_changes` | literature | high | 87.61% | 92.68% | 89.39% | 37.04% | 8.39% |
| `abs_time_mean w6` | marginal | low | 72.82% | 48.28% | 72.64% | 15.59% | 8.39% |
| `ambiguity w6` | marginal | high | 72.82% | 48.28% | 72.84% | 7.58% | 8.39% |
| `composite w20` | marginal | high | 66.97% | 63.93% | 66.96% | 1.67% | 8.39% |
| `sign_flip_rate w6` | marginal | high | 63.95% | 43.18% | 65.29% | 87.53% | 8.39% |
| `probability_variation_tail20` | literature | high | 63.30% | 39.75% | 63.14% | 24.36% | 8.39% |
| `rewinding_score` | literature | high | 62.66% | 54.47% | 62.16% | 9.21% | 8.39% |
| `composite w6` | marginal | high | 59.11% | 46.07% | 59.13% | 10.23% | 8.39% |
| `uncertainty_instability_tail20` | literature | high | 55.95% | 41.73% | 54.46% | 23.13% | 8.39% |
| `period_two_amplitude w20` | marginal | high | 54.96% | 70.79% | 54.96% | 10.14% | 8.39% |
| `periodicity w6` | marginal | high | 40.89% | 28.63% | 41.36% | 10.80% | 8.39% |
| `periodicity w20` | marginal | high | 33.16% | 25.36% | 34.19% | 5.32% | 8.39% |
| `period_two_amplitude w6` | marginal | high | 32.33% | 28.07% | 32.41% | 14.16% | 8.39% |
| `rms_deviation w20` | marginal | high | 32.25% | 35.17% | 32.25% | 8.26% | 8.39% |
| `rms_deviation w6` | marginal | high | 29.59% | 22.27% | 29.43% | 12.92% | 8.39% |
| `lag_two_residual w6` | marginal | low | 24.44% | 18.43% | 24.26% | 19.50% | 8.39% |
| `lag_two_residual w20` | marginal | low | 13.45% | 4.81% | 13.45% | 12.87% | 8.39% |
| `oscillation w6` | marginal | high | 11.56% | 6.28% | 11.33% | 13.20% | 8.39% |
| `mean_absolute w6` | marginal | high | 6.49% | 3.23% | 6.46% | 18.50% | 8.39% |
| `oscillation w20` | marginal | high | 6.10% | 5.05% | 6.09% | 6.46% | 8.39% |
| `mean_absolute w20` | marginal | high | 4.55% | 0.01% | 4.55% | 14.88% | 8.39% |

### BP4

| Metric | Family | Direction | Macro top-1 | Micro top-1 | Fractional ties (macro) | Tie incidence | Chance (macro) |
|---|---|---:|---:|---:|---:|---:|---:|
| `message_sign_changes` | literature | high | 90.96% | 95.03% | 90.97% | 25.64% | 8.39% |
| `sign_flip_rate w20` | marginal | high | 90.62% | 94.01% | 91.05% | 45.52% | 8.39% |
| `hard_decision_flip_count` | literature | high | 90.44% | 95.45% | 90.56% | 45.53% | 8.39% |
| `abs_time_mean w20` | marginal | low | 90.36% | 90.65% | 90.25% | 8.37% | 8.39% |
| `ambiguity w20` | marginal | high | 90.36% | 90.65% | 90.38% | 1.54% | 8.39% |
| `signed_llr_accumulation` | literature | low | 90.36% | 90.65% | 90.25% | 5.35% | 8.39% |
| `abs_time_mean w6` | marginal | low | 78.08% | 68.17% | 77.73% | 30.86% | 8.39% |
| `ambiguity w6` | marginal | high | 78.08% | 68.17% | 78.01% | 28.47% | 8.39% |
| `probability_variation_tail20` | literature | high | 71.09% | 38.97% | 70.58% | 48.09% | 8.39% |
| `composite w6` | marginal | high | 68.16% | 62.14% | 68.10% | 27.29% | 8.39% |
| `composite w20` | marginal | high | 66.81% | 64.52% | 66.80% | 1.50% | 8.39% |
| `sign_flip_rate w6` | marginal | high | 62.97% | 39.75% | 64.56% | 86.24% | 8.39% |
| `rewinding_score` | literature | high | 58.73% | 56.08% | 58.85% | 12.61% | 8.39% |
| `uncertainty_instability_tail20` | literature | high | 56.03% | 28.69% | 54.54% | 48.42% | 8.39% |
| `period_two_amplitude w20` | marginal | high | 54.83% | 71.32% | 54.83% | 9.80% | 8.39% |
| `period_two_amplitude w6` | marginal | high | 44.66% | 33.81% | 44.61% | 34.86% | 8.39% |
| `rms_deviation w6` | marginal | high | 40.34% | 33.61% | 40.36% | 34.37% | 8.39% |
| `periodicity w6` | marginal | high | 38.74% | 22.53% | 38.83% | 32.47% | 8.39% |
| `periodicity w20` | marginal | high | 31.31% | 13.31% | 31.10% | 4.03% | 8.39% |
| `rms_deviation w20` | marginal | high | 30.86% | 52.72% | 30.86% | 5.65% | 8.39% |
| `oscillation w6` | marginal | high | 19.53% | 12.93% | 19.44% | 31.27% | 8.39% |
| `lag_two_residual w6` | marginal | low | 17.30% | 10.38% | 17.27% | 40.24% | 8.39% |
| `lag_two_residual w20` | marginal | low | 7.60% | 0.35% | 7.60% | 12.38% | 8.39% |
| `mean_absolute w6` | marginal | high | 6.33% | 2.44% | 6.30% | 39.93% | 8.39% |
| `oscillation w20` | marginal | high | 6.33% | 3.58% | 6.33% | 6.06% | 8.39% |
| `mean_absolute w20` | marginal | high | 4.55% | 0.01% | 4.55% | 12.81% | 8.39% |

## Best metric by code and decoder

Ties at the maximum deterministic top-1 rate are retained.

| Code/sector | Decoder | Best metric(s) | Top-1 rate | Fractional-tie rate | Chance |
|---|---|---|---:|---:|---:|
| b1-lifted-product-882/X | binary | `hard_decision_flip_count`, `message_sign_changes`, `signed_llr_accumulation`, `abs_time_mean w20`, `ambiguity w20`, `period_two_amplitude w20`, `sign_flip_rate w20` | 100.00% | 100.00% | 0.68% |
| b1-lifted-product-882/X | bp4 | `hard_decision_flip_count`, `message_sign_changes`, `signed_llr_accumulation`, `abs_time_mean w20`, `ambiguity w20`, `period_two_amplitude w20`, `sign_flip_rate w20` | 100.00% | 100.00% | 0.68% |
| b1-lifted-product-882/Z | binary | `hard_decision_flip_count`, `message_sign_changes`, `signed_llr_accumulation`, `abs_time_mean w20`, `ambiguity w20`, `period_two_amplitude w20`, `sign_flip_rate w20` | 100.00% | 100.00% | 0.68% |
| b1-lifted-product-882/Z | bp4 | `hard_decision_flip_count`, `message_sign_changes`, `signed_llr_accumulation`, `abs_time_mean w20`, `ambiguity w20`, `period_two_amplitude w20`, `sign_flip_rate w20` | 100.00% | 100.00% | 0.68% |
| bb-108/X | binary | `hard_decision_flip_count`, `message_sign_changes`, `probability_variation_tail20`, `signed_llr_accumulation`, `abs_time_mean w20`, `ambiguity w20`, `composite w20`, `sign_flip_rate w20`, `abs_time_mean w6`, `ambiguity w6`, `composite w6`, `period_two_amplitude w6`, `sign_flip_rate w6` | 100.00% | 100.00% | 5.56% |
| bb-108/X | bp4 | `hard_decision_flip_count`, `message_sign_changes`, `probability_variation_tail20`, `signed_llr_accumulation`, `abs_time_mean w20`, `ambiguity w20`, `composite w20`, `sign_flip_rate w20`, `abs_time_mean w6`, `ambiguity w6`, `period_two_amplitude w6`, `sign_flip_rate w6` | 100.00% | 100.00% | 5.56% |
| bb-288/X | binary | `hard_decision_flip_count`, `message_sign_changes`, `probability_variation_tail20`, `signed_llr_accumulation`, `uncertainty_instability_tail20`, `abs_time_mean w20`, `ambiguity w20`, `period_two_amplitude w20`, `sign_flip_rate w20`, `abs_time_mean w6`, `ambiguity w6` | 100.00% | 100.00% | 2.08% |
| bb-288/X | bp4 | `hard_decision_flip_count`, `message_sign_changes`, `probability_variation_tail20`, `signed_llr_accumulation`, `abs_time_mean w20`, `ambiguity w20`, `period_two_amplitude w20`, `sign_flip_rate w20`, `abs_time_mean w6`, `ambiguity w6` | 100.00% | 100.00% | 2.08% |
| bb-72/X | binary | `hard_decision_flip_count`, `message_sign_changes`, `probability_variation_tail20`, `rewinding_score`, `signed_llr_accumulation`, `uncertainty_instability_tail20`, `abs_time_mean w20`, `ambiguity w20`, `composite w20`, `rms_deviation w20`, `sign_flip_rate w20`, `period_two_amplitude w6` | 100.00% | 100.00% | 8.33% |
| bb-72/X | bp4 | `hard_decision_flip_count`, `message_sign_changes`, `probability_variation_tail20`, `signed_llr_accumulation`, `abs_time_mean w20`, `ambiguity w20`, `composite w20`, `rms_deviation w20`, `sign_flip_rate w20`, `abs_time_mean w6`, `ambiguity w6`, `composite w6`, `period_two_amplitude w6`, `sign_flip_rate w6` | 100.00% | 100.00% | 8.33% |
| bb-90/X | binary | `hard_decision_flip_count`, `message_sign_changes`, `signed_llr_accumulation`, `abs_time_mean w20`, `ambiguity w20`, `composite w20`, `period_two_amplitude w20`, `sign_flip_rate w20`, `abs_time_mean w6`, `ambiguity w6`, `composite w6`, `period_two_amplitude w6`, `rms_deviation w6`, `sign_flip_rate w6` | 100.00% | 100.00% | 6.67% |
| bb-90/X | bp4 | `hard_decision_flip_count`, `message_sign_changes`, `probability_variation_tail20`, `signed_llr_accumulation`, `abs_time_mean w20`, `ambiguity w20`, `composite w20`, `sign_flip_rate w20`, `abs_time_mean w6`, `ambiguity w6`, `composite w6`, `period_two_amplitude w6`, `rms_deviation w6`, `sign_flip_rate w6` | 100.00% | 100.00% | 6.67% |
| color-triangular-d11/X | binary | `composite w20` | 93.04% | 93.04% | 6.31% |
| color-triangular-d11/X | bp4 | `composite w20` | 91.30% | 91.30% | 6.31% |
| color-triangular-d3/X | binary | `mean_absolute w20`, `oscillation w20`, `rms_deviation w20`, `mean_absolute w6`, `oscillation w6`, `rms_deviation w6` | 100.00% | 100.00% | 57.14% |
| color-triangular-d3/X | bp4 | `mean_absolute w20`, `oscillation w20`, `rms_deviation w20`, `mean_absolute w6`, `oscillation w6`, `period_two_amplitude w6`, `rms_deviation w6` | 100.00% | 100.00% | 57.14% |
| color-triangular-d7/X | binary | `signed_llr_accumulation`, `abs_time_mean w20`, `ambiguity w20` | 89.74% | 89.74% | 14.97% |
| color-triangular-d7/X | bp4 | `composite w20` | 84.62% | 84.62% | 14.97% |
| coprime-bb-126/X | binary | `hard_decision_flip_count`, `message_sign_changes`, `probability_variation_tail20`, `rewinding_score`, `signed_llr_accumulation`, `abs_time_mean w20`, `ambiguity w20`, `composite w20`, `sign_flip_rate w20`, `composite w6`, `sign_flip_rate w6` | 100.00% | 100.00% | 4.76% |
| coprime-bb-126/X | bp4 | `hard_decision_flip_count`, `message_sign_changes`, `probability_variation_tail20`, `signed_llr_accumulation`, `abs_time_mean w20`, `ambiguity w20`, `sign_flip_rate w20`, `abs_time_mean w6`, `ambiguity w6`, `composite w6`, `sign_flip_rate w6` | 100.00% | 100.00% | 4.76% |
| coprime-bb-154/X | binary | `hard_decision_flip_count`, `message_sign_changes`, `probability_variation_tail20`, `signed_llr_accumulation`, `abs_time_mean w20`, `ambiguity w20`, `composite w20`, `sign_flip_rate w20`, `sign_flip_rate w6` | 100.00% | 100.00% | 3.90% |
| coprime-bb-154/X | bp4 | `hard_decision_flip_count`, `message_sign_changes`, `probability_variation_tail20`, `signed_llr_accumulation`, `abs_time_mean w20`, `ambiguity w20`, `period_two_amplitude w20`, `sign_flip_rate w20`, `abs_time_mean w6`, `ambiguity w6`, `sign_flip_rate w6` | 100.00% | 100.00% | 3.90% |
| cyclic-hgp-450/X | binary | `hard_decision_flip_count`, `message_sign_changes`, `signed_llr_accumulation`, `abs_time_mean w20`, `ambiguity w20`, `period_two_amplitude w20`, `sign_flip_rate w20` | 100.00% | 100.00% | 1.33% |
| cyclic-hgp-450/X | bp4 | `hard_decision_flip_count`, `message_sign_changes`, `signed_llr_accumulation`, `uncertainty_instability_tail20`, `abs_time_mean w20`, `ambiguity w20`, `period_two_amplitude w20`, `sign_flip_rate w20` | 100.00% | 100.00% | 1.33% |
| gb-254/X | binary | `hard_decision_flip_count`, `message_sign_changes`, `sign_flip_rate w20` | 100.00% | 100.00% | 3.94% |
| gb-254/X | bp4 | `hard_decision_flip_count`, `message_sign_changes`, `sign_flip_rate w20` | 100.00% | 100.00% | 3.94% |
| gross-144/X | binary | `hard_decision_flip_count`, `message_sign_changes`, `signed_llr_accumulation`, `abs_time_mean w20`, `ambiguity w20`, `composite w20`, `sign_flip_rate w20`, `abs_time_mean w6`, `ambiguity w6`, `composite w6`, `sign_flip_rate w6` | 100.00% | 100.00% | 4.17% |
| gross-144/X | bp4 | `hard_decision_flip_count`, `message_sign_changes`, `signed_llr_accumulation`, `uncertainty_instability_tail20`, `abs_time_mean w20`, `ambiguity w20`, `period_two_amplitude w20`, `sign_flip_rate w20`, `abs_time_mean w6`, `ambiguity w6`, `sign_flip_rate w6` | 100.00% | 100.00% | 4.17% |
| lp-tanner-1054/X | binary | `hard_decision_flip_count`, `message_sign_changes`, `signed_llr_accumulation`, `abs_time_mean w20`, `ambiguity w20`, `composite w20`, `period_two_amplitude w20`, `sign_flip_rate w20` | 100.00% | 100.00% | 0.76% |
| lp-tanner-1054/X | bp4 | `hard_decision_flip_count`, `message_sign_changes`, `rewinding_score`, `signed_llr_accumulation`, `abs_time_mean w20`, `ambiguity w20`, `composite w20`, `period_two_amplitude w20`, `rms_deviation w20`, `sign_flip_rate w20`, `abs_time_mean w6`, `ambiguity w6` | 100.00% | 100.00% | 0.76% |
| surface-toric-d3/X | binary | `hard_decision_flip_count`, `probability_variation_tail20`, `rewinding_score`, `signed_llr_accumulation`, `uncertainty_instability_tail20`, `abs_time_mean w20`, `ambiguity w20`, `composite w20`, `sign_flip_rate w20`, `abs_time_mean w6`, `ambiguity w6`, `composite w6`, `sign_flip_rate w6` | 100.00% | 100.00% | 22.22% |
| surface-toric-d3/X | bp4 | `hard_decision_flip_count`, `message_sign_changes`, `probability_variation_tail20`, `rewinding_score`, `signed_llr_accumulation`, `uncertainty_instability_tail20`, `abs_time_mean w20`, `ambiguity w20`, `composite w20`, `sign_flip_rate w20`, `abs_time_mean w6`, `ambiguity w6`, `composite w6`, `sign_flip_rate w6` | 100.00% | 100.00% | 22.22% |
| surface-toric-d7/X | binary | `hard_decision_flip_count`, `probability_variation_tail20`, `rewinding_score`, `signed_llr_accumulation`, `uncertainty_instability_tail20`, `abs_time_mean w20`, `ambiguity w20`, `composite w20`, `periodicity w20`, `sign_flip_rate w20`, `abs_time_mean w6`, `ambiguity w6`, `composite w6`, `sign_flip_rate w6` | 100.00% | 100.00% | 4.08% |
| surface-toric-d7/X | bp4 | `hard_decision_flip_count`, `message_sign_changes`, `probability_variation_tail20`, `rewinding_score`, `signed_llr_accumulation`, `uncertainty_instability_tail20`, `abs_time_mean w20`, `ambiguity w20`, `composite w20`, `periodicity w20`, `sign_flip_rate w20`, `abs_time_mean w6`, `ambiguity w6`, `composite w6`, `sign_flip_rate w6` | 100.00% | 100.00% | 4.08% |
| t1-126/X | binary | `hard_decision_flip_count`, `message_sign_changes`, `probability_variation_tail20`, `signed_llr_accumulation`, `abs_time_mean w20`, `ambiguity w20`, `sign_flip_rate w20`, `abs_time_mean w6`, `ambiguity w6`, `sign_flip_rate w6` | 100.00% | 100.00% | 4.76% |
| t1-126/X | bp4 | `hard_decision_flip_count`, `message_sign_changes`, `signed_llr_accumulation`, `abs_time_mean w20`, `ambiguity w20`, `sign_flip_rate w20`, `composite w6` | 100.00% | 100.00% | 4.76% |
| toric-4d-l2/X | binary | `hard_decision_flip_count`, `message_sign_changes`, `signed_llr_accumulation`, `abs_time_mean w20`, `ambiguity w20`, `sign_flip_rate w20`, `abs_time_mean w6`, `ambiguity w6` | 100.00% | 100.00% | 6.25% |
| toric-4d-l2/X | bp4 | `hard_decision_flip_count`, `message_sign_changes`, `probability_variation_tail20`, `signed_llr_accumulation`, `abs_time_mean w20`, `ambiguity w20`, `sign_flip_rate w20`, `abs_time_mean w6`, `ambiguity w6`, `composite w6`, `period_two_amplitude w6`, `rms_deviation w6` | 100.00% | 100.00% | 6.25% |
| toric-4d-l2/Z | binary | `hard_decision_flip_count`, `message_sign_changes`, `signed_llr_accumulation`, `abs_time_mean w20`, `ambiguity w20`, `sign_flip_rate w20`, `abs_time_mean w6`, `ambiguity w6` | 100.00% | 100.00% | 6.25% |
| toric-4d-l2/Z | bp4 | `hard_decision_flip_count`, `message_sign_changes`, `probability_variation_tail20`, `signed_llr_accumulation`, `abs_time_mean w20`, `ambiguity w20`, `sign_flip_rate w20`, `abs_time_mean w6`, `ambiguity w6`, `composite w6`, `period_two_amplitude w6`, `rms_deviation w6` | 100.00% | 100.00% | 6.25% |
| x-cube-l3/X | binary | `hard_decision_flip_count` | 83.12% | 83.12% | 14.81% |
| x-cube-l3/X | bp4 | `hard_decision_flip_count` | 78.48% | 79.31% | 14.81% |
| x-cube-l3/Z | binary | `rewinding_score` | 77.37% | 66.41% | 4.94% |
| x-cube-l3/Z | bp4 | `rewinding_score`, `composite w6` | 76.95% | 79.44% | 4.94% |

## Interpretation

- Top-1 recovery is intentionally weaker than AUROC, precision at stabilizer weight, or strict full-support separation. A metric may be useful for branching even when it cannot order the entire support first.
- Deterministic and fractional-tie rates should be read together. A large gap means apparent performance depends on qubit-index tie-breaking.
- The chance column is the mean stabilizer-support fraction, not 50%; top-1 rates should be compared with that code-size-dependent baseline.
- These are adversarial half-stabilizer errors at the campaign's fixed decoder settings. They do not directly estimate ordinary random-error decoding performance.

## Artifacts

- `top1_by_code.csv`: every code/sector × decoder × metric aggregate.
- `top1_overall.csv`: macro and micro summaries across all cases.
- `summary.json`: machine-readable population, winners, and complete aggregate rows.
- `manifest.json`: source populations, definitions, decoder configuration, and provenance.
