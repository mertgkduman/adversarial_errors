# What the degeneracy channel explains

Small representative gaps identify a population enriched for BP failures. They do not isolate all failures. The strength of the overlap varies with the code, noise model, and decoder. The [complete research report](report/REPORT.md) contains held-out rates, every realized cutoff, separate syndrome and logical failure counts, tuning choices, and uncertainty from unresolved large-code gaps.

The campaign evaluated **159,744 IID shots and 4,380 structured challenges** across ten codes, two physical noise models, and three rates per model. The original shot table has certified top-two gaps on 36,928 IID draws. The pooled catalogue has **124,934 syndrome–class–rate records**, including 8,262 exact gaps after deduplication and additional certificates. At the exact-tie cutoff, 3,218 catalogue records are definitely inside and 20,715 definitely outside. The remaining membership intervals span the cutoff. [Pooled catalogue](syndrome-classes.csv.gz) · [Raw-evidence verification](verification.json)

Tuning improved held-out failure counts in 42 of 60 strata for BP and 46 of 60 for Q-BP, with ties in the remaining strata. In the pooled paired IID counts, tuned BP rescued 4,559 errors and regressed on 624. Tuned Q-BP rescued 4,307 and regressed on 822. These are paired counts over the tested mixture of codes and rates. [Paired tuning outcomes](report/paired-summary.csv)

## Exact code-capacity checks

I enumerated every physical error under both Steane noise laws and under X-only noise for the distance-three toric code. These results use the policies selected on the campaign's training draws, then evaluate their exact physical probabilities over the complete finite error spaces.

| Code and physical law | Decoder | Probability of an exact tie | Failure probability | Failure probability inside ties | Fraction of failures captured by ties |
| --- | --- | ---: | ---: | ---: | ---: |
| Steane, 6% X-only | BP | 5.70% | 9.11% | 86.01% | 53.80% |
| Distance-three toric, 6% X-only | BP | 14.27% | 17.82% | 98.55% | 78.91% |
| Steane, 9% depolarizing | BP | 4.29% | 14.31% | 88.17% | 26.42% |
| Steane, 9% depolarizing | Q-BP | 4.29% | 13.54% | 96.06% | 30.43% |

At 6% X-only noise the exact Youden-optimal threshold is two weight units on Steane and zero on the toric code. At 9% depolarizing noise the exact optimum is one weight unit for both BP and Q-BP on Steane, and the two decoders still have markedly different tradeoffs. The exact sweep reports the thresholds for all tested rates and variants. [Exact weighted outcome and cutoff table](exact/exact-decoder-overlap.csv)

In the 48 fully certified held-out decoder strata, every exact-tie cutoff both missed failures and included successful shots. Training selected cutoffs of zero, one, or two weight units. Those cutoffs captured a median **81.9%** of BP failures at **77.8%** precision and **87.5%** of Q-BP failures at **76.9%** precision across the fully certified strata. Each of the 48 training-selected cutoffs had at least one false positive or false negative on evaluation. [Held-out cutoff table](report/cutoff-summary.csv)

The fully certified Monte Carlo strata also contain 237 exact-tie IID shots where the leading logical class has at least 90% posterior mass. The injected class belongs to the MAP set in 54 of those shots. Each of the four BP variants fails on 53 of those 54 shots. This is evidence of a decoding problem even when the physical model strongly favors the correct class. [Posterior-certainty table](report/posterior-certainty.csv)

## Three interventions on the same exact-tie error

The distance-three toric X-only shot 6 at physical p=2% provides an exact, common-syndrome mechanism example. The original physical posterior has two tied leaders, each with approximately 47.02% probability, and the injected class holds 94.11% of the mass. Plain BP, plain Q-BP, and each intervention's matched control return a syndrome failure. All three interventions return an equivalent correction.

| Intervention on shot 6 | Original posterior retained | Leading representative under the path or effective model | Resulting top-two log gap | Injected class mass under that model |
| --- | ---: | ---: | ---: | ---: |
| Beam, first branch | 52.00% | 90.42% | 3.892 | 90.53% |
| aSCED, first virtual path | 51.00% | 92.19% | 3.892 | 92.23% |
| PriorTilt, first effective prior | 100% of support | 99.52% | 5.449 | 99.56% |

Beam fixes X-error bit 1 to zero. The successful aSCED path conditions on two virtual parities, including the Z-check parity on qubits 0 and 1. Both make one representative sharply preferred inside the selected hypothesis, even as the injected class's share of that restricted distribution falls. PriorTilt retains the support and reweights it under its effective prior. The original physical posterior remains 47.02% per leading representative throughout. These are three ways to guide a decoder toward a consistent correction on one observation. The conditional probabilities refer to the controller's hypotheses or effective model. [Raw path evidence for shot 6](runs/surface/surface/x_bsc/0.02/path_posteriors.jsonl.gz) · [Path-trial outcomes and controls](runs/surface/surface/x_bsc/0.02/path_trials.jsonl.gz)

Across the outcome-enriched path study, every method saw the same **170 certified tied cases** and **91 certified positive-gap cases**. The controls are described in the report. The respective pairs below count rescued and regressed errors. Added beam branches and aSCED traversals incur extra work. PriorTilt and its no-offset control use the same maximum sweep budget. [Path-trial summary](report/path-trial-summary.csv)

| Method | Certified tied cases | Certified positive-gap cases |
| --- | ---: | ---: |
| Beam | 47 / 0 | 4 / 0 |
| aSCED | 58 / 17 | 17 / 0 |
| PriorTilt | 55 / 0 | 6 / 0 |

The full path study retains 9,669 events. In the exact-syndrome scope, 192 aSCED events have zero physical mass, all under X-only noise. The controller's positive BP4 prior floor allows it to explore virtual assignments that have no support under the original X-only channel. The path files preserve these events and the separate extended- and original-syndrome validity flags. [Per-event probabilities](report/path-event-probabilities.csv.gz)

## Larger-code certification

The independent MILP audit proved both leading weights for 57 of 144 selected larger-code cases. Five certified gaps differed from the original candidate-list estimates. The pooled catalogue includes the additional certificates, and keeps conservative intervals for cases where the ranking remains unresolved. The audit subset is selected by score rank and baseline failure status. [BB72 audit](exact/milp-audit-bb72.csv) · [Cross-code audit](exact/milp-audit-cross-code.csv) · [Pooled catalogue](syndrome-classes.csv.gz)
