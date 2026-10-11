# Baseline Half-Stabilizer Experiment Results

## Configuration

- Channel error rate: `p = 0.05`
- Decoder iterations: `20`, always completed without early stopping
- Diagnostic window: final `6` iterations
- Error sector: `X`
- Pair selection: deterministic split of the first eligible stabilizer
- Decoders: binary product-sum BP and quaternary BP4
- Sample size: one complementary pair per code

Every pair passed the algebraic proof checks: equal syndrome, equal weight, equal channel prior, difference equal to the selected stabilizer, and stabilizer equivalence. For every code and decoder, the complete trace for the first representative was bit-for-bit identical to the trace for its complement (`max |delta| = 0`).

## Tail-window diagnostics

Metrics below are aggregated over the complete selected stabilizer support. `|avg|` is the mean absolute six-iteration time-averaged LLR (binary) or identity-versus-local-stabilizer-Pauli contrast (BP4).

| Code | Decoder | Check weight | `|avg|` | RMS deviation | Period-2 amplitude | Mean sign flips | First syndrome match | Final residual class |
|------|---------|-------------:|--------:|--------------:|-------------------:|----------------:|---------------------:|----------------------|
| surface toric d=3 | binary | 4 | 0.0549 | 0.0799 | 0.0784 | 5.00 | never | syndrome failure |
| surface toric d=3 | BP4 | 4 | 0.0140 | 0.2676 | 0.2671 | 5.00 | never | syndrome failure |
| color d=3 | binary | 4 | 2.4277 | 0.0209 | 0.0016 | 0.00 | iteration 2 | syndrome failure |
| color d=3 | BP4 | 4 | 3.0101 | 0.0491 | 0.0072 | 0.00 | iteration 2 | syndrome failure |
| `[[72,12,6]]` BB | binary | 6 | 0.8549 | 3.1382 | 2.7590 | 5.00 | never | syndrome failure |
| `[[72,12,6]]` BB | BP4 | 6 | 1.0543 | 5.9609 | 4.2183 | 3.00 | never | syndrome failure |
| `[[144,12,12]]` gross | binary | 6 | 0.1155 | 32.4635 | 24.0214 | 4.00 | never | syndrome failure |
| `[[144,12,12]]` gross | BP4 | 6 | 2.9509 | 38.7224 | 30.1145 | 4.33 | never | syndrome failure |

## Findings

1. **The complementary representatives are completely indistinguishable to both decoders.** Their full iteration traces are identical, as required by the shared syndrome and symmetric priors.
2. **The surface code shows the cleanest low-marginal adversarial signature.** Binary BP alternates in sign while damping toward zero; BP4 retains an almost exact period-two oscillation. BP4's tail `|avg| = 0.0140` is only about 5% of its period-two amplitude (`0.2671`).
3. **The gross code shows extreme cancellation under time averaging.** Binary BP has a small tail `|avg| = 0.1155` despite RMS deviation `32.46` and period-two amplitude `24.02`. The small average is therefore caused by violent oscillation, not convergence.
4. **The `[[72,12,6]]` code also oscillates strongly**, though the six-iteration average does not cancel as completely: binary `|avg| = 0.8549` versus period-two amplitude `2.7590`; BP4 `|avg| = 1.0543` versus `4.2183`.
5. **The color code behaves differently.** Its support beliefs settle to consistently positive values with almost no sign flips or period-two component. It briefly satisfies the syndrome at iteration 2, but the fixed-cap final decision no longer does. This is a decoder failure without the near-zero time-average signature.
6. **No final hard decision satisfied the syndrome at iteration 20.** The baseline therefore produced eight final syndrome failures. Only the color-code runs ever matched the syndrome, both at iteration 2.

## Numerical caveat

The surface and color runs had no clipping events. BP4 recorded 3,456 clipping events for `[[72,12,6]]` and 6,966 for `[[144,12,12]]`; binary BP recorded four for the gross code. The existence and sign pattern of the large-code oscillations are clear, but their absolute amplitudes should be treated as clip-dependent until a clipping/damping sensitivity sweep is run.

This is a baseline diagnostic campaign, not an ensemble estimate: it uses one stabilizer and one canonical split per code. Statistical claims require sampling stabilizers, splits, channel rates, and iteration windows.
