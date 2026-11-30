# Online cost and statistical uncertainty

For 256 matched IID phase-error draws at each code/rate, the following table reports the median of each *per-draw sum* of measured CPU times. The bound pipeline includes the native SPA decoder, a separately executed five-sweep SPA diagnostic, and the greedy disjoint-check bound. The MC pipeline additionally draws and checks 2,048 complete independent proposals. The original benchmark executes SPA and the five-sweep diagnostic as separate calls. These measurements therefore include duplicate work and are not a benchmark of a redesigned decoder that reuses SPA messages. These measurements used the campaign bound kernel before the rare-parity numerical guard. An alternating-call replay on six retained Gross144 belief states measured median bound time of 350 µs before and 473 µs after the guard. [Numerical audit](../metrics/numerical-audit.json)

Other controllers and diagnostic instrumentation share the same host. Treat the observed wall times as experimental costs, without an inference about optimized production latency.

| Code | p | SPA median ms | SPA + early BP + bound median ms | SPA + early BP + bound + MC median ms | MC zero hits / 256 |
|---|---:|---:|---:|---:|---:|
| BB72 | .02 | .163 | .664 | 7.815 | 2 |
| BB72 | .06 | .203 | .749 | 8.225 | 42 |
| BB72 | .10 | 1.053 | 1.742 | 12.195 | 166 |
| Gross144 | .02 | .242 | 1.095 | 28.180 | 5 |
| Gross144 | .06 | .362 | 1.409 | 28.762 | 63 |
| Gross144 | .10 | 1.863 | 2.853 | 30.829 | 227 |

The paired median of the ratio (SPA + bound pipeline)/SPA ranges from 1.51 to 4.88 across these six cells. It is calculated shot by shot and then summarized, so it differs from the ratio of displayed medians. Including the Python/NumPy MC pipeline gives a paired median ratio of 12.1 to 118.8. These rows do not measure any decrease in subsequent intervention work. The bound remains a scientific diagnostic; a complete online performance claim would need a paired controller using the bound and measuring the combined path.

The raw shot file includes every acceptance count and the two-sided 95% Clopper–Pearson interval for product acceptance A, with its transformed interval for D. For zero accepted proposals the upper endpoint for A is approximately 0.00180, and the corresponding lower endpoint for D is approximately 9.12 bits. The upper endpoint for D is unbounded and is represented by a blank value, not a numerical point estimate. These are per-shot intervals, without a simultaneous-coverage adjustment across shots. The sampled product is formed from five-sweep BP beliefs, so its acceptance is a property of those approximate beliefs and the syndrome constraint.

For SPA on the same independent physical draws, 95% Wilson intervals for syndrome failure are given below. A repeated syndrome can occur in different independent physical draws, and is a valid repeat for estimating the IID physical error rate. Repeated syndromes do not create independent inference problems for model evaluation.

| Code | p | Failures / 256 | Rate | 95% Wilson interval |
|---|---:|---:|---:|---:|
| BB72 | .02 | 2 | 0.78% | 0.21–2.80% |
| BB72 | .06 | 32 | 12.50% | 9.00–17.11% |
| BB72 | .10 | 152 | 59.38% | 53.26–65.21% |
| Gross144 | .02 | 0 | 0.00% | 0.00–1.48% |
| Gross144 | .06 | 30 | 11.72% | 8.33–16.24% |
| Gross144 | .10 | 171 | 66.80% | 60.82–72.28% |

Total-error intervals, which include a wrong logical class after a valid correction, are in the same CSV. The sampled true logical label is used only for evaluating outcomes, not selecting a channel.

For the exact toric stabilizer state at p=.06, four randomized decoder seeds per fixed syndrome allow the following descriptive separation of variation in restricted mean work. Failed runs contribute the 50-sweep cap. The mean within-syndrome seed variance is calculated with the sample variance across four seeds. The noise-corrected between-syndrome variance subtracts mean within-syndrome variance divided by four from variance of the four-seed syndrome means, truncating negative estimates to zero. The subtraction is a simple method-of-moments estimate and relies on comparable, independent indexed policy seeds; it is not a confidence interval.

| Decoder | D syndrome interval | Syndrome mass | Between-syndrome SD of seed means | RMS within-syndrome seed SD | Noise-corrected between SD |
|---|---:|---:|---:|---:|---:|
| PriorTilt | [.5,1) | 1.27% | 16.13 | 7.69 | 15.67 |
| PriorTilt | [2,4) | 9.21% | 8.54 | 4.95 | 8.17 |
| PriorTilt | [4,8) | 4.58% | 14.38 | 8.56 | 13.73 |
| Relay | [.5,1) | 1.27% | 17.19 | 8.75 | 16.62 |
| Relay | [2,4) | 9.21% | 9.60 | 6.21 | 9.08 |
| Relay | [4,8) | 4.58% | 15.62 | 9.55 | 14.87 |

These are standard deviations in sweeps rather than intervention-round counts. In all these intervals the estimated dispersion between syndrome instances remains substantial after the seed-mean correction. The [per-bin table](dispersion-by-bin.csv) gives all occupied intervals; the [paired cost table](cost-paired.csv), [shot-level intervals](cost-shot-intervals.csv.gz) and [SPA intervals](iid-spa-wilson.csv) provide the underlying records. Reproduce with `OPENBLAS_NUM_THREADS=1 ../survey_bp/.venv/bin/python scripts/phase_cost_uncertainty.py` from the repository root.
