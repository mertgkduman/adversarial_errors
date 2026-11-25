# Posterior similarity and exact decoder trajectories

The extension recorded **586 code/channel/case slots** across **10 codes**, with **4,102 decoder-trials** and **368 full-syndrome or full-class posterior events**. Every input pair consists of globally leading, tied representatives of its injected class.

## Range estimates

The dense population contains **580,608 IID draws** from **1,620 rate strata**. The archived-node-seeded advanced subset contains **5,832 draws** across **1,620 strata**. The continuous near-tie challenge contains **18,432 exact-gap trials**.
Exact gap certification covers 127,028 of the 580,608 dense IID draws (21.9%). The remaining draws retain rigorous gap intervals.

Similarity is runner-up probability divided by best-representative probability. A value of one is a tie. At a fixed homogeneous rate, available scores occupy a discrete lattice. The dense experiment supplies 81 physical-rate nodes per law and code. Its aggregate is a prespecified rate mixture. The separate heterogeneous X-only challenge gives continuously spaced exact similarities from 0.35 to 1 at a nominal reference rate of 6%. Its rate applies to the selected exact cosets and recorded prior construction.

Query any interval using the [range index](similarity.sqlite) and the command in [README](README.md). The output includes the proven member counts, unresolved memberships, separate syndrome and logical errors, and sharp empirical bounds from the retained intervals. Empty intervals have an undefined rate.
The [0.001-wide bin table](near-tie-bins-0.001.csv.gz) includes every empty bin. The [four-code plot](near-tie-rates.png) uses wider 0.025 bins for display.

| Code | Decoder | Population | Similarity interval | Proven shots | Failures | Proven-member rate | Unresolved |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| bb72 | asced | exact near-tie | 0.90–0.91 | 0 | 0 | undefined | 0 |
| bb72 | asced | exact near-tie | 0.98–0.99 | 3 | 2 | 66.7% | 0 |
| bb72 | bp | exact near-tie | 0.90–0.91 | 33 | 33 | 100.0% | 0 |
| bb72 | bp | exact near-tie | 0.98–0.99 | 38 | 10 | 26.3% | 0 |
| bb72 | qbp_tuned | exact near-tie | 0.90–0.91 | 33 | 0 | 0.0% | 0 |
| bb72 | qbp_tuned | exact near-tie | 0.98–0.99 | 38 | 0 | 0.0% | 0 |
| color | asced | exact near-tie | 0.90–0.91 | 0 | 0 | undefined | 0 |
| color | asced | exact near-tie | 0.98–0.99 | 3 | 2 | 66.7% | 0 |
| color | bp | exact near-tie | 0.90–0.91 | 33 | 33 | 100.0% | 0 |
| color | bp | exact near-tie | 0.98–0.99 | 38 | 38 | 100.0% | 0 |
| color | qbp_tuned | exact near-tie | 0.90–0.91 | 33 | 19 | 57.6% | 0 |
| color | qbp_tuned | exact near-tie | 0.98–0.99 | 38 | 26 | 68.4% | 0 |
| lp-tanner | asced | exact near-tie | 0.90–0.91 | 2 | 0 | 0.0% | 0 |
| lp-tanner | asced | exact near-tie | 0.98–0.99 | 0 | 0 | undefined | 0 |
| lp-tanner | bp | exact near-tie | 0.90–0.91 | 14 | 11 | 78.6% | 0 |
| lp-tanner | bp | exact near-tie | 0.98–0.99 | 16 | 8 | 50.0% | 0 |
| lp-tanner | qbp_tuned | exact near-tie | 0.90–0.91 | 14 | 0 | 0.0% | 0 |
| lp-tanner | qbp_tuned | exact near-tie | 0.98–0.99 | 16 | 0 | 0.0% | 0 |

## Where the traced decoders broke a tie

For BP and Q-BP, the recorded separation is in the product of the decoder's per-qubit marginals. A split during the operational trace precedes or coincides with its first valid syndrome. The full fixed-cap trace is retained separately. For beam and aSCED, probability is conditioned on the visited hypothesis. PriorTilt uses the effective prior of the recorded round. The original physical pair remains tied throughout the uniform-prior trace.

The coverage table distinguishes any live split from a live split accompanied by a syndrome-valid correction in the injected logical class. Each count uses distinct observed syndromes within channel and code. The two physical channels can contain the same underlying pair.

| Code | Decoder | Cases across channels | Live splits | Distinct splitting syndromes | Valid same-class with split |
| --- | --- | ---: | ---: | ---: | ---: |
| 4d-toric | asced | 64 | 0 | 0 | 0 |
| 4d-toric | beam | 64 | 38 | 19 | 12 |
| 4d-toric | bp | 64 | 0 | 0 | 0 |
| 4d-toric | bp_tuned | 64 | 12 | 6 | 0 |
| 4d-toric | priortilt | 64 | 46 | 23 | 10 |
| 4d-toric | qbp | 64 | 0 | 0 | 0 |
| 4d-toric | qbp_tuned | 64 | 13 | 7 | 0 |
| a5 | asced | 64 | 0 | 0 | 0 |
| a5 | beam | 64 | 56 | 28 | 54 |
| a5 | bp | 64 | 64 | 32 | 32 |
| a5 | bp_tuned | 64 | 36 | 18 | 36 |
| a5 | priortilt | 64 | 64 | 32 | 38 |
| a5 | qbp | 64 | 64 | 32 | 29 |
| a5 | qbp_tuned | 64 | 48 | 29 | 41 |
| b1 | asced | 64 | 0 | 0 | 0 |
| b1 | beam | 64 | 64 | 32 | 60 |
| b1 | bp | 64 | 64 | 32 | 42 |
| b1 | bp_tuned | 64 | 58 | 29 | 0 |
| b1 | priortilt | 64 | 62 | 31 | 20 |
| b1 | qbp | 64 | 64 | 32 | 30 |
| b1 | qbp_tuned | 64 | 29 | 29 | 0 |
| bb108 | asced | 64 | 20 | 10 | 20 |
| bb108 | beam | 64 | 42 | 21 | 12 |
| bb108 | bp | 64 | 64 | 32 | 32 |
| bb108 | bp_tuned | 64 | 39 | 32 | 19 |
| bb108 | priortilt | 64 | 64 | 32 | 40 |
| bb108 | qbp | 64 | 64 | 32 | 31 |
| bb108 | qbp_tuned | 64 | 35 | 32 | 19 |
| bb72 | asced | 64 | 0 | 0 | 0 |
| bb72 | beam | 64 | 56 | 28 | 0 |
| bb72 | bp | 64 | 0 | 0 | 0 |
| bb72 | bp_tuned | 64 | 0 | 0 | 0 |
| bb72 | priortilt | 64 | 60 | 30 | 28 |
| bb72 | qbp | 64 | 0 | 0 | 0 |
| bb72 | qbp_tuned | 64 | 0 | 0 | 0 |
| color | asced | 14 | 10 | 5 | 0 |
| color | beam | 14 | 0 | 0 | 0 |
| color | bp | 14 | 8 | 4 | 0 |
| color | bp_tuned | 14 | 8 | 4 | 0 |
| color | priortilt | 14 | 0 | 0 | 0 |
| color | qbp | 14 | 9 | 5 | 0 |
| color | qbp_tuned | 14 | 9 | 5 | 0 |
| gross | asced | 64 | 0 | 0 | 0 |
| gross | beam | 64 | 58 | 29 | 34 |
| gross | bp | 64 | 40 | 20 | 28 |
| gross | bp_tuned | 64 | 20 | 20 | 14 |
| gross | priortilt | 64 | 64 | 32 | 26 |
| gross | qbp | 64 | 40 | 20 | 28 |
| gross | qbp_tuned | 64 | 20 | 20 | 8 |
| hgp225 | asced | 64 | 0 | 0 | 0 |
| hgp225 | beam | 64 | 28 | 14 | 4 |
| hgp225 | bp | 64 | 56 | 28 | 0 |
| hgp225 | bp_tuned | 64 | 37 | 20 | 8 |
| hgp225 | priortilt | 64 | 56 | 28 | 4 |
| hgp225 | qbp | 64 | 60 | 32 | 2 |
| hgp225 | qbp_tuned | 64 | 37 | 20 | 8 |
| lp-tanner | asced | 64 | 0 | 0 | 0 |
| lp-tanner | beam | 64 | 64 | 32 | 58 |
| lp-tanner | bp | 64 | 64 | 32 | 64 |
| lp-tanner | bp_tuned | 64 | 64 | 32 | 64 |
| lp-tanner | priortilt | 64 | 64 | 32 | 22 |
| lp-tanner | qbp | 64 | 64 | 32 | 64 |
| lp-tanner | qbp_tuned | 64 | 64 | 32 | 64 |
| surface | asced | 60 | 28 | 14 | 5 |
| surface | beam | 60 | 6 | 3 | 2 |
| surface | bp | 60 | 26 | 13 | 0 |
| surface | bp_tuned | 60 | 26 | 13 | 0 |
| surface | priortilt | 60 | 10 | 5 | 0 |
| surface | qbp | 60 | 27 | 14 | 0 |
| surface | qbp_tuned | 60 | 26 | 13 | 0 |

The following cells produced fewer than two live splits in the uniform-prior trace sample.
- 4d-toric, asced (0)
- 4d-toric, bp (0)
- 4d-toric, qbp (0)
- a5, asced (0)
- b1, asced (0)
- bb72, asced (0)
- bb72, bp (0)
- bb72, bp_tuned (0)
- bb72, qbp (0)
- bb72, qbp_tuned (0)
- color, beam (0)
- color, priortilt (0)
- gross, asced (0)
- hgp225, asced (0)
- lp-tanner, asced (0)

## Decoder separation with an exact physical tie

223 additional exact pairs were replayed with heterogeneous priors. The experiment only increases log costs outside the union of the two tied supports. It leaves their physical odds equal and preserves their joint minimum within the logical class. The recorded soft or path separation therefore comes from decoding under those priors.

| Code | BP | Tuned BP | Q-BP | Tuned Q-BP | Beam | aSCED | PriorTilt |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4d-toric | 24 | 30 | 24 | 31 | 36 | 8 | 45 |
| a5 | 56 | 30 | 56 | 41 | 48 | 8 | 53 |
| b1 | 56 | 53 | 56 | 53 | 56 | 8 | 55 |
| bb108 | 56 | 56 | 56 | 56 | 45 | 18 | 56 |
| bb72 | 24 | 24 | 24 | 24 | 52 | 8 | 54 |
| color | 4 | 4 | 5 | 5 | 2 | 6 | 4 |
| gross | 44 | 23 | 44 | 23 | 52 | 8 | 56 |
| hgp225 | 52 | 43 | 56 | 43 | 29 | 8 | 50 |
| lp-tanner | 56 | 56 | 56 | 56 | 56 | 8 | 56 |
| surface | 34 | 29 | 35 | 29 | 7 | 18 | 12 |

The table counts distinct splitting syndromes across the uniform, tie-preserving, and fixed-aSCED-splitter cohorts. For Steane, the ordinary trajectory cohorts did not give multiple Beam or PriorTilt splits. A separate prior-profile search retained the first separation per syndrome. The searched base rates ran from .06 to .49, with additional positive costs outside the pair support. This search supplies examples of the mechanisms at stronger noise levels and gives no estimate of their frequency.

The [Steane controller witness table](color-controller-splits.csv) records the actual base rate, first separated probability, and logical outcome for each case.

## Controlled breaks and fixed aSCED splitter tests

The controlled product-prior replay contains **210 trajectories**, three distinct source cases per code and method. Starting at the uniform physical tie, the recorded prior changes the exact pair odds before decoding. 195 trajectories exhibit an unequal decoder pair score or path conditional during execution and 202 return a valid correction in the planted class.

| Code | Decoder | Controlled traces | Unequal during execution | Probability moved from physical prior | Successful correction |
| --- | --- | ---: | ---: | ---: | ---: |
| 4d-toric | asced | 3 | 3 | 0 | 3 |
| 4d-toric | beam | 3 | 1 | 0 | 3 |
| 4d-toric | bp | 3 | 3 | 3 | 3 |
| 4d-toric | bp_tuned | 3 | 3 | 3 | 3 |
| 4d-toric | priortilt | 3 | 1 | 1 | 3 |
| 4d-toric | qbp | 3 | 3 | 3 | 3 |
| 4d-toric | qbp_tuned | 3 | 3 | 3 | 3 |
| a5 | asced | 3 | 3 | 0 | 3 |
| a5 | beam | 3 | 3 | 3 | 3 |
| a5 | bp | 3 | 3 | 3 | 3 |
| a5 | bp_tuned | 3 | 3 | 3 | 3 |
| a5 | priortilt | 3 | 1 | 1 | 3 |
| a5 | qbp | 3 | 3 | 3 | 3 |
| a5 | qbp_tuned | 3 | 3 | 3 | 3 |
| b1 | asced | 3 | 3 | 0 | 3 |
| b1 | beam | 3 | 3 | 3 | 3 |
| b1 | bp | 3 | 3 | 3 | 3 |
| b1 | bp_tuned | 3 | 3 | 3 | 3 |
| b1 | priortilt | 3 | 3 | 3 | 1 |
| b1 | qbp | 3 | 3 | 3 | 3 |
| b1 | qbp_tuned | 3 | 3 | 3 | 3 |
| bb108 | asced | 3 | 3 | 0 | 3 |
| bb108 | beam | 3 | 3 | 3 | 3 |
| bb108 | bp | 3 | 3 | 3 | 3 |
| bb108 | bp_tuned | 3 | 3 | 3 | 3 |
| bb108 | priortilt | 3 | 3 | 3 | 3 |
| bb108 | qbp | 3 | 3 | 3 | 3 |
| bb108 | qbp_tuned | 3 | 3 | 3 | 3 |
| bb72 | asced | 3 | 3 | 0 | 3 |
| bb72 | beam | 3 | 3 | 3 | 3 |
| bb72 | bp | 3 | 3 | 3 | 3 |
| bb72 | bp_tuned | 3 | 3 | 3 | 3 |
| bb72 | priortilt | 3 | 3 | 3 | 3 |
| bb72 | qbp | 3 | 3 | 3 | 3 |
| bb72 | qbp_tuned | 3 | 3 | 3 | 3 |
| color | asced | 3 | 3 | 2 | 3 |
| color | beam | 3 | 0 | 0 | 3 |
| color | bp | 3 | 3 | 3 | 0 |
| color | bp_tuned | 3 | 3 | 3 | 3 |
| color | priortilt | 3 | 1 | 0 | 3 |
| color | qbp | 3 | 3 | 3 | 0 |
| color | qbp_tuned | 3 | 3 | 3 | 3 |
| gross | asced | 3 | 3 | 0 | 3 |
| gross | beam | 3 | 3 | 3 | 3 |
| gross | bp | 3 | 3 | 3 | 3 |
| gross | bp_tuned | 3 | 3 | 3 | 3 |
| gross | priortilt | 3 | 3 | 3 | 3 |
| gross | qbp | 3 | 3 | 3 | 3 |
| gross | qbp_tuned | 3 | 3 | 3 | 3 |
| hgp225 | asced | 3 | 3 | 0 | 3 |
| hgp225 | beam | 3 | 2 | 2 | 3 |
| hgp225 | bp | 3 | 3 | 3 | 3 |
| hgp225 | bp_tuned | 3 | 3 | 3 | 3 |
| hgp225 | priortilt | 3 | 2 | 2 | 3 |
| hgp225 | qbp | 3 | 3 | 3 | 3 |
| hgp225 | qbp_tuned | 3 | 3 | 3 | 3 |
| lp-tanner | asced | 3 | 3 | 0 | 3 |
| lp-tanner | beam | 3 | 3 | 3 | 3 |
| lp-tanner | bp | 3 | 3 | 3 | 3 |
| lp-tanner | bp_tuned | 3 | 3 | 3 | 3 |
| lp-tanner | priortilt | 3 | 3 | 3 | 3 |
| lp-tanner | qbp | 3 | 3 | 3 | 3 |
| lp-tanner | qbp_tuned | 3 | 3 | 3 | 3 |
| surface | asced | 3 | 3 | 1 | 3 |
| surface | beam | 3 | 2 | 2 | 3 |
| surface | bp | 3 | 3 | 3 | 3 |
| surface | bp_tuned | 3 | 3 | 3 | 3 |
| surface | priortilt | 3 | 2 | 2 | 3 |
| surface | qbp | 3 | 3 | 3 | 3 |
| surface | qbp_tuned | 3 | 3 | 3 | 3 |

A separate cohort selected **78 exact ties** for which the fixed canonical aSCED splitter assigns the two representatives to different paths. For every case, those two paths give opposite point masses conditional on the pair. aSCED's selected correction succeeds on 59 cases. This cohort conditions on splitter overlap by construction.

[Per-channel coverage](trajectory-coverage.csv) · [Recorded split examples](split-examples.jsonl.gz) · [Complete pair-belief trajectories](pair-belief-trajectories.jsonl.gz) · [Exact normalized path overlays](exact-normalized-paths.jsonl.gz) · [Controlled replay outcomes](controlled-traces.csv) · [Fixed splitter outcomes](splitter-coverage.csv) · [Tie-preserving coverage](preserved-tie-coverage.csv) · [Tie-preserving witnesses](preserved-tie-witnesses.jsonl.gz) · [Range examples](range-examples.csv)
