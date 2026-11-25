# What posterior similarity predicts

The exact product-prior experiment separates two questions. An exact physical tie can be split by a decoder's beliefs or path assignment. A high similarity also defines a subset of trials whose decoding risk can be measured. The second property varies substantially by code and decoder.

## Exact product-prior challenge

Each row below uses the same code-specific coset bank and the same similarity draws across BP variants. The two intervals show how much the extrapolation from a wider separation to a near tie can vary. The denominator is the number of observed trials in the interval.

| Code | Decoder | Similarity [.35, .50) | Similarity [.90, 1] |
| --- | --- | ---: | ---: |
| Surface | BP | 423/478 (88.5%) | 345/345 (100%) |
| Surface | Tuned BP | 257/478 (53.8%) | 345/345 (100%) |
| BB72 | BP | 322/478 (67.4%) | 267/345 (77.4%) |
| BB72 | Tuned Q-BP | 0/478 (0%) | 0/345 (0%) |
| HGP225 | Tuned Q-BP | 241/478 (50.4%) | 155/345 (44.9%) |

Within this X-only challenge the binary and quaternary versions always agreed on whether decoding failed, for both the plain and tuned policies. Three successful surface-code trials selected different correction representatives under the tuned policies. The code and policy mattered strongly in this challenge. HGP225 illustrates that the measured failure rate can decline as the pair becomes more similar.

The fraction of failures captured by a cutoff answers a different question from the conditional error rate. On surface-code plain BP, the interval [.90, 1] failed on all 345 trials and captured 345 of 1,987 failures (17.4%). On BB72 plain BP it captured 267 of 1,322 failures (20.2%). The challenge deliberately samples similarities uniformly, so these capture fractions apply to that sampling law.

The 0.001-wide table has observations in 616 of 650 bins for each BP variant on the eight codes with 2,048 trials, and 524 bins on B1 and LP Tanner. Among populated bins the median is three or two observations, respectively. The advanced subset occupies 117 or 62 bins per code, with a median of one observation. The interval query reports the actual denominator at any resolution.

Beam succeeded on all 128 selected challenges for each of BB72, gross, and BB108. At those same codes, aSCED failed on 47, 46, and 31 trials, respectively, and PriorTilt failed on 44, 40, and 42. These controllers operate with their recorded branch and round budgets. The full report tracks which paths lift the pair tie and whether the selected original-space correction succeeds.

## What changes along a path

In one Steane Beam case at base rate .18, the two visited branches moved the first representative's pair-conditional probability from .5 to 0 and 1, respectively. Beam selected the exact injected representative. In a different Steane PriorTilt case at base rate .06, the first round moved the first representative from .5 to .973 and the next round moved it to .823. The selected correction had the right syndrome and the wrong logical class. The per-round values and final outcomes are in the [Steane witness table](color-controller-splits.csv) and its source traces.

## Fixed-rate IID depolarizing noise

At physical rate .09, the interval [.90, 1] contains only exact ties when its membership is resolved. Surface-code tuned Q-BP failed on 27 of 35 tied draws (77.1%), accounting for 27 of its 56 failures (48.2%). For Steane, it failed on all 21 tied draws, accounting for 21 of its 55 failures (38.2%). For BB72, no draw was proven inside the interval and 356 of 384 draws could cross its cutoff under the retained bounds. The possible failure rate spans 0–100% on those BB72 data. Exact near-tie challenges and large-code IID coverage address different questions.

The [query instructions](README.md), [full trajectory and rate report](REPORT.md), and [range table](range-examples.csv) give per-code and per-decoder evidence.
