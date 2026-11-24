# Code-capacity degeneracy channel

The catalogue contains **159,744 IID shots** and **4,380 structured challenges** across **60 complete strata** on **10 codes**. Top-two representative gaps are certified for **36,928 IID shots (23.1%)**.

A channel cutoff includes an error when the two leading distinct representatives of its injected logical class differ by at most the specified log posterior odds. The catalogue preserves the syndrome, logical label and error coordinates so repeated observations can be joined without merging logically inequivalent errors. A score from a restricted search is a candidate gap and can differ in either direction from the global gap. The injected error supplies a class witness to the evaluator. A decoder receives only its observations and configured prior. For the X-only binary and uniform depolarizing models, respectively, physical log odds are the weight gap multiplied by $\log((1-p)/p)$ or $\log(3(1-p)/p)$. The cutoff table records both scales. Identity and the lightest nonidentity stabilizer set the zero-syndrome endpoint within the trivial class. The table divides by that weight for a normalized cutoff wherever the endpoint is exact. A known stabilizer witness provides a valid upper bound even where the minimum stabilizer weight remains unresolved.

## How closely failures match the channel

Among the **48** fully certified IID decoder strata with defined precision and recall, the equal-posterior cutoff missed failures in **48** and included successful shots in **48**.

Among **48** fully certified IID decoder strata with training-selected cutoffs, **0** had zero false positives and zero false negatives on this finite evaluation sample.

| Decoder | Fully certified strata with defined overlap | Median equal-gap precision | Median equal-gap recall |
| --- | ---: | ---: | ---: |
| BP | 12 | 95.4% | 38.5% |
| Tuned BP | 12 | 95.4% | 38.5% |
| Q-BP | 12 | 97.2% | 50.7% |
| Tuned Q-BP | 12 | 93.5% | 50.4% |

Precision is the failure fraction inside the channel. Recall is the fraction of failures captured. The cutoff sweeps include every realized weight gap and an empty-set endpoint. The channel is constant between adjacent realized gaps. The highlighted operating points maximize Youden's J on training, with ties resolved toward the smaller cutoff. The report evaluates those frozen cutoffs on new IID draws. An undefined metric has a zero denominator.

Partially certified samples have two analyses. The certified slice describes only that subset, and the candidate-inclusive analysis describes the search score. The cutoff CSV also gives worst-case all-shot overlap bounds by assigning every known gap interval wholly inside or outside the cutoff, then allowing the remaining unresolved statuses to vary. Compare precision to failure prevalence in the same sample. The certified-only and candidate-inclusive samples can have different failure prevalence.

![Gap-zero overlap plots](gap-zero-overlap.png)

![Selected cutoff curves](selected-cutoff-curves.png)

## IID decoder and cutoff results

Each decoder uses the same physical shots within a stratum. Under depolarizing noise the binary decoder runs independent CSS sectors with component rate $2p/3$. BP4 uses a joint Pauli prior. On X-only data its canonical prior uses a $10^{-12}$ floor on Z and Y. Its physical gap is still evaluated under the X-only channel. Binary work on depolarizing shots sums both sectors, so the sweep column uses architecture-specific units. The tuned policies minimize failure count on the declared training grid, then use training sweeps and stable policy label to break ties. Showcased cutoffs use candidate-inclusive scores where coverage is partial.

| Code | Channel | Physical p | Decoder | Policy | Shots | Syndrome fail | Logical fail | All fail (95% CI) | Mean sweeps | Certified | Equal-gap precision / recall | Frozen cutoff and precision / recall |
| --- | --- | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| 4d-toric | depolarizing | 3.0% | BP | spa | 3,072 | 246 | 45 | 9.5% [8.5%, 10.6%] | 5.45 | 0 | 62.5% / 1.7% | 2, 20.6% / 34.0% |
| 4d-toric | depolarizing | 3.0% | Tuned BP | spa-d.5 | 3,072 | 185 | 80 | 8.6% [7.7%, 9.7%] | 4.59 | 0 | 62.5% / 1.9% | 2, 17.9% / 32.5% |
| 4d-toric | depolarizing | 3.0% | Q-BP | spa | 3,072 | 113 | 22 | 4.4% [3.7%, 5.2%] | 2.87 | 0 | 12.5% / 0.7% | 2, 8.3% / 29.6% |
| 4d-toric | depolarizing | 3.0% | Tuned Q-BP | spa-d.5 | 3,072 | 32 | 35 | 2.2% [1.7%, 2.8%] | 1.84 | 0 | 12.5% / 1.5% | 4, 2.5% / 100.0% |
| 4d-toric | depolarizing | 9.0% | BP | spa | 3,072 | 1,120 | 536 | 53.9% [52.1%, 55.7%] | 19.34 | 1 | 65.5% / 9.3% | 2, 59.1% / 83.5% |
| 4d-toric | depolarizing | 9.0% | Tuned BP | spa-d.5 | 3,072 | 492 | 948 | 46.9% [45.1%, 48.6%] | 12.52 | 1 | 58.7% / 9.6% | 2, 51.2% / 83.2% |
| 4d-toric | depolarizing | 9.0% | Q-BP | spa | 3,072 | 536 | 383 | 29.9% [28.3%, 31.6%] | 9.59 | 1 | 52.3% / 13.4% | 1, 43.2% / 44.9% |
| 4d-toric | depolarizing | 9.0% | Tuned Q-BP | spa-d.5 | 3,072 | 47 | 643 | 22.5% [21.0%, 24.0%] | 4.69 | 1 | 40.0% / 13.6% | 1, 34.9% / 48.4% |
| 4d-toric | depolarizing | 15.0% | BP | spa | 3,072 | 1,767 | 841 | 84.9% [83.6%, 86.1%] | 31.01 | 0 | 90.7% / 31.1% | 1, 87.8% / 76.6% |
| 4d-toric | depolarizing | 15.0% | Tuned BP | spa-d.5 | 3,072 | 1,224 | 1,272 | 81.2% [79.8%, 82.6%] | 27.59 | 0 | 87.7% / 31.4% | 1, 84.9% / 77.4% |
| 4d-toric | depolarizing | 15.0% | Q-BP | spa | 3,072 | 954 | 1,074 | 66.0% [64.3%, 67.7%] | 15.51 | 0 | 78.6% / 34.7% | 1, 73.0% / 82.0% |
| 4d-toric | depolarizing | 15.0% | Tuned Q-BP | nms-a.75-d.3 | 3,072 | 365 | 1,560 | 62.7% [60.9%, 64.4%] | 11.26 | 0 | 76.4% / 35.5% | 1, 70.4% / 83.3% |
| 4d-toric | x_bsc | 2.0% | BP | spa | 3,072 | 138 | 20 | 5.1% [4.4%, 6.0%] | 2.79 | 8 | 37.1% / 8.2% | 2, 12.0% / 53.8% |
| 4d-toric | x_bsc | 2.0% | Tuned BP | spa-d.5 | 3,072 | 101 | 31 | 4.3% [3.6%, 5.1%] | 2.34 | 8 | 34.3% / 9.1% | 2, 8.8% / 47.0% |
| 4d-toric | x_bsc | 2.0% | Q-BP | spa | 3,072 | 138 | 20 | 5.1% [4.4%, 6.0%] | 2.79 | 8 | 37.1% / 8.2% | 2, 12.0% / 53.8% |
| 4d-toric | x_bsc | 2.0% | Tuned Q-BP | spa-d.5 | 3,072 | 101 | 31 | 4.3% [3.6%, 5.1%] | 2.34 | 8 | 34.3% / 9.1% | 2, 8.8% / 47.0% |
| 4d-toric | x_bsc | 6.0% | BP | spa | 3,072 | 632 | 387 | 33.2% [31.5%, 34.9%] | 9.64 | 3 | 54.3% / 32.3% | 0, 54.3% / 32.3% |
| 4d-toric | x_bsc | 6.0% | Tuned BP | spa-d.5 | 3,072 | 237 | 603 | 27.3% [25.8%, 28.9%] | 6.11 | 3 | 45.2% / 32.6% | 0, 45.2% / 32.6% |
| 4d-toric | x_bsc | 6.0% | Q-BP | spa | 3,072 | 632 | 387 | 33.2% [31.5%, 34.9%] | 9.64 | 3 | 54.3% / 32.3% | 0, 54.3% / 32.3% |
| 4d-toric | x_bsc | 6.0% | Tuned Q-BP | spa-d.5 | 3,072 | 237 | 603 | 27.3% [25.8%, 28.9%] | 6.11 | 3 | 45.2% / 32.6% | 0, 45.2% / 32.6% |
| 4d-toric | x_bsc | 10.0% | BP | spa | 3,072 | 1,117 | 880 | 65.0% [63.3%, 66.7%] | 15.48 | 0 | 76.8% / 59.9% | 0, 76.8% / 59.9% |
| 4d-toric | x_bsc | 10.0% | Tuned BP | spa-d.2 | 3,072 | 698 | 1,152 | 60.2% [58.5%, 61.9%] | 12.69 | 0 | 72.3% / 60.9% | 0, 72.3% / 60.9% |
| 4d-toric | x_bsc | 10.0% | Q-BP | spa | 3,072 | 1,117 | 880 | 65.0% [63.3%, 66.7%] | 15.48 | 0 | 76.8% / 59.9% | 0, 76.8% / 59.9% |
| 4d-toric | x_bsc | 10.0% | Tuned Q-BP | spa-d.2 | 3,072 | 698 | 1,152 | 60.2% [58.5%, 61.9%] | 12.69 | 0 | 72.3% / 60.9% | 0, 72.3% / 60.9% |
| a5 | depolarizing | 3.0% | BP | spa | 3,072 | 5 | 0 | 0.2% [0.1%, 0.4%] | 3.33 | 0 | — / 0.0% | 5, 0.2% / 100.0% |
| a5 | depolarizing | 3.0% | Tuned BP | nms-a.75-d.3 | 3,072 | 0 | 0 | 0.0% [0.0%, 0.1%] | 3.22 | 0 | — / — | — |
| a5 | depolarizing | 3.0% | Q-BP | spa | 3,072 | 1 | 0 | 0.0% [0.0%, 0.2%] | 1.83 | 0 | — / 0.0% | — |
| a5 | depolarizing | 3.0% | Tuned Q-BP | spa-d.2 | 3,072 | 0 | 0 | 0.0% [0.0%, 0.1%] | 1.80 | 0 | — / — | — |
| a5 | depolarizing | 9.0% | BP | spa | 3,072 | 1,193 | 0 | 38.8% [37.1%, 40.6%] | 23.31 | 0 | 67.3% / 2.9% | 3, 49.0% / 87.8% |
| a5 | depolarizing | 9.0% | Tuned BP | nms-a.75-d.3 | 3,072 | 1,078 | 0 | 35.1% [33.4%, 36.8%] | 22.58 | 0 | 57.7% / 2.8% | 3, 44.8% / 88.8% |
| a5 | depolarizing | 9.0% | Q-BP | spa | 3,072 | 317 | 0 | 10.3% [9.3%, 11.4%] | 8.65 | 0 | 38.5% / 6.3% | 2, 22.6% / 70.0% |
| a5 | depolarizing | 9.0% | Tuned Q-BP | nms-a.75-d.3 | 3,072 | 271 | 0 | 8.8% [7.9%, 9.9%] | 8.53 | 0 | 32.7% / 6.3% | 2, 20.8% / 75.3% |
| a5 | depolarizing | 15.0% | BP | spa | 3,072 | 2,989 | 0 | 97.3% [96.7%, 97.8%] | 56.38 | 0 | 99.4% / 11.1% | 2, 98.7% / 83.9% |
| a5 | depolarizing | 15.0% | Tuned BP | nms-a.75-d.3 | 3,072 | 2,941 | 0 | 95.7% [95.0%, 96.4%] | 54.75 | 0 | 98.8% / 11.3% | 2, 97.8% / 84.5% |
| a5 | depolarizing | 15.0% | Q-BP | spa | 3,072 | 2,624 | 0 | 85.4% [84.1%, 86.6%] | 27.48 | 0 | 96.1% / 12.3% | 2, 91.0% / 88.2% |
| a5 | depolarizing | 15.0% | Tuned Q-BP | nms-a.75-d.3 | 3,072 | 2,545 | 0 | 82.8% [81.5%, 84.1%] | 27.18 | 0 | 95.8% / 12.6% | 2, 89.2% / 89.1% |
| a5 | x_bsc | 2.0% | BP | spa | 3,072 | 3 | 0 | 0.1% [0.0%, 0.3%] | 1.66 | 0 | 0.0% / 0.0% | 4, 0.1% / 66.7% |
| a5 | x_bsc | 2.0% | Tuned BP | spa-d.2 | 3,072 | 1 | 0 | 0.0% [0.0%, 0.2%] | 1.62 | 0 | 0.0% / 0.0% | — |
| a5 | x_bsc | 2.0% | Q-BP | spa | 3,072 | 3 | 0 | 0.1% [0.0%, 0.3%] | 1.66 | 0 | 0.0% / 0.0% | 4, 0.1% / 66.7% |
| a5 | x_bsc | 2.0% | Tuned Q-BP | spa-d.2 | 3,072 | 1 | 0 | 0.0% [0.0%, 0.2%] | 1.62 | 0 | 0.0% / 0.0% | — |
| a5 | x_bsc | 6.0% | BP | spa | 3,072 | 786 | 0 | 25.6% [24.1%, 27.2%] | 11.98 | 0 | 64.1% / 14.8% | 2, 42.1% / 85.0% |
| a5 | x_bsc | 6.0% | Tuned BP | nms-a.75-d.3 | 3,072 | 722 | 0 | 23.5% [22.0%, 25.0%] | 11.65 | 0 | 59.7% / 15.0% | 2, 40.1% / 88.2% |
| a5 | x_bsc | 6.0% | Q-BP | spa | 3,072 | 786 | 0 | 25.6% [24.1%, 27.2%] | 11.98 | 0 | 64.1% / 14.8% | 2, 42.1% / 85.0% |
| a5 | x_bsc | 6.0% | Tuned Q-BP | nms-a.75-d.3 | 3,072 | 722 | 0 | 23.5% [22.0%, 25.0%] | 11.65 | 0 | 59.7% / 15.0% | 2, 40.1% / 88.2% |
| a5 | x_bsc | 10.0% | BP | spa | 3,072 | 2,782 | 0 | 90.6% [89.5%, 91.5%] | 28.15 | 0 | 97.6% / 32.4% | 2, 93.9% / 95.6% |
| a5 | x_bsc | 10.0% | Tuned BP | ms-d.3 | 3,072 | 2,670 | 1 | 86.9% [85.7%, 88.1%] | 27.51 | 0 | 96.8% / 33.5% | 2, 91.0% / 96.5% |
| a5 | x_bsc | 10.0% | Q-BP | spa | 3,072 | 2,782 | 0 | 90.6% [89.5%, 91.5%] | 28.15 | 0 | 97.6% / 32.4% | 2, 93.9% / 95.6% |
| a5 | x_bsc | 10.0% | Tuned Q-BP | ms-d.3 | 3,072 | 2,670 | 1 | 86.9% [85.7%, 88.1%] | 27.51 | 0 | 96.8% / 33.5% | 2, 91.0% / 96.5% |
| b1 | depolarizing | 3.0% | BP | spa | 1,024 | 60 | 0 | 5.9% [4.6%, 7.5%] | 7.15 | 0 | 53.6% / 25.0% | 1, 31.8% / 56.7% |
| b1 | depolarizing | 3.0% | Tuned BP | spa-d.5 | 1,024 | 0 | 0 | 0.0% [0.0%, 0.4%] | 6.19 | 0 | 0.0% / — | — |
| b1 | depolarizing | 3.0% | Q-BP | spa | 1,024 | 12 | 0 | 1.2% [0.7%, 2.0%] | 3.36 | 0 | 35.7% / 83.3% | 0, 35.7% / 83.3% |
| b1 | depolarizing | 3.0% | Tuned Q-BP | spa-d.5 | 1,024 | 0 | 0 | 0.0% [0.0%, 0.4%] | 2.97 | 0 | 0.0% / — | — |
| b1 | depolarizing | 9.0% | BP | spa | 1,024 | 584 | 0 | 57.0% [54.0%, 60.0%] | 34.43 | 0 | 67.6% / 48.6% | 0, 67.6% / 48.6% |
| b1 | depolarizing | 9.0% | Tuned BP | spa-d.2 | 1,024 | 58 | 0 | 5.7% [4.4%, 7.3%] | 22.41 | 0 | 8.1% / 58.6% | 0, 8.1% / 58.6% |
| b1 | depolarizing | 9.0% | Q-BP | spa | 1,024 | 208 | 0 | 20.3% [18.0%, 22.9%] | 13.68 | 0 | 35.2% / 71.2% | 0, 35.2% / 71.2% |
| b1 | depolarizing | 9.0% | Tuned Q-BP | ms-d.3 | 1,024 | 2 | 0 | 0.2% [0.1%, 0.7%] | 8.80 | 0 | 0.5% / 100.0% | — |
| b1 | depolarizing | 15.0% | BP | spa | 1,024 | 1,020 | 0 | 99.6% [99.0%, 99.8%] | 59.47 | 0 | 99.8% / 59.3% | 0, 99.8% / 59.3% |
| b1 | depolarizing | 15.0% | Tuned BP | spa | 1,024 | 1,020 | 0 | 99.6% [99.0%, 99.8%] | 59.47 | 0 | 99.8% / 59.3% | 0, 99.8% / 59.3% |
| b1 | depolarizing | 15.0% | Q-BP | spa | 1,024 | 824 | 0 | 80.5% [77.9%, 82.8%] | 28.29 | 0 | 82.2% / 60.4% | 0, 82.2% / 60.4% |
| b1 | depolarizing | 15.0% | Tuned Q-BP | spa-d.2 | 1,024 | 773 | 0 | 75.5% [72.8%, 78.0%] | 28.12 | 0 | 76.6% / 60.0% | empty set, — / 0.0% |
| b1 | x_bsc | 2.0% | BP | spa | 1,024 | 29 | 0 | 2.8% [2.0%, 4.0%] | 3.66 | 0 | 42.0% / 100.0% | 0, 42.0% / 100.0% |
| b1 | x_bsc | 2.0% | Tuned BP | spa-d.5 | 1,024 | 0 | 0 | 0.0% [0.0%, 0.4%] | 3.10 | 0 | 0.0% / — | — |
| b1 | x_bsc | 2.0% | Q-BP | spa | 1,024 | 29 | 0 | 2.8% [2.0%, 4.0%] | 3.66 | 0 | 42.0% / 100.0% | 0, 42.0% / 100.0% |
| b1 | x_bsc | 2.0% | Tuned Q-BP | spa-d.5 | 1,024 | 0 | 0 | 0.0% [0.0%, 0.4%] | 3.10 | 0 | 0.0% / — | — |
| b1 | x_bsc | 6.0% | BP | spa | 1,024 | 341 | 0 | 33.3% [30.5%, 36.2%] | 16.95 | 0 | 43.3% / 93.5% | 0, 43.3% / 93.5% |
| b1 | x_bsc | 6.0% | Tuned BP | spa-d.2 | 1,024 | 35 | 0 | 3.4% [2.5%, 4.7%] | 11.20 | 0 | 4.1% / 85.7% | 0, 4.1% / 85.7% |
| b1 | x_bsc | 6.0% | Q-BP | spa | 1,024 | 341 | 0 | 33.3% [30.5%, 36.2%] | 16.95 | 0 | 43.3% / 93.5% | 0, 43.3% / 93.5% |
| b1 | x_bsc | 6.0% | Tuned Q-BP | spa-d.2 | 1,024 | 35 | 0 | 3.4% [2.5%, 4.7%] | 11.20 | 0 | 4.1% / 85.7% | 0, 4.1% / 85.7% |
| b1 | x_bsc | 10.0% | BP | spa | 1,024 | 991 | 0 | 96.8% [95.5%, 97.7%] | 29.73 | 0 | 96.5% / 69.4% | 0, 96.5% / 69.4% |
| b1 | x_bsc | 10.0% | Tuned BP | spa | 1,024 | 991 | 0 | 96.8% [95.5%, 97.7%] | 29.73 | 0 | 96.5% / 69.4% | 0, 96.5% / 69.4% |
| b1 | x_bsc | 10.0% | Q-BP | spa | 1,024 | 991 | 0 | 96.8% [95.5%, 97.7%] | 29.73 | 0 | 96.5% / 69.4% | 0, 96.5% / 69.4% |
| b1 | x_bsc | 10.0% | Tuned Q-BP | spa | 1,024 | 991 | 0 | 96.8% [95.5%, 97.7%] | 29.73 | 0 | 96.5% / 69.4% | 0, 96.5% / 69.4% |
| bb108 | depolarizing | 3.0% | BP | spa | 3,072 | 29 | 0 | 0.9% [0.7%, 1.4%] | 3.19 | 0 | 33.3% / 10.3% | 2, 5.3% / 86.2% |
| bb108 | depolarizing | 3.0% | Tuned BP | spa-d.2 | 3,072 | 2 | 0 | 0.1% [0.0%, 0.2%] | 2.93 | 0 | 0.0% / 0.0% | 3, 0.2% / 100.0% |
| bb108 | depolarizing | 3.0% | Q-BP | spa | 3,072 | 2 | 0 | 0.1% [0.0%, 0.2%] | 1.59 | 0 | 22.2% / 100.0% | 0, 22.2% / 100.0% |
| bb108 | depolarizing | 3.0% | Tuned Q-BP | spa-d.2 | 3,072 | 1 | 0 | 0.0% [0.0%, 0.2%] | 1.53 | 0 | 0.0% / 0.0% | — |
| bb108 | depolarizing | 9.0% | BP | spa | 3,072 | 912 | 32 | 30.7% [29.1%, 32.4%] | 18.24 | 0 | 59.1% / 12.1% | 2, 37.8% / 91.4% |
| bb108 | depolarizing | 9.0% | Tuned BP | ms-d.3 | 3,072 | 763 | 53 | 26.6% [25.0%, 28.2%] | 17.52 | 0 | 48.2% / 11.4% | 2, 32.6% / 91.3% |
| bb108 | depolarizing | 9.0% | Q-BP | spa | 3,072 | 270 | 8 | 9.0% [8.1%, 10.1%] | 7.48 | 0 | 43.5% / 30.2% | 1, 22.7% / 72.3% |
| bb108 | depolarizing | 9.0% | Tuned Q-BP | ms-d.3 | 3,072 | 226 | 15 | 7.8% [6.9%, 8.8%] | 7.30 | 0 | 25.9% / 20.7% | 1, 18.6% / 68.5% |
| bb108 | depolarizing | 15.0% | BP | spa | 3,072 | 2,670 | 16 | 87.4% [86.2%, 88.6%] | 47.18 | 0 | 97.1% / 29.4% | 1, 93.6% / 76.7% |
| bb108 | depolarizing | 15.0% | Tuned BP | ms-d.3 | 3,072 | 2,445 | 93 | 82.6% [81.2%, 83.9%] | 43.28 | 0 | 94.1% / 30.2% | 1, 89.7% / 77.9% |
| bb108 | depolarizing | 15.0% | Q-BP | spa | 3,072 | 1,942 | 20 | 63.9% [62.2%, 65.5%] | 22.41 | 0 | 88.3% / 36.6% | 1, 76.5% / 85.8% |
| bb108 | depolarizing | 15.0% | Tuned Q-BP | ms-d.3 | 3,072 | 1,827 | 42 | 60.8% [59.1%, 62.6%] | 22.06 | 0 | 84.2% / 36.7% | 1, 73.1% / 86.1% |
| bb108 | x_bsc | 2.0% | BP | spa | 3,072 | 14 | 0 | 0.5% [0.3%, 0.8%] | 1.57 | 5 | 42.9% / 64.3% | 0, 42.9% / 64.3% |
| bb108 | x_bsc | 2.0% | Tuned BP | spa-d.2 | 3,072 | 5 | 0 | 0.2% [0.1%, 0.4%] | 1.48 | 5 | 4.8% / 20.0% | — |
| bb108 | x_bsc | 2.0% | Q-BP | spa | 3,072 | 14 | 0 | 0.5% [0.3%, 0.8%] | 1.57 | 5 | 42.9% / 64.3% | 0, 42.9% / 64.3% |
| bb108 | x_bsc | 2.0% | Tuned Q-BP | spa-d.2 | 3,072 | 5 | 0 | 0.2% [0.1%, 0.4%] | 1.48 | 5 | 4.8% / 20.0% | — |
| bb108 | x_bsc | 6.0% | BP | spa | 3,072 | 581 | 14 | 19.4% [18.0%, 20.8%] | 9.28 | 0 | 62.1% / 55.5% | 0, 62.1% / 55.5% |
| bb108 | x_bsc | 6.0% | Tuned BP | spa-d.2 | 3,072 | 480 | 16 | 16.1% [14.9%, 17.5%] | 8.52 | 0 | 46.7% / 50.0% | 0, 46.7% / 50.0% |
| bb108 | x_bsc | 6.0% | Q-BP | spa | 3,072 | 581 | 14 | 19.4% [18.0%, 20.8%] | 9.28 | 0 | 62.1% / 55.5% | 0, 62.1% / 55.5% |
| bb108 | x_bsc | 6.0% | Tuned Q-BP | spa-d.2 | 3,072 | 480 | 16 | 16.1% [14.9%, 17.5%] | 8.52 | 0 | 46.7% / 50.0% | 0, 46.7% / 50.0% |
| bb108 | x_bsc | 10.0% | BP | spa | 3,072 | 2,183 | 28 | 72.0% [70.4%, 73.5%] | 23.48 | 0 | 90.2% / 58.4% | 0, 90.2% / 58.4% |
| bb108 | x_bsc | 10.0% | Tuned BP | ms-d.3 | 3,072 | 1,834 | 140 | 64.3% [62.5%, 65.9%] | 21.56 | 0 | 82.4% / 59.8% | 0, 82.4% / 59.8% |
| bb108 | x_bsc | 10.0% | Q-BP | spa | 3,072 | 2,183 | 28 | 72.0% [70.4%, 73.5%] | 23.48 | 0 | 90.2% / 58.4% | 0, 90.2% / 58.4% |
| bb108 | x_bsc | 10.0% | Tuned Q-BP | ms-d.3 | 3,072 | 1,834 | 140 | 64.3% [62.5%, 65.9%] | 21.56 | 0 | 82.4% / 59.8% | 0, 82.4% / 59.8% |
| bb72 | depolarizing | 3.0% | BP | spa | 3,072 | 58 | 45 | 3.4% [2.8%, 4.0%] | 3.26 | 1 | 100.0% / 2.9% | 3, 8.4% / 76.7% |
| bb72 | depolarizing | 3.0% | Tuned BP | spa-d.5 | 3,072 | 35 | 52 | 2.8% [2.3%, 3.5%] | 3.08 | 1 | 66.7% / 2.3% | 3, 6.9% / 74.7% |
| bb72 | depolarizing | 3.0% | Q-BP | spa | 3,072 | 7 | 4 | 0.4% [0.2%, 0.6%] | 1.54 | 1 | 66.7% / 18.2% | 3, 1.0% / 81.8% |
| bb72 | depolarizing | 3.0% | Tuned Q-BP | spa-d.2 | 3,072 | 2 | 5 | 0.2% [0.1%, 0.5%] | 1.44 | 1 | 33.3% / 14.3% | 3, 0.6% / 85.7% |
| bb72 | depolarizing | 9.0% | BP | spa | 3,072 | 828 | 464 | 42.1% [40.3%, 43.8%] | 15.52 | 0 | 90.4% / 8.7% | 2, 57.4% / 80.7% |
| bb72 | depolarizing | 9.0% | Tuned BP | spa-d.5 | 3,072 | 704 | 508 | 39.5% [37.7%, 41.2%] | 15.31 | 0 | 79.2% / 8.2% | 2, 54.0% / 80.8% |
| bb72 | depolarizing | 9.0% | Q-BP | spa | 3,072 | 227 | 307 | 17.4% [16.1%, 18.8%] | 6.51 | 0 | 68.8% / 16.1% | 2, 27.9% / 94.8% |
| bb72 | depolarizing | 9.0% | Tuned Q-BP | spa-d.2 | 3,072 | 143 | 354 | 16.2% [14.9%, 17.5%] | 5.52 | 0 | 57.6% / 14.5% | 2, 25.8% / 94.2% |
| bb72 | depolarizing | 15.0% | BP | spa | 3,072 | 2,376 | 300 | 87.1% [85.9%, 88.2%] | 39.38 | 0 | 97.9% / 21.2% | 1, 94.8% / 61.5% |
| bb72 | depolarizing | 15.0% | Tuned BP | ms-d.3 | 3,072 | 886 | 1,690 | 83.9% [82.5%, 85.1%] | 23.79 | 0 | 96.0% / 21.6% | 1, 92.2% / 62.2% |
| bb72 | depolarizing | 15.0% | Q-BP | spa | 3,072 | 1,381 | 676 | 67.0% [65.3%, 68.6%] | 18.16 | 0 | 91.9% / 25.9% | 1, 83.4% / 70.4% |
| bb72 | depolarizing | 15.0% | Tuned Q-BP | ms-d.3 | 3,072 | 515 | 1,513 | 66.0% [64.3%, 67.7%] | 13.90 | 0 | 90.9% / 26.0% | 1, 81.8% / 70.1% |
| bb72 | x_bsc | 2.0% | BP | spa | 3,072 | 25 | 31 | 1.8% [1.4%, 2.4%] | 1.59 | 3 | 66.7% / 17.9% | 2, 9.0% / 82.1% |
| bb72 | x_bsc | 2.0% | Tuned BP | spa-d.2 | 3,072 | 11 | 39 | 1.6% [1.2%, 2.1%] | 1.48 | 3 | 40.0% / 12.0% | 2, 8.0% / 82.0% |
| bb72 | x_bsc | 2.0% | Q-BP | spa | 3,072 | 25 | 31 | 1.8% [1.4%, 2.4%] | 1.59 | 3 | 66.7% / 17.9% | 2, 9.0% / 82.1% |
| bb72 | x_bsc | 2.0% | Tuned Q-BP | spa-d.2 | 3,072 | 11 | 39 | 1.6% [1.2%, 2.1%] | 1.48 | 3 | 40.0% / 12.0% | 2, 8.0% / 82.0% |
| bb72 | x_bsc | 6.0% | BP | spa | 3,072 | 536 | 424 | 31.2% [29.6%, 32.9%] | 8.49 | 11 | 80.2% / 31.2% | 2, 41.7% / 94.7% |
| bb72 | x_bsc | 6.0% | Tuned BP | ms-d.3 | 3,072 | 161 | 725 | 28.8% [27.3%, 30.5%] | 6.05 | 11 | 70.6% / 29.8% | 2, 38.3% / 94.1% |
| bb72 | x_bsc | 6.0% | Q-BP | spa | 3,072 | 536 | 424 | 31.2% [29.6%, 32.9%] | 8.49 | 11 | 80.2% / 31.2% | 2, 41.7% / 94.7% |
| bb72 | x_bsc | 6.0% | Tuned Q-BP | ms-d.3 | 3,072 | 161 | 725 | 28.8% [27.3%, 30.5%] | 6.07 | 11 | 70.6% / 29.8% | 2, 38.3% / 94.1% |
| bb72 | x_bsc | 10.0% | BP | spa | 3,072 | 1,698 | 483 | 71.0% [69.4%, 72.6%] | 19.46 | 3 | 95.4% / 47.0% | 0, 95.4% / 47.0% |
| bb72 | x_bsc | 10.0% | Tuned BP | ms-d.3 | 3,072 | 474 | 1,566 | 66.4% [64.7%, 68.1%] | 11.75 | 3 | 89.7% / 47.3% | 0, 89.7% / 47.3% |
| bb72 | x_bsc | 10.0% | Q-BP | spa | 3,072 | 1,698 | 483 | 71.0% [69.4%, 72.6%] | 19.46 | 3 | 95.4% / 47.0% | 0, 95.4% / 47.0% |
| bb72 | x_bsc | 10.0% | Tuned Q-BP | ms-d.3 | 3,072 | 474 | 1,566 | 66.4% [64.7%, 68.1%] | 11.75 | 3 | 89.7% / 47.3% | 0, 89.7% / 47.3% |
| color | depolarizing | 3.0% | BP | spa | 3,072 | 0 | 102 | 3.3% [2.7%, 4.0%] | 2.12 | 3,072 | 86.7% / 12.7% | 2, 17.1% / 100.0% |
| color | depolarizing | 3.0% | Tuned BP | ms | 3,072 | 0 | 102 | 3.3% [2.7%, 4.0%] | 2.12 | 3,072 | 86.7% / 12.7% | 2, 17.1% / 100.0% |
| color | depolarizing | 3.0% | Q-BP | spa | 3,072 | 32 | 81 | 3.7% [3.1%, 4.4%] | 1.39 | 3,072 | 86.7% / 11.5% | 2, 18.9% / 100.0% |
| color | depolarizing | 3.0% | Tuned Q-BP | ms | 3,072 | 25 | 68 | 3.0% [2.5%, 3.7%] | 1.38 | 3,072 | 93.3% / 15.1% | 2, 15.6% / 100.0% |
| color | depolarizing | 9.0% | BP | spa | 3,072 | 0 | 420 | 13.7% [12.5%, 14.9%] | 2.29 | 3,072 | 84.8% / 22.6% | 1, 72.6% / 63.1% |
| color | depolarizing | 9.0% | Tuned BP | ms | 3,072 | 0 | 420 | 13.7% [12.5%, 14.9%] | 2.29 | 3,072 | 84.8% / 22.6% | 1, 72.6% / 63.1% |
| color | depolarizing | 9.0% | Q-BP | spa | 3,072 | 228 | 176 | 13.2% [12.0%, 14.4%] | 3.44 | 3,072 | 97.3% / 27.0% | 1, 96.2% / 86.9% |
| color | depolarizing | 9.0% | Tuned Q-BP | spa | 3,072 | 228 | 176 | 13.2% [12.0%, 14.4%] | 3.44 | 3,072 | 97.3% / 27.0% | 1, 96.2% / 86.9% |
| color | depolarizing | 15.0% | BP | spa | 3,072 | 0 | 809 | 26.3% [24.8%, 27.9%] | 2.44 | 3,072 | 91.4% / 35.5% | 1, 76.5% / 81.0% |
| color | depolarizing | 15.0% | Tuned BP | ms | 3,072 | 0 | 809 | 26.3% [24.8%, 27.9%] | 2.44 | 3,072 | 91.4% / 35.5% | 1, 76.5% / 81.0% |
| color | depolarizing | 15.0% | Q-BP | spa | 3,072 | 585 | 303 | 28.9% [27.3%, 30.5%] | 6.88 | 3,072 | 95.5% / 33.8% | 1, 98.4% / 94.8% |
| color | depolarizing | 15.0% | Tuned Q-BP | spa | 3,072 | 585 | 303 | 28.9% [27.3%, 30.5%] | 6.88 | 3,072 | 95.5% / 33.8% | 1, 98.4% / 94.8% |
| color | x_bsc | 2.0% | BP | spa | 3,072 | 0 | 69 | 2.2% [1.8%, 2.8%] | 1.05 | 3,072 | 93.8% / 21.7% | 2, 18.0% / 100.0% |
| color | x_bsc | 2.0% | Tuned BP | ms | 3,072 | 0 | 69 | 2.2% [1.8%, 2.8%] | 1.05 | 3,072 | 93.8% / 21.7% | 2, 18.0% / 100.0% |
| color | x_bsc | 2.0% | Q-BP | spa | 3,072 | 0 | 69 | 2.2% [1.8%, 2.8%] | 1.05 | 3,072 | 93.8% / 21.7% | 2, 18.0% / 100.0% |
| color | x_bsc | 2.0% | Tuned Q-BP | ms | 3,072 | 0 | 69 | 2.2% [1.8%, 2.8%] | 1.05 | 3,072 | 93.8% / 21.7% | 2, 18.0% / 100.0% |
| color | x_bsc | 6.0% | BP | spa | 3,072 | 0 | 268 | 8.7% [7.8%, 9.8%] | 1.16 | 3,072 | 80.2% / 51.5% | 2, 23.9% / 100.0% |
| color | x_bsc | 6.0% | Tuned BP | ms | 3,072 | 0 | 268 | 8.7% [7.8%, 9.8%] | 1.16 | 3,072 | 80.2% / 51.5% | 2, 23.9% / 100.0% |
| color | x_bsc | 6.0% | Q-BP | spa | 3,072 | 0 | 268 | 8.7% [7.8%, 9.8%] | 1.16 | 3,072 | 80.2% / 51.5% | 2, 23.9% / 100.0% |
| color | x_bsc | 6.0% | Tuned Q-BP | ms | 3,072 | 0 | 268 | 8.7% [7.8%, 9.8%] | 1.16 | 3,072 | 80.2% / 51.5% | 2, 23.9% / 100.0% |
| color | x_bsc | 10.0% | BP | spa | 3,072 | 0 | 502 | 16.3% [15.1%, 17.7%] | 1.21 | 3,072 | 82.7% / 67.7% | 0, 82.7% / 67.7% |
| color | x_bsc | 10.0% | Tuned BP | ms | 3,072 | 0 | 502 | 16.3% [15.1%, 17.7%] | 1.21 | 3,072 | 82.7% / 67.7% | 0, 82.7% / 67.7% |
| color | x_bsc | 10.0% | Q-BP | spa | 3,072 | 0 | 502 | 16.3% [15.1%, 17.7%] | 1.21 | 3,072 | 82.7% / 67.7% | 0, 82.7% / 67.7% |
| color | x_bsc | 10.0% | Tuned Q-BP | ms | 3,072 | 0 | 502 | 16.3% [15.1%, 17.7%] | 1.21 | 3,072 | 82.7% / 67.7% | 0, 82.7% / 67.7% |
| gross | depolarizing | 3.0% | BP | spa | 3,072 | 42 | 0 | 1.4% [1.0%, 1.8%] | 3.48 | 1 | 58.3% / 16.7% | 2, 6.5% / 90.5% |
| gross | depolarizing | 3.0% | Tuned BP | spa-d.2 | 3,072 | 4 | 0 | 0.1% [0.1%, 0.3%] | 3.19 | 1 | 8.3% / 25.0% | 2, 0.5% / 75.0% |
| gross | depolarizing | 3.0% | Q-BP | spa | 3,072 | 8 | 0 | 0.3% [0.1%, 0.5%] | 1.81 | 1 | 66.7% / 100.0% | — |
| gross | depolarizing | 3.0% | Tuned Q-BP | spa-d.2 | 3,072 | 1 | 0 | 0.0% [0.0%, 0.2%] | 1.68 | 1 | 8.3% / 100.0% | — |
| gross | depolarizing | 9.0% | BP | spa | 3,072 | 877 | 41 | 29.9% [28.3%, 31.5%] | 18.74 | 0 | 59.4% / 15.5% | 1, 52.5% / 60.0% |
| gross | depolarizing | 9.0% | Tuned BP | spa-d.2 | 3,072 | 654 | 48 | 22.9% [21.4%, 24.4%] | 16.88 | 0 | 48.5% / 16.5% | 1, 40.3% / 60.3% |
| gross | depolarizing | 9.0% | Q-BP | spa | 3,072 | 204 | 13 | 7.1% [6.2%, 8.0%] | 7.35 | 0 | 34.3% / 37.8% | 1, 16.0% / 77.4% |
| gross | depolarizing | 9.0% | Tuned Q-BP | spa-d.2 | 3,072 | 137 | 15 | 4.9% [4.2%, 5.8%] | 6.50 | 0 | 17.6% / 27.6% | 1, 10.4% / 71.7% |
| gross | depolarizing | 15.0% | BP | spa | 3,072 | 2,770 | 28 | 91.1% [90.0%, 92.0%] | 49.66 | 0 | 96.4% / 33.0% | 1, 94.7% / 84.2% |
| gross | depolarizing | 15.0% | Tuned BP | ms-d.3 | 3,072 | 2,517 | 140 | 86.5% [85.2%, 87.7%] | 45.71 | 0 | 93.8% / 33.8% | 1, 90.5% / 84.8% |
| gross | depolarizing | 15.0% | Q-BP | spa | 3,072 | 1,910 | 46 | 63.7% [62.0%, 65.4%] | 22.96 | 0 | 80.8% / 39.5% | 0, 80.8% / 39.5% |
| gross | depolarizing | 15.0% | Tuned Q-BP | spa | 3,072 | 1,910 | 46 | 63.7% [62.0%, 65.4%] | 22.96 | 0 | 80.8% / 39.5% | 0, 80.8% / 39.5% |
| gross | x_bsc | 2.0% | BP | spa | 3,072 | 13 | 0 | 0.4% [0.2%, 0.7%] | 1.65 | 0 | 43.3% / 100.0% | 0, 43.3% / 100.0% |
| gross | x_bsc | 2.0% | Tuned BP | spa-d.5 | 3,072 | 0 | 0 | 0.0% [0.0%, 0.1%] | 1.58 | 0 | 0.0% / — | 0, 0.0% / — |
| gross | x_bsc | 2.0% | Q-BP | spa | 3,072 | 13 | 0 | 0.4% [0.2%, 0.7%] | 1.65 | 0 | 43.3% / 100.0% | 0, 43.3% / 100.0% |
| gross | x_bsc | 2.0% | Tuned Q-BP | spa-d.5 | 3,072 | 0 | 0 | 0.0% [0.0%, 0.1%] | 1.58 | 0 | 0.0% / — | 0, 0.0% / — |
| gross | x_bsc | 6.0% | BP | spa | 3,072 | 527 | 31 | 18.2% [16.8%, 19.6%] | 9.43 | 1 | 55.3% / 63.1% | 0, 55.3% / 63.1% |
| gross | x_bsc | 6.0% | Tuned BP | ms-d.3 | 3,072 | 386 | 61 | 14.6% [13.3%, 15.8%] | 8.93 | 1 | 40.1% / 57.0% | 0, 40.1% / 57.0% |
| gross | x_bsc | 6.0% | Q-BP | spa | 3,072 | 527 | 31 | 18.2% [16.8%, 19.6%] | 9.43 | 1 | 55.3% / 63.1% | 0, 55.3% / 63.1% |
| gross | x_bsc | 6.0% | Tuned Q-BP | ms-d.3 | 3,072 | 386 | 61 | 14.6% [13.3%, 15.8%] | 8.94 | 1 | 40.1% / 57.0% | 0, 40.1% / 57.0% |
| gross | x_bsc | 10.0% | BP | spa | 3,072 | 2,268 | 51 | 75.5% [73.9%, 77.0%] | 24.52 | 0 | 88.8% / 67.6% | 0, 88.8% / 67.6% |
| gross | x_bsc | 10.0% | Tuned BP | ms-d.3 | 3,072 | 1,899 | 216 | 68.8% [67.2%, 70.5%] | 22.69 | 0 | 82.5% / 68.8% | 0, 82.5% / 68.8% |
| gross | x_bsc | 10.0% | Q-BP | spa | 3,072 | 2,268 | 51 | 75.5% [73.9%, 77.0%] | 24.52 | 0 | 88.8% / 67.6% | 0, 88.8% / 67.6% |
| gross | x_bsc | 10.0% | Tuned Q-BP | ms-d.3 | 3,072 | 1,899 | 216 | 68.8% [67.2%, 70.5%] | 22.69 | 0 | 82.5% / 68.8% | 0, 82.5% / 68.8% |
| hgp225 | depolarizing | 3.0% | BP | spa | 3,072 | 2,469 | 181 | 86.3% [85.0%, 87.4%] | 38.64 | 0 | 100.0% / 0.0% | 4, 90.3% / 75.6% |
| hgp225 | depolarizing | 3.0% | Tuned BP | nms-a.75-d.3 | 3,072 | 2,564 | 66 | 85.6% [84.3%, 86.8%] | 39.39 | 0 | 100.0% / 0.0% | 4, 89.7% / 75.7% |
| hgp225 | depolarizing | 3.0% | Q-BP | spa | 3,072 | 1,607 | 445 | 66.8% [65.1%, 68.4%] | 18.59 | 0 | 100.0% / 0.0% | 4, 71.9% / 77.8% |
| hgp225 | depolarizing | 3.0% | Tuned Q-BP | nms-a.75-d.3 | 3,072 | 1,561 | 320 | 61.2% [59.5%, 62.9%] | 17.59 | 0 | 100.0% / 0.1% | 4, 65.4% / 77.1% |
| hgp225 | depolarizing | 9.0% | BP | spa | 3,072 | 3,066 | 4 | 99.9% [99.8%, 100.0%] | 58.12 | 0 | 100.0% / 4.4% | — |
| hgp225 | depolarizing | 9.0% | Tuned BP | ms-d.3 | 3,072 | 3,045 | 22 | 99.8% [99.6%, 99.9%] | 56.97 | 0 | 100.0% / 4.4% | 0, 100.0% / 4.4% |
| hgp225 | depolarizing | 9.0% | Q-BP | spa | 3,072 | 2,826 | 164 | 97.3% [96.7%, 97.8%] | 28.55 | 0 | 99.3% / 4.4% | 2, 98.1% / 64.4% |
| hgp225 | depolarizing | 9.0% | Tuned Q-BP | ms-d.3 | 3,072 | 2,145 | 760 | 94.6% [93.7%, 95.3%] | 25.47 | 0 | 97.0% / 4.5% | 2, 96.0% / 64.9% |
| hgp225 | depolarizing | 15.0% | BP | spa | 3,072 | 3,072 | 0 | 100.0% [99.9%, 100.0%] | 59.93 | 0 | 100.0% / 23.3% | — |
| hgp225 | depolarizing | 15.0% | Tuned BP | ms-d.3 | 3,072 | 3,072 | 0 | 100.0% [99.9%, 100.0%] | 59.77 | 0 | 100.0% / 23.3% | — |
| hgp225 | depolarizing | 15.0% | Q-BP | spa | 3,072 | 3,060 | 9 | 99.9% [99.7%, 100.0%] | 29.95 | 0 | 100.0% / 23.4% | 1, 100.0% / 72.9% |
| hgp225 | depolarizing | 15.0% | Tuned Q-BP | spa-d.2 | 3,072 | 3,016 | 51 | 99.8% [99.6%, 99.9%] | 29.78 | 0 | 100.0% / 23.4% | 2, 99.9% / 97.4% |
| hgp225 | x_bsc | 2.0% | BP | spa | 3,072 | 1,687 | 282 | 64.1% [62.4%, 65.8%] | 18.49 | 27 | 100.0% / 0.1% | 4, 74.4% / 57.1% |
| hgp225 | x_bsc | 2.0% | Tuned BP | nms-a.75-d.3 | 3,072 | 1,842 | 99 | 63.2% [61.5%, 64.9%] | 19.01 | 27 | 100.0% / 0.1% | 4, 72.9% / 56.7% |
| hgp225 | x_bsc | 2.0% | Q-BP | spa | 3,072 | 1,687 | 282 | 64.1% [62.4%, 65.8%] | 18.49 | 27 | 100.0% / 0.1% | 4, 74.4% / 57.1% |
| hgp225 | x_bsc | 2.0% | Tuned Q-BP | nms-a.75-d.3 | 3,072 | 1,842 | 99 | 63.2% [61.5%, 64.9%] | 19.01 | 27 | 100.0% / 0.1% | 4, 72.9% / 56.7% |
| hgp225 | x_bsc | 6.0% | BP | spa | 3,072 | 2,950 | 46 | 97.5% [96.9%, 98.0%] | 29.15 | 0 | 100.0% / 2.9% | 2, 98.5% / 51.3% |
| hgp225 | x_bsc | 6.0% | Tuned BP | nms-a.75-d.3 | 3,072 | 2,944 | 44 | 97.3% [96.6%, 97.8%] | 29.08 | 0 | 100.0% / 2.9% | 1, 98.5% / 44.3% |
| hgp225 | x_bsc | 6.0% | Q-BP | spa | 3,072 | 2,950 | 46 | 97.5% [96.9%, 98.0%] | 29.15 | 0 | 100.0% / 2.9% | 2, 98.5% / 51.3% |
| hgp225 | x_bsc | 6.0% | Tuned Q-BP | nms-a.75-d.3 | 3,072 | 2,944 | 44 | 97.3% [96.6%, 97.8%] | 29.08 | 0 | 100.0% / 2.9% | 1, 98.5% / 44.3% |
| hgp225 | x_bsc | 10.0% | BP | spa | 3,072 | 3,068 | 4 | 100.0% [99.9%, 100.0%] | 29.99 | 0 | 100.0% / 14.0% | 1, 100.0% / 86.5% |
| hgp225 | x_bsc | 10.0% | Tuned BP | ms-d.3 | 3,072 | 3,042 | 29 | 100.0% [99.8%, 100.0%] | 29.89 | 0 | 100.0% / 14.0% | 1, 100.0% / 86.5% |
| hgp225 | x_bsc | 10.0% | Q-BP | spa | 3,072 | 3,068 | 4 | 100.0% [99.9%, 100.0%] | 29.99 | 0 | 100.0% / 14.0% | 1, 100.0% / 86.5% |
| hgp225 | x_bsc | 10.0% | Tuned Q-BP | ms-d.3 | 3,072 | 3,042 | 29 | 100.0% [99.8%, 100.0%] | 29.89 | 0 | 100.0% / 14.0% | 1, 100.0% / 86.5% |
| lp-tanner | depolarizing | 3.0% | BP | spa | 1,024 | 5 | 0 | 0.5% [0.2%, 1.1%] | 5.81 | 0 | — / 0.0% | 2, 3.3% / 40.0% |
| lp-tanner | depolarizing | 3.0% | Tuned BP | nms-a.75-d.3 | 1,024 | 0 | 0 | 0.0% [0.0%, 0.4%] | 5.50 | 0 | — / — | — |
| lp-tanner | depolarizing | 3.0% | Q-BP | spa | 1,024 | 0 | 0 | 0.0% [0.0%, 0.4%] | 2.78 | 0 | — / — | — |
| lp-tanner | depolarizing | 3.0% | Tuned Q-BP | spa-d.2 | 1,024 | 0 | 0 | 0.0% [0.0%, 0.4%] | 2.69 | 0 | — / — | — |
| lp-tanner | depolarizing | 9.0% | BP | spa | 1,024 | 569 | 0 | 55.6% [52.5%, 58.6%] | 37.81 | 0 | 63.6% / 7.4% | 2, 57.5% / 90.9% |
| lp-tanner | depolarizing | 9.0% | Tuned BP | spa-d.2 | 1,024 | 501 | 0 | 48.9% [45.9%, 52.0%] | 37.06 | 0 | 63.6% / 8.4% | 2, 50.9% / 91.4% |
| lp-tanner | depolarizing | 9.0% | Q-BP | spa | 1,024 | 66 | 0 | 6.4% [5.1%, 8.1%] | 11.89 | 0 | 15.2% / 15.2% | 1, 11.4% / 66.7% |
| lp-tanner | depolarizing | 9.0% | Tuned Q-BP | spa-d.2 | 1,024 | 31 | 0 | 3.0% [2.1%, 4.3%] | 10.55 | 0 | 4.5% / 9.7% | 1, 4.4% / 54.8% |
| lp-tanner | depolarizing | 15.0% | BP | spa | 1,024 | 1,024 | 0 | 100.0% [99.6%, 100.0%] | 60.00 | 0 | 100.0% / 42.4% | — |
| lp-tanner | depolarizing | 15.0% | Tuned BP | ms | 1,024 | 1,024 | 0 | 100.0% [99.6%, 100.0%] | 60.00 | 0 | 100.0% / 42.4% | — |
| lp-tanner | depolarizing | 15.0% | Q-BP | spa | 1,024 | 1,023 | 0 | 99.9% [99.4%, 100.0%] | 29.99 | 0 | 100.0% / 42.4% | 0, 100.0% / 42.4% |
| lp-tanner | depolarizing | 15.0% | Tuned Q-BP | spa | 1,024 | 1,023 | 0 | 99.9% [99.4%, 100.0%] | 29.99 | 0 | 100.0% / 42.4% | 0, 100.0% / 42.4% |
| lp-tanner | x_bsc | 2.0% | BP | spa | 1,024 | 0 | 0 | 0.0% [0.0%, 0.4%] | 2.83 | 0 | 0.0% / — | 2, 0.0% / — |
| lp-tanner | x_bsc | 2.0% | Tuned BP | nms-a.75-d.3 | 1,024 | 0 | 0 | 0.0% [0.0%, 0.4%] | 2.69 | 0 | 0.0% / — | — |
| lp-tanner | x_bsc | 2.0% | Q-BP | spa | 1,024 | 0 | 0 | 0.0% [0.0%, 0.4%] | 2.83 | 0 | 0.0% / — | 2, 0.0% / — |
| lp-tanner | x_bsc | 2.0% | Tuned Q-BP | nms-a.75-d.3 | 1,024 | 0 | 0 | 0.0% [0.0%, 0.4%] | 2.69 | 0 | 0.0% / — | — |
| lp-tanner | x_bsc | 6.0% | BP | spa | 1,024 | 348 | 0 | 34.0% [31.1%, 36.9%] | 18.22 | 0 | 50.8% / 37.6% | 0, 50.8% / 37.6% |
| lp-tanner | x_bsc | 6.0% | Tuned BP | spa-d.2 | 1,024 | 306 | 0 | 29.9% [27.2%, 32.8%] | 18.03 | 0 | 39.5% / 33.3% | 0, 39.5% / 33.3% |
| lp-tanner | x_bsc | 6.0% | Q-BP | spa | 1,024 | 348 | 0 | 34.0% [31.1%, 36.9%] | 18.22 | 0 | 50.8% / 37.6% | 0, 50.8% / 37.6% |
| lp-tanner | x_bsc | 6.0% | Tuned Q-BP | spa-d.2 | 1,024 | 306 | 0 | 29.9% [27.2%, 32.8%] | 18.03 | 0 | 39.5% / 33.3% | 0, 39.5% / 33.3% |
| lp-tanner | x_bsc | 10.0% | BP | spa | 1,024 | 1,024 | 0 | 100.0% [99.6%, 100.0%] | 30.00 | 0 | 100.0% / 73.7% | — |
| lp-tanner | x_bsc | 10.0% | Tuned BP | ms | 1,024 | 1,024 | 0 | 100.0% [99.6%, 100.0%] | 30.00 | 0 | 100.0% / 73.7% | — |
| lp-tanner | x_bsc | 10.0% | Q-BP | spa | 1,024 | 1,024 | 0 | 100.0% [99.6%, 100.0%] | 30.00 | 0 | 100.0% / 73.7% | — |
| lp-tanner | x_bsc | 10.0% | Tuned Q-BP | ms | 1,024 | 1,024 | 0 | 100.0% [99.6%, 100.0%] | 30.00 | 0 | 100.0% / 73.7% | — |
| surface | depolarizing | 3.0% | BP | spa | 3,072 | 105 | 35 | 4.6% [3.9%, 5.4%] | 3.18 | 3,072 | 97.1% / 24.3% | 2, 14.1% / 100.0% |
| surface | depolarizing | 3.0% | Tuned BP | ms | 3,072 | 105 | 35 | 4.6% [3.9%, 5.4%] | 3.18 | 3,072 | 97.1% / 24.3% | 2, 14.1% / 100.0% |
| surface | depolarizing | 3.0% | Q-BP | spa | 3,072 | 39 | 29 | 2.2% [1.7%, 2.8%] | 1.49 | 3,072 | 97.1% / 50.0% | 2, 6.9% / 100.0% |
| surface | depolarizing | 3.0% | Tuned Q-BP | spa-d.2 | 3,072 | 32 | 33 | 2.1% [1.7%, 2.7%] | 1.42 | 3,072 | 91.4% / 49.2% | 2, 6.6% / 100.0% |
| surface | depolarizing | 9.0% | BP | spa | 3,072 | 643 | 240 | 28.7% [27.2%, 30.4%] | 9.40 | 3,072 | 98.0% / 33.3% | 1, 79.1% / 75.7% |
| surface | depolarizing | 9.0% | Tuned BP | ms | 3,072 | 643 | 240 | 28.7% [27.2%, 30.4%] | 9.40 | 3,072 | 98.0% / 33.3% | 1, 79.1% / 75.7% |
| surface | depolarizing | 9.0% | Q-BP | spa | 3,072 | 379 | 236 | 20.0% [18.6%, 21.5%] | 5.45 | 3,072 | 98.0% / 47.8% | 1, 57.5% / 79.0% |
| surface | depolarizing | 9.0% | Tuned Q-BP | ms-d.3 | 3,072 | 166 | 357 | 17.0% [15.7%, 18.4%] | 3.65 | 3,072 | 79.3% / 45.5% | 1, 46.9% / 75.7% |
| surface | depolarizing | 15.0% | BP | spa | 3,072 | 1,240 | 420 | 54.0% [52.3%, 55.8%] | 17.05 | 3,072 | 99.0% / 41.5% | 1, 85.9% / 84.3% |
| surface | depolarizing | 15.0% | Tuned BP | ms | 3,072 | 1,240 | 420 | 54.0% [52.3%, 55.8%] | 17.05 | 3,072 | 99.0% / 41.5% | 1, 85.9% / 84.3% |
| surface | depolarizing | 15.0% | Q-BP | spa | 3,072 | 844 | 472 | 42.8% [41.1%, 44.6%] | 10.29 | 3,072 | 99.0% / 52.4% | 1, 71.1% / 88.1% |
| surface | depolarizing | 15.0% | Tuned Q-BP | ms-d.3 | 3,072 | 369 | 775 | 37.2% [35.5%, 39.0%] | 6.59 | 3,072 | 86.5% / 52.6% | 1, 60.8% / 86.5% |
| surface | x_bsc | 2.0% | BP | spa | 3,072 | 65 | 26 | 3.0% [2.4%, 3.6%] | 1.65 | 3,072 | 98.5% / 72.5% | 0, 98.5% / 72.5% |
| surface | x_bsc | 2.0% | Tuned BP | ms | 3,072 | 65 | 26 | 3.0% [2.4%, 3.6%] | 1.65 | 3,072 | 98.5% / 72.5% | 0, 98.5% / 72.5% |
| surface | x_bsc | 2.0% | Q-BP | spa | 3,072 | 65 | 26 | 3.0% [2.4%, 3.6%] | 1.65 | 3,072 | 98.5% / 72.5% | 0, 98.5% / 72.5% |
| surface | x_bsc | 2.0% | Tuned Q-BP | ms | 3,072 | 65 | 26 | 3.0% [2.4%, 3.6%] | 1.65 | 3,072 | 98.5% / 72.5% | 0, 98.5% / 72.5% |
| surface | x_bsc | 6.0% | BP | spa | 3,072 | 377 | 176 | 18.0% [16.7%, 19.4%] | 4.73 | 3,072 | 98.9% / 79.9% | 0, 98.9% / 79.9% |
| surface | x_bsc | 6.0% | Tuned BP | ms | 3,072 | 377 | 176 | 18.0% [16.7%, 19.4%] | 4.73 | 3,072 | 98.9% / 79.9% | 0, 98.9% / 79.9% |
| surface | x_bsc | 6.0% | Q-BP | spa | 3,072 | 377 | 176 | 18.0% [16.7%, 19.4%] | 4.73 | 3,072 | 98.9% / 79.9% | 0, 98.9% / 79.9% |
| surface | x_bsc | 6.0% | Tuned Q-BP | ms | 3,072 | 377 | 176 | 18.0% [16.7%, 19.4%] | 4.73 | 3,072 | 98.9% / 79.9% | 0, 98.9% / 79.9% |
| surface | x_bsc | 10.0% | BP | spa | 3,072 | 804 | 386 | 38.7% [37.0%, 40.5%] | 8.92 | 3,072 | 98.1% / 82.9% | 0, 98.1% / 82.9% |
| surface | x_bsc | 10.0% | Tuned BP | spa-d.5 | 3,072 | 804 | 386 | 38.7% [37.0%, 40.5%] | 8.92 | 3,072 | 98.1% / 82.9% | 0, 98.1% / 82.9% |
| surface | x_bsc | 10.0% | Q-BP | spa | 3,072 | 804 | 386 | 38.7% [37.0%, 40.5%] | 8.92 | 3,072 | 98.1% / 82.9% | 0, 98.1% / 82.9% |
| surface | x_bsc | 10.0% | Tuned Q-BP | spa-d.5 | 3,072 | 804 | 386 | 38.7% [37.0%, 40.5%] | 8.92 | 3,072 | 98.1% / 82.9% | 0, 98.1% / 82.9% |

## Paired rescues and regressions

A rescue changes a failure to success on the same shot. A regression changes a success to failure. The two-sided exact paired test uses discordant IID outcomes. The table shows exploratory pointwise p-values across comparisons. It is descriptive across the whole family of comparisons.

| Code | Channel | Physical p | Baseline | Contender | Shots | Rescues | Regressions | Net | Exact paired p |
| --- | --- | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 4d-toric | depolarizing | 3.0% | BP | Tuned BP | 3,072 | 29 | 3 | +26 | 2.56e-06 |
| 4d-toric | depolarizing | 3.0% | Q-BP | Tuned Q-BP | 3,072 | 73 | 5 | +68 | 1.5e-16 |
| 4d-toric | depolarizing | 3.0% | BP | Q-BP | 3,072 | 159 | 3 | +156 | 2.42e-43 |
| 4d-toric | depolarizing | 3.0% | Tuned BP | Tuned Q-BP | 3,072 | 199 | 1 | +198 | 2.5e-58 |
| 4d-toric | depolarizing | 9.0% | BP | Tuned BP | 3,072 | 258 | 42 | +216 | 4.48e-39 |
| 4d-toric | depolarizing | 9.0% | Q-BP | Tuned Q-BP | 3,072 | 273 | 44 | +229 | 1.63e-41 |
| 4d-toric | depolarizing | 9.0% | BP | Q-BP | 3,072 | 799 | 62 | +737 | 4.41e-164 |
| 4d-toric | depolarizing | 9.0% | Tuned BP | Tuned Q-BP | 3,072 | 810 | 60 | +750 | 9.66e-169 |
| 4d-toric | depolarizing | 15.0% | BP | Tuned BP | 3,072 | 138 | 26 | +112 | 1.24e-19 |
| 4d-toric | depolarizing | 15.0% | Q-BP | Tuned Q-BP | 3,072 | 202 | 99 | +103 | 2.92e-09 |
| 4d-toric | depolarizing | 15.0% | BP | Q-BP | 3,072 | 668 | 88 | +580 | 3.43e-111 |
| 4d-toric | depolarizing | 15.0% | Tuned BP | Tuned Q-BP | 3,072 | 670 | 99 | +571 | 5.63e-105 |
| 4d-toric | x_bsc | 2.0% | BP | Tuned BP | 3,072 | 29 | 3 | +26 | 2.56e-06 |
| 4d-toric | x_bsc | 2.0% | Q-BP | Tuned Q-BP | 3,072 | 29 | 3 | +26 | 2.56e-06 |
| 4d-toric | x_bsc | 2.0% | BP | Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| 4d-toric | x_bsc | 2.0% | Tuned BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| 4d-toric | x_bsc | 6.0% | BP | Tuned BP | 3,072 | 214 | 35 | +179 | 1.53e-32 |
| 4d-toric | x_bsc | 6.0% | Q-BP | Tuned Q-BP | 3,072 | 214 | 35 | +179 | 1.53e-32 |
| 4d-toric | x_bsc | 6.0% | BP | Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| 4d-toric | x_bsc | 6.0% | Tuned BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| 4d-toric | x_bsc | 10.0% | BP | Tuned BP | 3,072 | 167 | 20 | +147 | 4.53e-30 |
| 4d-toric | x_bsc | 10.0% | Q-BP | Tuned Q-BP | 3,072 | 167 | 20 | +147 | 4.53e-30 |
| 4d-toric | x_bsc | 10.0% | BP | Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| 4d-toric | x_bsc | 10.0% | Tuned BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| a5 | depolarizing | 3.0% | BP | Tuned BP | 3,072 | 5 | 0 | +5 | 0.0625 |
| a5 | depolarizing | 3.0% | Q-BP | Tuned Q-BP | 3,072 | 1 | 0 | +1 | 1 |
| a5 | depolarizing | 3.0% | BP | Q-BP | 3,072 | 5 | 1 | +4 | 0.219 |
| a5 | depolarizing | 3.0% | Tuned BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| a5 | depolarizing | 9.0% | BP | Tuned BP | 3,072 | 155 | 40 | +115 | 3.54e-17 |
| a5 | depolarizing | 9.0% | Q-BP | Tuned Q-BP | 3,072 | 81 | 35 | +46 | 2.33e-05 |
| a5 | depolarizing | 9.0% | BP | Q-BP | 3,072 | 886 | 10 | +876 | 3.35e-247 |
| a5 | depolarizing | 9.0% | Tuned BP | Tuned Q-BP | 3,072 | 818 | 11 | +807 | 1.69e-225 |
| a5 | depolarizing | 15.0% | BP | Tuned BP | 3,072 | 54 | 6 | +48 | 9.72e-11 |
| a5 | depolarizing | 15.0% | Q-BP | Tuned Q-BP | 3,072 | 106 | 27 | +79 | 2.91e-12 |
| a5 | depolarizing | 15.0% | BP | Q-BP | 3,072 | 366 | 1 | +365 | 2.45e-108 |
| a5 | depolarizing | 15.0% | Tuned BP | Tuned Q-BP | 3,072 | 404 | 8 | +396 | 3.71e-108 |
| a5 | x_bsc | 2.0% | BP | Tuned BP | 3,072 | 2 | 0 | +2 | 0.5 |
| a5 | x_bsc | 2.0% | Q-BP | Tuned Q-BP | 3,072 | 2 | 0 | +2 | 0.5 |
| a5 | x_bsc | 2.0% | BP | Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| a5 | x_bsc | 2.0% | Tuned BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| a5 | x_bsc | 6.0% | BP | Tuned BP | 3,072 | 109 | 45 | +64 | 2.62e-07 |
| a5 | x_bsc | 6.0% | Q-BP | Tuned Q-BP | 3,072 | 109 | 45 | +64 | 2.62e-07 |
| a5 | x_bsc | 6.0% | BP | Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| a5 | x_bsc | 6.0% | Tuned BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| a5 | x_bsc | 10.0% | BP | Tuned BP | 3,072 | 126 | 15 | +111 | 4.97e-23 |
| a5 | x_bsc | 10.0% | Q-BP | Tuned Q-BP | 3,072 | 126 | 15 | +111 | 4.97e-23 |
| a5 | x_bsc | 10.0% | BP | Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| a5 | x_bsc | 10.0% | Tuned BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| b1 | depolarizing | 3.0% | BP | Tuned BP | 1,024 | 60 | 0 | +60 | 1.73e-18 |
| b1 | depolarizing | 3.0% | Q-BP | Tuned Q-BP | 1,024 | 12 | 0 | +12 | 0.000488 |
| b1 | depolarizing | 3.0% | BP | Q-BP | 1,024 | 53 | 5 | +48 | 3.5e-11 |
| b1 | depolarizing | 3.0% | Tuned BP | Tuned Q-BP | 1,024 | 0 | 0 | +0 | 1 |
| b1 | depolarizing | 9.0% | BP | Tuned BP | 1,024 | 527 | 1 | +526 | 1.2e-156 |
| b1 | depolarizing | 9.0% | Q-BP | Tuned Q-BP | 1,024 | 206 | 0 | +206 | 1.94e-62 |
| b1 | depolarizing | 9.0% | BP | Q-BP | 1,024 | 442 | 66 | +376 | 2.4e-69 |
| b1 | depolarizing | 9.0% | Tuned BP | Tuned Q-BP | 1,024 | 56 | 0 | +56 | 2.78e-17 |
| b1 | depolarizing | 15.0% | BP | Tuned BP | 1,024 | 0 | 0 | +0 | 1 |
| b1 | depolarizing | 15.0% | Q-BP | Tuned Q-BP | 1,024 | 76 | 25 | +51 | 3.72e-07 |
| b1 | depolarizing | 15.0% | BP | Q-BP | 1,024 | 197 | 1 | +196 | 9.91e-58 |
| b1 | depolarizing | 15.0% | Tuned BP | Tuned Q-BP | 1,024 | 248 | 1 | +247 | 5.53e-73 |
| b1 | x_bsc | 2.0% | BP | Tuned BP | 1,024 | 29 | 0 | +29 | 3.73e-09 |
| b1 | x_bsc | 2.0% | Q-BP | Tuned Q-BP | 1,024 | 29 | 0 | +29 | 3.73e-09 |
| b1 | x_bsc | 2.0% | BP | Q-BP | 1,024 | 0 | 0 | +0 | 1 |
| b1 | x_bsc | 2.0% | Tuned BP | Tuned Q-BP | 1,024 | 0 | 0 | +0 | 1 |
| b1 | x_bsc | 6.0% | BP | Tuned BP | 1,024 | 310 | 4 | +306 | 2.41e-86 |
| b1 | x_bsc | 6.0% | Q-BP | Tuned Q-BP | 1,024 | 310 | 4 | +306 | 2.41e-86 |
| b1 | x_bsc | 6.0% | BP | Q-BP | 1,024 | 0 | 0 | +0 | 1 |
| b1 | x_bsc | 6.0% | Tuned BP | Tuned Q-BP | 1,024 | 0 | 0 | +0 | 1 |
| b1 | x_bsc | 10.0% | BP | Tuned BP | 1,024 | 0 | 0 | +0 | 1 |
| b1 | x_bsc | 10.0% | Q-BP | Tuned Q-BP | 1,024 | 0 | 0 | +0 | 1 |
| b1 | x_bsc | 10.0% | BP | Q-BP | 1,024 | 0 | 0 | +0 | 1 |
| b1 | x_bsc | 10.0% | Tuned BP | Tuned Q-BP | 1,024 | 0 | 0 | +0 | 1 |
| bb108 | depolarizing | 3.0% | BP | Tuned BP | 3,072 | 28 | 1 | +27 | 1.12e-07 |
| bb108 | depolarizing | 3.0% | Q-BP | Tuned Q-BP | 3,072 | 2 | 1 | +1 | 1 |
| bb108 | depolarizing | 3.0% | BP | Q-BP | 3,072 | 27 | 0 | +27 | 1.49e-08 |
| bb108 | depolarizing | 3.0% | Tuned BP | Tuned Q-BP | 3,072 | 2 | 1 | +1 | 1 |
| bb108 | depolarizing | 9.0% | BP | Tuned BP | 3,072 | 190 | 62 | +128 | 2.73e-16 |
| bb108 | depolarizing | 9.0% | Q-BP | Tuned Q-BP | 3,072 | 77 | 40 | +37 | 0.0008 |
| bb108 | depolarizing | 9.0% | BP | Q-BP | 3,072 | 695 | 29 | +666 | 1.3e-166 |
| bb108 | depolarizing | 9.0% | Tuned BP | Tuned Q-BP | 3,072 | 599 | 24 | +575 | 7.2e-145 |
| bb108 | depolarizing | 15.0% | BP | Tuned BP | 3,072 | 159 | 11 | +148 | 8.85e-35 |
| bb108 | depolarizing | 15.0% | Q-BP | Tuned Q-BP | 3,072 | 153 | 60 | +93 | 1.49e-10 |
| bb108 | depolarizing | 15.0% | BP | Q-BP | 3,072 | 743 | 19 | +724 | 3.17e-192 |
| bb108 | depolarizing | 15.0% | Tuned BP | Tuned Q-BP | 3,072 | 702 | 33 | +669 | 2.49e-164 |
| bb108 | x_bsc | 2.0% | BP | Tuned BP | 3,072 | 10 | 1 | +9 | 0.0117 |
| bb108 | x_bsc | 2.0% | Q-BP | Tuned Q-BP | 3,072 | 10 | 1 | +9 | 0.0117 |
| bb108 | x_bsc | 2.0% | BP | Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| bb108 | x_bsc | 2.0% | Tuned BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| bb108 | x_bsc | 6.0% | BP | Tuned BP | 3,072 | 104 | 5 | +99 | 3.78e-25 |
| bb108 | x_bsc | 6.0% | Q-BP | Tuned Q-BP | 3,072 | 104 | 5 | +99 | 3.78e-25 |
| bb108 | x_bsc | 6.0% | BP | Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| bb108 | x_bsc | 6.0% | Tuned BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| bb108 | x_bsc | 10.0% | BP | Tuned BP | 3,072 | 257 | 20 | +237 | 1.29e-53 |
| bb108 | x_bsc | 10.0% | Q-BP | Tuned Q-BP | 3,072 | 257 | 20 | +237 | 1.29e-53 |
| bb108 | x_bsc | 10.0% | BP | Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| bb108 | x_bsc | 10.0% | Tuned BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| bb72 | depolarizing | 3.0% | BP | Tuned BP | 3,072 | 20 | 4 | +16 | 0.00154 |
| bb72 | depolarizing | 3.0% | Q-BP | Tuned Q-BP | 3,072 | 6 | 2 | +4 | 0.289 |
| bb72 | depolarizing | 3.0% | BP | Q-BP | 3,072 | 93 | 1 | +92 | 9.59e-27 |
| bb72 | depolarizing | 3.0% | Tuned BP | Tuned Q-BP | 3,072 | 80 | 0 | +80 | 1.65e-24 |
| bb72 | depolarizing | 9.0% | BP | Tuned BP | 3,072 | 107 | 27 | +80 | 1.82e-12 |
| bb72 | depolarizing | 9.0% | Q-BP | Tuned Q-BP | 3,072 | 59 | 22 | +37 | 4.77e-05 |
| bb72 | depolarizing | 9.0% | BP | Q-BP | 3,072 | 782 | 24 | +758 | 3.12e-197 |
| bb72 | depolarizing | 9.0% | Tuned BP | Tuned Q-BP | 3,072 | 732 | 17 | +715 | 1.19e-191 |
| bb72 | depolarizing | 15.0% | BP | Tuned BP | 3,072 | 122 | 22 | +100 | 5.45e-18 |
| bb72 | depolarizing | 15.0% | Q-BP | Tuned Q-BP | 3,072 | 98 | 69 | +29 | 0.03 |
| bb72 | depolarizing | 15.0% | BP | Q-BP | 3,072 | 637 | 18 | +619 | 8.36e-163 |
| bb72 | depolarizing | 15.0% | Tuned BP | Tuned Q-BP | 3,072 | 580 | 32 | +548 | 3.11e-131 |
| bb72 | x_bsc | 2.0% | BP | Tuned BP | 3,072 | 9 | 3 | +6 | 0.146 |
| bb72 | x_bsc | 2.0% | Q-BP | Tuned Q-BP | 3,072 | 9 | 3 | +6 | 0.146 |
| bb72 | x_bsc | 2.0% | BP | Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| bb72 | x_bsc | 2.0% | Tuned BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| bb72 | x_bsc | 6.0% | BP | Tuned BP | 3,072 | 123 | 49 | +74 | 1.58e-08 |
| bb72 | x_bsc | 6.0% | Q-BP | Tuned Q-BP | 3,072 | 123 | 49 | +74 | 1.58e-08 |
| bb72 | x_bsc | 6.0% | BP | Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| bb72 | x_bsc | 6.0% | Tuned BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| bb72 | x_bsc | 10.0% | BP | Tuned BP | 3,072 | 186 | 45 | +141 | 1.49e-21 |
| bb72 | x_bsc | 10.0% | Q-BP | Tuned Q-BP | 3,072 | 186 | 45 | +141 | 1.49e-21 |
| bb72 | x_bsc | 10.0% | BP | Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| bb72 | x_bsc | 10.0% | Tuned BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| color | depolarizing | 3.0% | BP | Tuned BP | 3,072 | 0 | 0 | +0 | 1 |
| color | depolarizing | 3.0% | Q-BP | Tuned Q-BP | 3,072 | 21 | 1 | +20 | 1.1e-05 |
| color | depolarizing | 3.0% | BP | Q-BP | 3,072 | 0 | 11 | -11 | 0.000977 |
| color | depolarizing | 3.0% | Tuned BP | Tuned Q-BP | 3,072 | 21 | 12 | +9 | 0.163 |
| color | depolarizing | 9.0% | BP | Tuned BP | 3,072 | 0 | 0 | +0 | 1 |
| color | depolarizing | 9.0% | Q-BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| color | depolarizing | 9.0% | BP | Q-BP | 3,072 | 102 | 86 | +16 | 0.274 |
| color | depolarizing | 9.0% | Tuned BP | Tuned Q-BP | 3,072 | 102 | 86 | +16 | 0.274 |
| color | depolarizing | 15.0% | BP | Tuned BP | 3,072 | 0 | 0 | +0 | 1 |
| color | depolarizing | 15.0% | Q-BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| color | depolarizing | 15.0% | BP | Q-BP | 3,072 | 108 | 187 | -79 | 4.94e-06 |
| color | depolarizing | 15.0% | Tuned BP | Tuned Q-BP | 3,072 | 108 | 187 | -79 | 4.94e-06 |
| color | x_bsc | 2.0% | BP | Tuned BP | 3,072 | 0 | 0 | +0 | 1 |
| color | x_bsc | 2.0% | Q-BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| color | x_bsc | 2.0% | BP | Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| color | x_bsc | 2.0% | Tuned BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| color | x_bsc | 6.0% | BP | Tuned BP | 3,072 | 0 | 0 | +0 | 1 |
| color | x_bsc | 6.0% | Q-BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| color | x_bsc | 6.0% | BP | Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| color | x_bsc | 6.0% | Tuned BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| color | x_bsc | 10.0% | BP | Tuned BP | 3,072 | 0 | 0 | +0 | 1 |
| color | x_bsc | 10.0% | Q-BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| color | x_bsc | 10.0% | BP | Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| color | x_bsc | 10.0% | Tuned BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| gross | depolarizing | 3.0% | BP | Tuned BP | 3,072 | 39 | 1 | +38 | 7.46e-11 |
| gross | depolarizing | 3.0% | Q-BP | Tuned Q-BP | 3,072 | 7 | 0 | +7 | 0.0156 |
| gross | depolarizing | 3.0% | BP | Q-BP | 3,072 | 36 | 2 | +34 | 5.4e-09 |
| gross | depolarizing | 3.0% | Tuned BP | Tuned Q-BP | 3,072 | 3 | 0 | +3 | 0.25 |
| gross | depolarizing | 9.0% | BP | Tuned BP | 3,072 | 221 | 5 | +216 | 8.91e-59 |
| gross | depolarizing | 9.0% | Q-BP | Tuned Q-BP | 3,072 | 72 | 7 | +65 | 1.06e-14 |
| gross | depolarizing | 9.0% | BP | Q-BP | 3,072 | 725 | 24 | +701 | 7.54e-181 |
| gross | depolarizing | 9.0% | Tuned BP | Tuned Q-BP | 3,072 | 562 | 12 | +550 | 7.86e-149 |
| gross | depolarizing | 15.0% | BP | Tuned BP | 3,072 | 146 | 5 | +141 | 4.44e-37 |
| gross | depolarizing | 15.0% | Q-BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| gross | depolarizing | 15.0% | BP | Q-BP | 3,072 | 850 | 8 | +842 | 7.41e-240 |
| gross | depolarizing | 15.0% | Tuned BP | Tuned Q-BP | 3,072 | 732 | 31 | +701 | 6.44e-175 |
| gross | x_bsc | 2.0% | BP | Tuned BP | 3,072 | 13 | 0 | +13 | 0.000244 |
| gross | x_bsc | 2.0% | Q-BP | Tuned Q-BP | 3,072 | 13 | 0 | +13 | 0.000244 |
| gross | x_bsc | 2.0% | BP | Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| gross | x_bsc | 2.0% | Tuned BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| gross | x_bsc | 6.0% | BP | Tuned BP | 3,072 | 149 | 38 | +111 | 9.79e-17 |
| gross | x_bsc | 6.0% | Q-BP | Tuned Q-BP | 3,072 | 149 | 38 | +111 | 9.79e-17 |
| gross | x_bsc | 6.0% | BP | Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| gross | x_bsc | 6.0% | Tuned BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| gross | x_bsc | 10.0% | BP | Tuned BP | 3,072 | 218 | 14 | +204 | 3.11e-48 |
| gross | x_bsc | 10.0% | Q-BP | Tuned Q-BP | 3,072 | 218 | 14 | +204 | 3.11e-48 |
| gross | x_bsc | 10.0% | BP | Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| gross | x_bsc | 10.0% | Tuned BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| hgp225 | depolarizing | 3.0% | BP | Tuned BP | 3,072 | 27 | 7 | +20 | 0.000821 |
| hgp225 | depolarizing | 3.0% | Q-BP | Tuned Q-BP | 3,072 | 194 | 23 | +171 | 6.81e-35 |
| hgp225 | depolarizing | 3.0% | BP | Q-BP | 3,072 | 614 | 16 | +598 | 1.12e-158 |
| hgp225 | depolarizing | 3.0% | Tuned BP | Tuned Q-BP | 3,072 | 762 | 13 | +749 | 5.41e-206 |
| hgp225 | depolarizing | 9.0% | BP | Tuned BP | 3,072 | 3 | 0 | +3 | 0.25 |
| hgp225 | depolarizing | 9.0% | Q-BP | Tuned Q-BP | 3,072 | 104 | 19 | +85 | 2.22e-15 |
| hgp225 | depolarizing | 9.0% | BP | Q-BP | 3,072 | 80 | 0 | +80 | 1.65e-24 |
| hgp225 | depolarizing | 9.0% | Tuned BP | Tuned Q-BP | 3,072 | 163 | 1 | +162 | 1.41e-47 |
| hgp225 | depolarizing | 15.0% | BP | Tuned BP | 3,072 | 0 | 0 | +0 | 1 |
| hgp225 | depolarizing | 15.0% | Q-BP | Tuned Q-BP | 3,072 | 2 | 0 | +2 | 0.5 |
| hgp225 | depolarizing | 15.0% | BP | Q-BP | 3,072 | 3 | 0 | +3 | 0.25 |
| hgp225 | depolarizing | 15.0% | Tuned BP | Tuned Q-BP | 3,072 | 5 | 0 | +5 | 0.0625 |
| hgp225 | x_bsc | 2.0% | BP | Tuned BP | 3,072 | 42 | 14 | +28 | 0.000234 |
| hgp225 | x_bsc | 2.0% | Q-BP | Tuned Q-BP | 3,072 | 42 | 14 | +28 | 0.000234 |
| hgp225 | x_bsc | 2.0% | BP | Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| hgp225 | x_bsc | 2.0% | Tuned BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| hgp225 | x_bsc | 6.0% | BP | Tuned BP | 3,072 | 18 | 10 | +8 | 0.185 |
| hgp225 | x_bsc | 6.0% | Q-BP | Tuned Q-BP | 3,072 | 18 | 10 | +8 | 0.185 |
| hgp225 | x_bsc | 6.0% | BP | Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| hgp225 | x_bsc | 6.0% | Tuned BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| hgp225 | x_bsc | 10.0% | BP | Tuned BP | 3,072 | 1 | 0 | +1 | 1 |
| hgp225 | x_bsc | 10.0% | Q-BP | Tuned Q-BP | 3,072 | 1 | 0 | +1 | 1 |
| hgp225 | x_bsc | 10.0% | BP | Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| hgp225 | x_bsc | 10.0% | Tuned BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| lp-tanner | depolarizing | 3.0% | BP | Tuned BP | 1,024 | 5 | 0 | +5 | 0.0625 |
| lp-tanner | depolarizing | 3.0% | Q-BP | Tuned Q-BP | 1,024 | 0 | 0 | +0 | 1 |
| lp-tanner | depolarizing | 3.0% | BP | Q-BP | 1,024 | 5 | 0 | +5 | 0.0625 |
| lp-tanner | depolarizing | 3.0% | Tuned BP | Tuned Q-BP | 1,024 | 0 | 0 | +0 | 1 |
| lp-tanner | depolarizing | 9.0% | BP | Tuned BP | 1,024 | 94 | 26 | +68 | 3.14e-10 |
| lp-tanner | depolarizing | 9.0% | Q-BP | Tuned Q-BP | 1,024 | 42 | 7 | +35 | 3.62e-07 |
| lp-tanner | depolarizing | 9.0% | BP | Q-BP | 1,024 | 511 | 8 | +503 | 1.46e-139 |
| lp-tanner | depolarizing | 9.0% | Tuned BP | Tuned Q-BP | 1,024 | 470 | 0 | +470 | 6.56e-142 |
| lp-tanner | depolarizing | 15.0% | BP | Tuned BP | 1,024 | 0 | 0 | +0 | 1 |
| lp-tanner | depolarizing | 15.0% | Q-BP | Tuned Q-BP | 1,024 | 0 | 0 | +0 | 1 |
| lp-tanner | depolarizing | 15.0% | BP | Q-BP | 1,024 | 1 | 0 | +1 | 1 |
| lp-tanner | depolarizing | 15.0% | Tuned BP | Tuned Q-BP | 1,024 | 1 | 0 | +1 | 1 |
| lp-tanner | x_bsc | 2.0% | BP | Tuned BP | 1,024 | 0 | 0 | +0 | 1 |
| lp-tanner | x_bsc | 2.0% | Q-BP | Tuned Q-BP | 1,024 | 0 | 0 | +0 | 1 |
| lp-tanner | x_bsc | 2.0% | BP | Q-BP | 1,024 | 0 | 0 | +0 | 1 |
| lp-tanner | x_bsc | 2.0% | Tuned BP | Tuned Q-BP | 1,024 | 0 | 0 | +0 | 1 |
| lp-tanner | x_bsc | 6.0% | BP | Tuned BP | 1,024 | 56 | 14 | +42 | 4.3e-07 |
| lp-tanner | x_bsc | 6.0% | Q-BP | Tuned Q-BP | 1,024 | 56 | 14 | +42 | 4.3e-07 |
| lp-tanner | x_bsc | 6.0% | BP | Q-BP | 1,024 | 0 | 0 | +0 | 1 |
| lp-tanner | x_bsc | 6.0% | Tuned BP | Tuned Q-BP | 1,024 | 0 | 0 | +0 | 1 |
| lp-tanner | x_bsc | 10.0% | BP | Tuned BP | 1,024 | 0 | 0 | +0 | 1 |
| lp-tanner | x_bsc | 10.0% | Q-BP | Tuned Q-BP | 1,024 | 0 | 0 | +0 | 1 |
| lp-tanner | x_bsc | 10.0% | BP | Q-BP | 1,024 | 0 | 0 | +0 | 1 |
| lp-tanner | x_bsc | 10.0% | Tuned BP | Tuned Q-BP | 1,024 | 0 | 0 | +0 | 1 |
| surface | depolarizing | 3.0% | BP | Tuned BP | 3,072 | 0 | 0 | +0 | 1 |
| surface | depolarizing | 3.0% | Q-BP | Tuned Q-BP | 3,072 | 3 | 0 | +3 | 0.25 |
| surface | depolarizing | 3.0% | BP | Q-BP | 3,072 | 74 | 2 | +72 | 7.75e-20 |
| surface | depolarizing | 3.0% | Tuned BP | Tuned Q-BP | 3,072 | 76 | 1 | +75 | 1.03e-21 |
| surface | depolarizing | 9.0% | BP | Tuned BP | 3,072 | 0 | 0 | +0 | 1 |
| surface | depolarizing | 9.0% | Q-BP | Tuned Q-BP | 3,072 | 93 | 1 | +92 | 9.59e-27 |
| surface | depolarizing | 9.0% | BP | Q-BP | 3,072 | 305 | 37 | +268 | 1.4e-53 |
| surface | depolarizing | 9.0% | Tuned BP | Tuned Q-BP | 3,072 | 370 | 10 | +360 | 1.28e-95 |
| surface | depolarizing | 15.0% | BP | Tuned BP | 3,072 | 0 | 0 | +0 | 1 |
| surface | depolarizing | 15.0% | Q-BP | Tuned Q-BP | 3,072 | 172 | 0 | +172 | 3.34e-52 |
| surface | depolarizing | 15.0% | BP | Q-BP | 3,072 | 400 | 56 | +344 | 4.14e-65 |
| surface | depolarizing | 15.0% | Tuned BP | Tuned Q-BP | 3,072 | 531 | 15 | +516 | 6.43e-136 |
| surface | x_bsc | 2.0% | BP | Tuned BP | 3,072 | 0 | 0 | +0 | 1 |
| surface | x_bsc | 2.0% | Q-BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| surface | x_bsc | 2.0% | BP | Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| surface | x_bsc | 2.0% | Tuned BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| surface | x_bsc | 6.0% | BP | Tuned BP | 3,072 | 0 | 0 | +0 | 1 |
| surface | x_bsc | 6.0% | Q-BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| surface | x_bsc | 6.0% | BP | Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| surface | x_bsc | 6.0% | Tuned BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| surface | x_bsc | 10.0% | BP | Tuned BP | 3,072 | 0 | 0 | +0 | 1 |
| surface | x_bsc | 10.0% | Q-BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| surface | x_bsc | 10.0% | BP | Q-BP | 3,072 | 0 | 0 | +0 | 1 |
| surface | x_bsc | 10.0% | Tuned BP | Tuned Q-BP | 3,072 | 0 | 0 | +0 | 1 |

## Logical class certainty

The top-class posterior sums physical representatives over each logical class. A small gap between representatives can coexist with high total mass on one logical class. The Bayes-risk column averages $1-\max_C P(C\mid s)$ only over complete IID cohorts with exact class masses. For the gap-conditioned rows the true-class MAP count includes ties and is a separate empirical diagnostic. Syndromes and classes with a missing exact mass are unavailable for this calculation.

| Code | Channel | Physical p | Subset | Decoder | Shots | Failures | Syndrome failures | Mean top-class mass | Ground truth in MAP set | Failures when truth in MAP set | Expected Bayes risk |
| --- | --- | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| color | depolarizing | 3.0% | all | BP | 3,072 | 102 | 0 | 98.7% | 3057 | 89 | 1.3% |
| color | depolarizing | 3.0% | all | Tuned BP | 3,072 | 102 | 0 | 98.7% | 3057 | 89 | 1.3% |
| color | depolarizing | 3.0% | all | Q-BP | 3,072 | 113 | 32 | 98.7% | 3057 | 100 | 1.3% |
| color | depolarizing | 3.0% | all | Tuned Q-BP | 3,072 | 93 | 25 | 98.7% | 3057 | 79 | 1.3% |
| color | depolarizing | 3.0% | gap_zero/top_mass_at_least_0.9 | BP | 15 | 13 | 0 | 96.9% | 0 | 0 | — |
| color | depolarizing | 3.0% | gap_zero/top_mass_at_least_0.9 | Tuned BP | 15 | 13 | 0 | 96.9% | 0 | 0 | — |
| color | depolarizing | 3.0% | gap_zero/top_mass_at_least_0.9 | Q-BP | 15 | 13 | 0 | 96.9% | 0 | 0 | — |
| color | depolarizing | 3.0% | gap_zero/top_mass_at_least_0.9 | Tuned Q-BP | 15 | 14 | 0 | 96.9% | 0 | 0 | — |
| color | depolarizing | 9.0% | all | BP | 3,072 | 420 | 0 | 90.3% | 2960 | 325 | 9.7% |
| color | depolarizing | 9.0% | all | Tuned BP | 3,072 | 420 | 0 | 90.3% | 2960 | 325 | 9.7% |
| color | depolarizing | 9.0% | all | Q-BP | 3,072 | 404 | 228 | 90.3% | 2960 | 295 | 9.7% |
| color | depolarizing | 9.0% | all | Tuned Q-BP | 3,072 | 404 | 228 | 90.3% | 2960 | 295 | 9.7% |
| color | depolarizing | 9.0% | gap_zero/top_mass_at_least_0.9 | BP | 103 | 86 | 0 | 90.4% | 0 | 0 | — |
| color | depolarizing | 9.0% | gap_zero/top_mass_at_least_0.9 | Tuned BP | 103 | 86 | 0 | 90.4% | 0 | 0 | — |
| color | depolarizing | 9.0% | gap_zero/top_mass_at_least_0.9 | Q-BP | 103 | 100 | 0 | 90.4% | 0 | 0 | — |
| color | depolarizing | 9.0% | gap_zero/top_mass_at_least_0.9 | Tuned Q-BP | 103 | 100 | 0 | 90.4% | 0 | 0 | — |
| color | depolarizing | 15.0% | all | BP | 3,072 | 809 | 0 | 78.3% | 2758 | 522 | 21.7% |
| color | depolarizing | 15.0% | all | Tuned BP | 3,072 | 809 | 0 | 78.3% | 2758 | 522 | 21.7% |
| color | depolarizing | 15.0% | all | Q-BP | 3,072 | 888 | 585 | 78.3% | 2758 | 588 | 21.7% |
| color | depolarizing | 15.0% | all | Tuned Q-BP | 3,072 | 888 | 585 | 78.3% | 2758 | 588 | 21.7% |
| color | depolarizing | 15.0% | gap_zero/top_mass_at_least_0.9 | BP | 6 | 6 | 0 | 99.6% | 0 | 0 | — |
| color | depolarizing | 15.0% | gap_zero/top_mass_at_least_0.9 | Tuned BP | 6 | 6 | 0 | 99.6% | 0 | 0 | — |
| color | depolarizing | 15.0% | gap_zero/top_mass_at_least_0.9 | Q-BP | 6 | 6 | 0 | 99.6% | 0 | 0 | — |
| color | depolarizing | 15.0% | gap_zero/top_mass_at_least_0.9 | Tuned Q-BP | 6 | 6 | 0 | 99.6% | 0 | 0 | — |
| color | x_bsc | 2.0% | all | BP | 3,072 | 69 | 0 | 99.3% | 3056 | 54 | 0.7% |
| color | x_bsc | 2.0% | all | Tuned BP | 3,072 | 69 | 0 | 99.3% | 3056 | 54 | 0.7% |
| color | x_bsc | 2.0% | all | Q-BP | 3,072 | 69 | 0 | 99.3% | 3056 | 54 | 0.7% |
| color | x_bsc | 2.0% | all | Tuned Q-BP | 3,072 | 69 | 0 | 99.3% | 3056 | 54 | 0.7% |
| color | x_bsc | 2.0% | gap_zero/top_mass_at_least_0.9 | BP | 16 | 15 | 0 | 94.2% | 0 | 0 | — |
| color | x_bsc | 2.0% | gap_zero/top_mass_at_least_0.9 | Tuned BP | 16 | 15 | 0 | 94.2% | 0 | 0 | — |
| color | x_bsc | 2.0% | gap_zero/top_mass_at_least_0.9 | Q-BP | 16 | 15 | 0 | 94.2% | 0 | 0 | — |
| color | x_bsc | 2.0% | gap_zero/top_mass_at_least_0.9 | Tuned Q-BP | 16 | 15 | 0 | 94.2% | 0 | 0 | — |
| color | x_bsc | 6.0% | all | BP | 3,072 | 268 | 0 | 94.1% | 2900 | 130 | 5.9% |
| color | x_bsc | 6.0% | all | Tuned BP | 3,072 | 268 | 0 | 94.1% | 2900 | 130 | 5.9% |
| color | x_bsc | 6.0% | all | Q-BP | 3,072 | 268 | 0 | 94.1% | 2900 | 130 | 5.9% |
| color | x_bsc | 6.0% | all | Tuned Q-BP | 3,072 | 268 | 0 | 94.1% | 2900 | 130 | 5.9% |
| color | x_bsc | 6.0% | gap_zero/top_mass_at_least_0.9 | BP | 5 | 5 | 0 | 99.8% | 0 | 0 | — |
| color | x_bsc | 6.0% | gap_zero/top_mass_at_least_0.9 | Tuned BP | 5 | 5 | 0 | 99.8% | 0 | 0 | — |
| color | x_bsc | 6.0% | gap_zero/top_mass_at_least_0.9 | Q-BP | 5 | 5 | 0 | 99.8% | 0 | 0 | — |
| color | x_bsc | 6.0% | gap_zero/top_mass_at_least_0.9 | Tuned Q-BP | 5 | 5 | 0 | 99.8% | 0 | 0 | — |
| color | x_bsc | 10.0% | all | BP | 3,072 | 502 | 0 | 87.1% | 2661 | 162 | 12.9% |
| color | x_bsc | 10.0% | all | Tuned BP | 3,072 | 502 | 0 | 87.1% | 2661 | 162 | 12.9% |
| color | x_bsc | 10.0% | all | Q-BP | 3,072 | 502 | 0 | 87.1% | 2661 | 162 | 12.9% |
| color | x_bsc | 10.0% | all | Tuned Q-BP | 3,072 | 502 | 0 | 87.1% | 2661 | 162 | 12.9% |
| color | x_bsc | 10.0% | gap_zero/top_mass_at_least_0.9 | BP | 24 | 24 | 0 | 99.0% | 0 | 0 | — |
| color | x_bsc | 10.0% | gap_zero/top_mass_at_least_0.9 | Tuned BP | 24 | 24 | 0 | 99.0% | 0 | 0 | — |
| color | x_bsc | 10.0% | gap_zero/top_mass_at_least_0.9 | Q-BP | 24 | 24 | 0 | 99.0% | 0 | 0 | — |
| color | x_bsc | 10.0% | gap_zero/top_mass_at_least_0.9 | Tuned Q-BP | 24 | 24 | 0 | 99.0% | 0 | 0 | — |
| surface | x_bsc | 2.0% | all | BP | 3,072 | 91 | 65 | 99.1% | 3042 | 61 | 0.9% |
| surface | x_bsc | 2.0% | all | Tuned BP | 3,072 | 91 | 65 | 99.1% | 3042 | 61 | 0.9% |
| surface | x_bsc | 2.0% | all | Q-BP | 3,072 | 91 | 65 | 99.1% | 3042 | 61 | 0.9% |
| surface | x_bsc | 2.0% | all | Tuned Q-BP | 3,072 | 91 | 65 | 99.1% | 3042 | 61 | 0.9% |
| surface | x_bsc | 2.0% | gap_zero/top_mass_at_least_0.9 | BP | 61 | 60 | 56 | 94.5% | 54 | 53 | — |
| surface | x_bsc | 2.0% | gap_zero/top_mass_at_least_0.9 | Tuned BP | 61 | 60 | 56 | 94.5% | 54 | 53 | — |
| surface | x_bsc | 2.0% | gap_zero/top_mass_at_least_0.9 | Q-BP | 61 | 60 | 56 | 94.5% | 54 | 53 | — |
| surface | x_bsc | 2.0% | gap_zero/top_mass_at_least_0.9 | Tuned Q-BP | 61 | 60 | 56 | 94.5% | 54 | 53 | — |
| surface | x_bsc | 6.0% | all | BP | 3,072 | 553 | 377 | 91.4% | 2813 | 294 | 8.6% |
| surface | x_bsc | 6.0% | all | Tuned BP | 3,072 | 553 | 377 | 91.4% | 2813 | 294 | 8.6% |
| surface | x_bsc | 6.0% | all | Q-BP | 3,072 | 553 | 377 | 91.4% | 2813 | 294 | 8.6% |
| surface | x_bsc | 6.0% | all | Tuned Q-BP | 3,072 | 553 | 377 | 91.4% | 2813 | 294 | 8.6% |
| surface | x_bsc | 6.0% | gap_zero/top_mass_at_least_0.9 | BP | 3 | 3 | 0 | 95.7% | 0 | 0 | — |
| surface | x_bsc | 6.0% | gap_zero/top_mass_at_least_0.9 | Tuned BP | 3 | 3 | 0 | 95.7% | 0 | 0 | — |
| surface | x_bsc | 6.0% | gap_zero/top_mass_at_least_0.9 | Q-BP | 3 | 3 | 0 | 95.7% | 0 | 0 | — |
| surface | x_bsc | 6.0% | gap_zero/top_mass_at_least_0.9 | Tuned Q-BP | 3 | 3 | 0 | 95.7% | 0 | 0 | — |
| surface | x_bsc | 10.0% | all | BP | 3,072 | 1190 | 804 | 76.8% | 2455 | 573 | 23.2% |
| surface | x_bsc | 10.0% | all | Tuned BP | 3,072 | 1190 | 804 | 76.8% | 2455 | 573 | 23.2% |
| surface | x_bsc | 10.0% | all | Q-BP | 3,072 | 1190 | 804 | 76.8% | 2455 | 573 | 23.2% |
| surface | x_bsc | 10.0% | all | Tuned Q-BP | 3,072 | 1190 | 804 | 76.8% | 2455 | 573 | 23.2% |
| surface | x_bsc | 10.0% | gap_zero/top_mass_at_least_0.9 | BP | 4 | 4 | 0 | 99.1% | 0 | 0 | — |
| surface | x_bsc | 10.0% | gap_zero/top_mass_at_least_0.9 | Tuned BP | 4 | 4 | 0 | 99.1% | 0 | 0 | — |
| surface | x_bsc | 10.0% | gap_zero/top_mass_at_least_0.9 | Q-BP | 4 | 4 | 0 | 99.1% | 0 | 0 | — |
| surface | x_bsc | 10.0% | gap_zero/top_mass_at_least_0.9 | Tuned Q-BP | 4 | 4 | 0 | 99.1% | 0 | 0 | — |

## Structured challenges

Identity, half-stabilizer, near-half and background-perturbed errors probe the mechanism by construction. For an odd-weight generator a floor-half split need not have an equal-weight complement. Their failure fractions describe the selected challenge sets. The underlying population in the IID section comes from the declared noise channel. Use the CSV to inspect each challenge construction separately.

| Code | Channel | Physical p | Decoder | Policy | Shots | Syndrome fail | Logical fail | All fail (95% CI) | Mean sweeps | Certified | Equal-gap precision / recall | Frozen cutoff and precision / recall |
| --- | --- | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| 4d-toric | depolarizing | 3.0% | BP | spa | 73 | 37 | 0 | 50.7% | 18.16 | 24 | 77.1% / 100.0% | 2, 51.4% / 100.0% |
| 4d-toric | depolarizing | 3.0% | Tuned BP | spa-d.5 | 73 | 38 | 0 | 52.1% | 17.88 | 24 | 79.2% / 100.0% | 2, 52.8% / 100.0% |
| 4d-toric | depolarizing | 3.0% | Q-BP | spa | 73 | 30 | 0 | 41.1% | 16.56 | 24 | 62.5% / 100.0% | 2, 41.7% / 100.0% |
| 4d-toric | depolarizing | 3.0% | Tuned Q-BP | spa-d.5 | 73 | 29 | 0 | 39.7% | 14.63 | 24 | 60.4% / 100.0% | 4, 40.3% / 100.0% |
| 4d-toric | depolarizing | 9.0% | BP | spa | 73 | 36 | 0 | 49.3% | 18.51 | 24 | 75.0% / 100.0% | 2, 50.0% / 100.0% |
| 4d-toric | depolarizing | 9.0% | Tuned BP | spa-d.5 | 73 | 35 | 0 | 47.9% | 17.19 | 24 | 72.9% / 100.0% | 2, 48.6% / 100.0% |
| 4d-toric | depolarizing | 9.0% | Q-BP | spa | 73 | 32 | 0 | 43.8% | 16.12 | 24 | 66.7% / 100.0% | 1, 66.7% / 100.0% |
| 4d-toric | depolarizing | 9.0% | Tuned Q-BP | spa-d.5 | 73 | 29 | 0 | 39.7% | 14.47 | 24 | 60.4% / 100.0% | 1, 60.4% / 100.0% |
| 4d-toric | depolarizing | 15.0% | BP | spa | 73 | 37 | 0 | 50.7% | 18.16 | 24 | 77.1% / 100.0% | 1, 77.1% / 100.0% |
| 4d-toric | depolarizing | 15.0% | Tuned BP | spa-d.5 | 73 | 36 | 0 | 49.3% | 17.41 | 24 | 75.0% / 100.0% | 1, 75.0% / 100.0% |
| 4d-toric | depolarizing | 15.0% | Q-BP | spa | 73 | 35 | 0 | 47.9% | 16.81 | 24 | 72.9% / 100.0% | 1, 72.9% / 100.0% |
| 4d-toric | depolarizing | 15.0% | Tuned Q-BP | nms-a.75-d.3 | 73 | 32 | 1 | 45.2% | 16.58 | 24 | 68.8% / 100.0% | 1, 68.8% / 100.0% |
| 4d-toric | x_bsc | 2.0% | BP | spa | 73 | 32 | 0 | 43.8% | 15.41 | 24 | 66.7% / 100.0% | 2, 44.4% / 100.0% |
| 4d-toric | x_bsc | 2.0% | Tuned BP | spa-d.5 | 73 | 33 | 0 | 45.2% | 14.97 | 24 | 68.8% / 100.0% | 2, 45.8% / 100.0% |
| 4d-toric | x_bsc | 2.0% | Q-BP | spa | 73 | 32 | 0 | 43.8% | 15.41 | 24 | 66.7% / 100.0% | 2, 44.4% / 100.0% |
| 4d-toric | x_bsc | 2.0% | Tuned Q-BP | spa-d.5 | 73 | 33 | 0 | 45.2% | 14.97 | 24 | 68.8% / 100.0% | 2, 45.8% / 100.0% |
| 4d-toric | x_bsc | 6.0% | BP | spa | 73 | 33 | 1 | 46.6% | 16.45 | 24 | 70.8% / 100.0% | 0, 70.8% / 100.0% |
| 4d-toric | x_bsc | 6.0% | Tuned BP | spa-d.5 | 73 | 33 | 0 | 45.2% | 15.60 | 24 | 68.8% / 100.0% | 0, 68.8% / 100.0% |
| 4d-toric | x_bsc | 6.0% | Q-BP | spa | 73 | 33 | 1 | 46.6% | 16.45 | 24 | 70.8% / 100.0% | 0, 70.8% / 100.0% |
| 4d-toric | x_bsc | 6.0% | Tuned Q-BP | spa-d.5 | 73 | 33 | 0 | 45.2% | 15.60 | 24 | 68.8% / 100.0% | 0, 68.8% / 100.0% |
| 4d-toric | x_bsc | 10.0% | BP | spa | 73 | 29 | 0 | 39.7% | 13.70 | 24 | 60.4% / 100.0% | 0, 60.4% / 100.0% |
| 4d-toric | x_bsc | 10.0% | Tuned BP | spa-d.2 | 73 | 29 | 0 | 39.7% | 13.88 | 24 | 60.4% / 100.0% | 0, 60.4% / 100.0% |
| 4d-toric | x_bsc | 10.0% | Q-BP | spa | 73 | 29 | 0 | 39.7% | 13.70 | 24 | 60.4% / 100.0% | 0, 60.4% / 100.0% |
| 4d-toric | x_bsc | 10.0% | Tuned Q-BP | spa-d.2 | 73 | 29 | 0 | 39.7% | 13.88 | 24 | 60.4% / 100.0% | 0, 60.4% / 100.0% |
| a5 | depolarizing | 3.0% | BP | spa | 73 | 27 | 0 | 37.0% | 18.52 | 0 | 56.2% / 100.0% | 5, 37.5% / 100.0% |
| a5 | depolarizing | 3.0% | Tuned BP | nms-a.75-d.3 | 73 | 21 | 0 | 28.8% | 15.27 | 0 | 43.8% / 100.0% | — |
| a5 | depolarizing | 3.0% | Q-BP | spa | 73 | 28 | 0 | 38.4% | 17.40 | 0 | 58.3% / 100.0% | — |
| a5 | depolarizing | 3.0% | Tuned Q-BP | spa-d.2 | 73 | 1 | 0 | 1.4% | 10.03 | 0 | 2.1% / 100.0% | — |
| a5 | depolarizing | 9.0% | BP | spa | 73 | 22 | 0 | 30.1% | 15.67 | 0 | 45.8% / 100.0% | 3, 30.6% / 100.0% |
| a5 | depolarizing | 9.0% | Tuned BP | nms-a.75-d.3 | 73 | 22 | 0 | 30.1% | 15.44 | 0 | 45.8% / 100.0% | 3, 30.6% / 100.0% |
| a5 | depolarizing | 9.0% | Q-BP | spa | 73 | 25 | 0 | 34.2% | 15.86 | 0 | 52.1% / 100.0% | 2, 34.7% / 100.0% |
| a5 | depolarizing | 9.0% | Tuned Q-BP | nms-a.75-d.3 | 73 | 10 | 0 | 13.7% | 12.96 | 0 | 20.8% / 100.0% | 2, 13.9% / 100.0% |
| a5 | depolarizing | 15.0% | BP | spa | 73 | 14 | 0 | 19.2% | 13.62 | 0 | 29.2% / 100.0% | 2, 19.4% / 100.0% |
| a5 | depolarizing | 15.0% | Tuned BP | nms-a.75-d.3 | 73 | 25 | 0 | 34.2% | 16.62 | 0 | 52.1% / 100.0% | 2, 34.7% / 100.0% |
| a5 | depolarizing | 15.0% | Q-BP | spa | 73 | 19 | 0 | 26.0% | 13.58 | 0 | 39.6% / 100.0% | 2, 26.4% / 100.0% |
| a5 | depolarizing | 15.0% | Tuned Q-BP | nms-a.75-d.3 | 73 | 4 | 0 | 5.5% | 12.90 | 0 | 8.3% / 100.0% | 2, 5.6% / 100.0% |
| a5 | x_bsc | 2.0% | BP | spa | 73 | 24 | 0 | 32.9% | 16.27 | 0 | 50.0% / 100.0% | 4, 33.3% / 100.0% |
| a5 | x_bsc | 2.0% | Tuned BP | spa-d.2 | 73 | 1 | 0 | 1.4% | 9.78 | 0 | 2.1% / 100.0% | — |
| a5 | x_bsc | 2.0% | Q-BP | spa | 73 | 24 | 0 | 32.9% | 16.27 | 0 | 50.0% / 100.0% | 4, 33.3% / 100.0% |
| a5 | x_bsc | 2.0% | Tuned Q-BP | spa-d.2 | 73 | 1 | 0 | 1.4% | 9.78 | 0 | 2.1% / 100.0% | — |
| a5 | x_bsc | 6.0% | BP | spa | 73 | 16 | 0 | 21.9% | 13.04 | 0 | 33.3% / 100.0% | 2, 22.2% / 100.0% |
| a5 | x_bsc | 6.0% | Tuned BP | nms-a.75-d.3 | 73 | 19 | 0 | 26.0% | 13.90 | 0 | 39.6% / 100.0% | 2, 26.4% / 100.0% |
| a5 | x_bsc | 6.0% | Q-BP | spa | 73 | 16 | 0 | 21.9% | 13.04 | 0 | 33.3% / 100.0% | 2, 22.2% / 100.0% |
| a5 | x_bsc | 6.0% | Tuned Q-BP | nms-a.75-d.3 | 73 | 19 | 0 | 26.0% | 13.90 | 0 | 39.6% / 100.0% | 2, 26.4% / 100.0% |
| a5 | x_bsc | 10.0% | BP | spa | 73 | 14 | 0 | 19.2% | 11.49 | 0 | 29.2% / 100.0% | 2, 19.4% / 100.0% |
| a5 | x_bsc | 10.0% | Tuned BP | ms-d.3 | 73 | 12 | 0 | 16.4% | 11.89 | 0 | 25.0% / 100.0% | 2, 16.7% / 100.0% |
| a5 | x_bsc | 10.0% | Q-BP | spa | 73 | 14 | 0 | 19.2% | 11.49 | 0 | 29.2% / 100.0% | 2, 19.4% / 100.0% |
| a5 | x_bsc | 10.0% | Tuned Q-BP | ms-d.3 | 73 | 12 | 0 | 16.4% | 11.89 | 0 | 25.0% / 100.0% | 2, 16.7% / 100.0% |
| b1 | depolarizing | 3.0% | BP | spa | 73 | 34 | 0 | 46.6% | 20.53 | 0 | 70.8% / 100.0% | 1, 70.8% / 100.0% |
| b1 | depolarizing | 3.0% | Tuned BP | spa-d.5 | 73 | 38 | 0 | 52.1% | 19.55 | 0 | 79.2% / 100.0% | — |
| b1 | depolarizing | 3.0% | Q-BP | spa | 73 | 38 | 0 | 52.1% | 19.30 | 0 | 79.2% / 100.0% | 0, 79.2% / 100.0% |
| b1 | depolarizing | 3.0% | Tuned Q-BP | spa-d.5 | 73 | 36 | 0 | 49.3% | 18.07 | 0 | 75.0% / 100.0% | — |
| b1 | depolarizing | 9.0% | BP | spa | 73 | 26 | 0 | 35.6% | 20.59 | 0 | 54.2% / 100.0% | 0, 54.2% / 100.0% |
| b1 | depolarizing | 9.0% | Tuned BP | spa-d.2 | 73 | 43 | 0 | 58.9% | 20.88 | 0 | 89.6% / 100.0% | 0, 89.6% / 100.0% |
| b1 | depolarizing | 9.0% | Q-BP | spa | 73 | 40 | 0 | 54.8% | 20.11 | 0 | 83.3% / 100.0% | 0, 83.3% / 100.0% |
| b1 | depolarizing | 9.0% | Tuned Q-BP | ms-d.3 | 73 | 48 | 0 | 65.8% | 20.22 | 0 | 100.0% / 100.0% | — |
| b1 | depolarizing | 15.0% | BP | spa | 73 | 29 | 0 | 39.7% | 21.37 | 0 | 60.4% / 100.0% | 0, 60.4% / 100.0% |
| b1 | depolarizing | 15.0% | Tuned BP | spa | 73 | 29 | 0 | 39.7% | 21.37 | 0 | 60.4% / 100.0% | 0, 60.4% / 100.0% |
| b1 | depolarizing | 15.0% | Q-BP | spa | 73 | 39 | 0 | 53.4% | 20.01 | 0 | 81.2% / 100.0% | 0, 81.2% / 100.0% |
| b1 | depolarizing | 15.0% | Tuned Q-BP | spa-d.2 | 73 | 41 | 0 | 56.2% | 19.96 | 0 | 85.4% / 100.0% | empty set, — / 0.0% |
| b1 | x_bsc | 2.0% | BP | spa | 73 | 33 | 0 | 45.2% | 19.45 | 0 | 68.8% / 100.0% | 0, 68.8% / 100.0% |
| b1 | x_bsc | 2.0% | Tuned BP | spa-d.5 | 73 | 32 | 0 | 43.8% | 17.92 | 0 | 66.7% / 100.0% | — |
| b1 | x_bsc | 2.0% | Q-BP | spa | 73 | 33 | 0 | 45.2% | 19.45 | 0 | 68.8% / 100.0% | 0, 68.8% / 100.0% |
| b1 | x_bsc | 2.0% | Tuned Q-BP | spa-d.5 | 73 | 32 | 0 | 43.8% | 17.92 | 0 | 66.7% / 100.0% | — |
| b1 | x_bsc | 6.0% | BP | spa | 73 | 27 | 0 | 37.0% | 19.45 | 0 | 56.2% / 100.0% | 0, 56.2% / 100.0% |
| b1 | x_bsc | 6.0% | Tuned BP | spa-d.2 | 73 | 38 | 0 | 52.1% | 18.73 | 0 | 79.2% / 100.0% | 0, 79.2% / 100.0% |
| b1 | x_bsc | 6.0% | Q-BP | spa | 73 | 27 | 0 | 37.0% | 19.45 | 0 | 56.2% / 100.0% | 0, 56.2% / 100.0% |
| b1 | x_bsc | 6.0% | Tuned Q-BP | spa-d.2 | 73 | 38 | 0 | 52.1% | 18.73 | 0 | 79.2% / 100.0% | 0, 79.2% / 100.0% |
| b1 | x_bsc | 10.0% | BP | spa | 73 | 38 | 0 | 52.1% | 20.03 | 0 | 79.2% / 100.0% | 0, 79.2% / 100.0% |
| b1 | x_bsc | 10.0% | Tuned BP | spa | 73 | 38 | 0 | 52.1% | 20.03 | 0 | 79.2% / 100.0% | 0, 79.2% / 100.0% |
| b1 | x_bsc | 10.0% | Q-BP | spa | 73 | 38 | 0 | 52.1% | 20.03 | 0 | 79.2% / 100.0% | 0, 79.2% / 100.0% |
| b1 | x_bsc | 10.0% | Tuned Q-BP | spa | 73 | 38 | 0 | 52.1% | 20.03 | 0 | 79.2% / 100.0% | 0, 79.2% / 100.0% |
| bb108 | depolarizing | 3.0% | BP | spa | 73 | 19 | 0 | 26.0% | 16.79 | 24 | 39.6% / 100.0% | 2, 26.4% / 100.0% |
| bb108 | depolarizing | 3.0% | Tuned BP | spa-d.2 | 73 | 2 | 0 | 2.7% | 15.75 | 24 | 4.2% / 100.0% | 3, 2.8% / 100.0% |
| bb108 | depolarizing | 3.0% | Q-BP | spa | 73 | 17 | 0 | 23.3% | 15.21 | 24 | 35.4% / 100.0% | 0, 35.4% / 100.0% |
| bb108 | depolarizing | 3.0% | Tuned Q-BP | spa-d.2 | 73 | 17 | 0 | 23.3% | 14.52 | 24 | 35.4% / 100.0% | — |
| bb108 | depolarizing | 9.0% | BP | spa | 73 | 22 | 0 | 30.1% | 16.49 | 24 | 45.8% / 100.0% | 2, 30.6% / 100.0% |
| bb108 | depolarizing | 9.0% | Tuned BP | ms-d.3 | 73 | 40 | 0 | 54.8% | 19.18 | 24 | 83.3% / 100.0% | 2, 55.6% / 100.0% |
| bb108 | depolarizing | 9.0% | Q-BP | spa | 73 | 24 | 0 | 32.9% | 16.70 | 24 | 50.0% / 100.0% | 1, 50.0% / 100.0% |
| bb108 | depolarizing | 9.0% | Tuned Q-BP | ms-d.3 | 73 | 30 | 0 | 41.1% | 16.58 | 24 | 62.5% / 100.0% | 1, 62.5% / 100.0% |
| bb108 | depolarizing | 15.0% | BP | spa | 73 | 26 | 0 | 35.6% | 17.51 | 24 | 54.2% / 100.0% | 1, 54.2% / 100.0% |
| bb108 | depolarizing | 15.0% | Tuned BP | ms-d.3 | 73 | 40 | 0 | 54.8% | 18.63 | 24 | 83.3% / 100.0% | 1, 83.3% / 100.0% |
| bb108 | depolarizing | 15.0% | Q-BP | spa | 73 | 24 | 0 | 32.9% | 16.63 | 24 | 50.0% / 100.0% | 1, 50.0% / 100.0% |
| bb108 | depolarizing | 15.0% | Tuned Q-BP | ms-d.3 | 73 | 29 | 0 | 39.7% | 16.14 | 24 | 60.4% / 100.0% | 1, 60.4% / 100.0% |
| bb108 | x_bsc | 2.0% | BP | spa | 73 | 19 | 0 | 26.0% | 15.38 | 24 | 39.6% / 100.0% | 0, 39.6% / 100.0% |
| bb108 | x_bsc | 2.0% | Tuned BP | spa-d.2 | 73 | 0 | 0 | 0.0% | 12.92 | 24 | 0.0% / — | — |
| bb108 | x_bsc | 2.0% | Q-BP | spa | 73 | 19 | 0 | 26.0% | 15.38 | 24 | 39.6% / 100.0% | 0, 39.6% / 100.0% |
| bb108 | x_bsc | 2.0% | Tuned Q-BP | spa-d.2 | 73 | 0 | 0 | 0.0% | 12.92 | 24 | 0.0% / — | — |
| bb108 | x_bsc | 6.0% | BP | spa | 73 | 18 | 0 | 24.7% | 14.70 | 24 | 37.5% / 100.0% | 0, 37.5% / 100.0% |
| bb108 | x_bsc | 6.0% | Tuned BP | spa-d.2 | 73 | 11 | 0 | 15.1% | 14.34 | 24 | 22.9% / 100.0% | 0, 22.9% / 100.0% |
| bb108 | x_bsc | 6.0% | Q-BP | spa | 73 | 18 | 0 | 24.7% | 14.70 | 24 | 37.5% / 100.0% | 0, 37.5% / 100.0% |
| bb108 | x_bsc | 6.0% | Tuned Q-BP | spa-d.2 | 73 | 11 | 0 | 15.1% | 14.34 | 24 | 22.9% / 100.0% | 0, 22.9% / 100.0% |
| bb108 | x_bsc | 10.0% | BP | spa | 73 | 31 | 0 | 42.5% | 16.25 | 24 | 64.6% / 100.0% | 0, 64.6% / 100.0% |
| bb108 | x_bsc | 10.0% | Tuned BP | ms-d.3 | 73 | 34 | 0 | 46.6% | 16.36 | 24 | 70.8% / 100.0% | 0, 70.8% / 100.0% |
| bb108 | x_bsc | 10.0% | Q-BP | spa | 73 | 31 | 0 | 42.5% | 16.25 | 24 | 64.6% / 100.0% | 0, 64.6% / 100.0% |
| bb108 | x_bsc | 10.0% | Tuned Q-BP | ms-d.3 | 73 | 34 | 0 | 46.6% | 16.36 | 24 | 70.8% / 100.0% | 0, 70.8% / 100.0% |
| bb72 | depolarizing | 3.0% | BP | spa | 73 | 37 | 0 | 50.7% | 18.11 | 24 | 77.1% / 100.0% | 3, 51.4% / 100.0% |
| bb72 | depolarizing | 3.0% | Tuned BP | spa-d.5 | 73 | 31 | 0 | 42.5% | 16.18 | 24 | 64.6% / 100.0% | 3, 43.1% / 100.0% |
| bb72 | depolarizing | 3.0% | Q-BP | spa | 73 | 39 | 1 | 54.8% | 17.56 | 24 | 83.3% / 100.0% | 3, 55.6% / 100.0% |
| bb72 | depolarizing | 3.0% | Tuned Q-BP | spa-d.2 | 73 | 27 | 0 | 37.0% | 14.47 | 24 | 56.2% / 100.0% | 3, 37.5% / 100.0% |
| bb72 | depolarizing | 9.0% | BP | spa | 73 | 38 | 1 | 53.4% | 18.18 | 24 | 81.2% / 100.0% | 2, 54.2% / 100.0% |
| bb72 | depolarizing | 9.0% | Tuned BP | spa-d.5 | 73 | 30 | 1 | 42.5% | 16.26 | 24 | 64.6% / 100.0% | 2, 43.1% / 100.0% |
| bb72 | depolarizing | 9.0% | Q-BP | spa | 73 | 36 | 0 | 49.3% | 17.45 | 24 | 75.0% / 100.0% | 2, 50.0% / 100.0% |
| bb72 | depolarizing | 9.0% | Tuned Q-BP | spa-d.2 | 73 | 24 | 0 | 32.9% | 14.37 | 24 | 50.0% / 100.0% | 2, 33.3% / 100.0% |
| bb72 | depolarizing | 15.0% | BP | spa | 73 | 40 | 0 | 54.8% | 19.41 | 24 | 83.3% / 100.0% | 1, 83.3% / 100.0% |
| bb72 | depolarizing | 15.0% | Tuned BP | ms-d.3 | 73 | 42 | 0 | 57.5% | 19.29 | 24 | 87.5% / 100.0% | 1, 87.5% / 100.0% |
| bb72 | depolarizing | 15.0% | Q-BP | spa | 73 | 31 | 0 | 42.5% | 16.53 | 24 | 64.6% / 100.0% | 1, 64.6% / 100.0% |
| bb72 | depolarizing | 15.0% | Tuned Q-BP | ms-d.3 | 73 | 26 | 0 | 35.6% | 14.96 | 24 | 54.2% / 100.0% | 1, 54.2% / 100.0% |
| bb72 | x_bsc | 2.0% | BP | spa | 73 | 32 | 2 | 46.6% | 16.08 | 24 | 70.8% / 100.0% | 2, 47.2% / 100.0% |
| bb72 | x_bsc | 2.0% | Tuned BP | spa-d.2 | 73 | 25 | 2 | 37.0% | 14.47 | 24 | 56.2% / 100.0% | 2, 37.5% / 100.0% |
| bb72 | x_bsc | 2.0% | Q-BP | spa | 73 | 32 | 2 | 46.6% | 16.08 | 24 | 70.8% / 100.0% | 2, 47.2% / 100.0% |
| bb72 | x_bsc | 2.0% | Tuned Q-BP | spa-d.2 | 73 | 25 | 2 | 37.0% | 14.47 | 24 | 56.2% / 100.0% | 2, 37.5% / 100.0% |
| bb72 | x_bsc | 6.0% | BP | spa | 73 | 32 | 1 | 45.2% | 15.95 | 24 | 68.8% / 100.0% | 2, 45.8% / 100.0% |
| bb72 | x_bsc | 6.0% | Tuned BP | ms-d.3 | 73 | 34 | 1 | 47.9% | 16.14 | 24 | 72.9% / 100.0% | 2, 48.6% / 100.0% |
| bb72 | x_bsc | 6.0% | Q-BP | spa | 73 | 32 | 1 | 45.2% | 15.95 | 24 | 68.8% / 100.0% | 2, 45.8% / 100.0% |
| bb72 | x_bsc | 6.0% | Tuned Q-BP | ms-d.3 | 73 | 34 | 1 | 47.9% | 16.14 | 24 | 72.9% / 100.0% | 2, 48.6% / 100.0% |
| bb72 | x_bsc | 10.0% | BP | spa | 73 | 35 | 0 | 47.9% | 16.81 | 24 | 72.9% / 100.0% | 0, 72.9% / 100.0% |
| bb72 | x_bsc | 10.0% | Tuned BP | ms-d.3 | 73 | 38 | 0 | 52.1% | 16.95 | 24 | 79.2% / 100.0% | 0, 79.2% / 100.0% |
| bb72 | x_bsc | 10.0% | Q-BP | spa | 73 | 35 | 0 | 47.9% | 16.81 | 24 | 72.9% / 100.0% | 0, 72.9% / 100.0% |
| bb72 | x_bsc | 10.0% | Tuned Q-BP | ms-d.3 | 73 | 38 | 0 | 52.1% | 16.95 | 24 | 79.2% / 100.0% | 0, 79.2% / 100.0% |
| color | depolarizing | 3.0% | BP | spa | 73 | 0 | 47 | 64.4% | 2.55 | 73 | 100.0% / 70.2% | 2, 65.3% / 100.0% |
| color | depolarizing | 3.0% | Tuned BP | ms | 73 | 0 | 47 | 64.4% | 2.55 | 73 | 100.0% / 70.2% | 2, 65.3% / 100.0% |
| color | depolarizing | 3.0% | Q-BP | spa | 73 | 7 | 42 | 67.1% | 4.33 | 73 | 100.0% / 67.3% | 2, 68.1% / 100.0% |
| color | depolarizing | 3.0% | Tuned Q-BP | ms | 73 | 7 | 42 | 67.1% | 4.33 | 73 | 100.0% / 67.3% | 2, 68.1% / 100.0% |
| color | depolarizing | 9.0% | BP | spa | 73 | 0 | 45 | 61.6% | 2.62 | 73 | 100.0% / 84.4% | 1, 93.3% / 93.3% |
| color | depolarizing | 9.0% | Tuned BP | ms | 73 | 0 | 45 | 61.6% | 2.62 | 73 | 100.0% / 84.4% | 1, 93.3% / 93.3% |
| color | depolarizing | 9.0% | Q-BP | spa | 73 | 4 | 41 | 61.6% | 3.40 | 73 | 100.0% / 84.4% | 1, 100.0% / 100.0% |
| color | depolarizing | 9.0% | Tuned Q-BP | spa | 73 | 4 | 41 | 61.6% | 3.40 | 73 | 100.0% / 84.4% | 1, 100.0% / 100.0% |
| color | depolarizing | 15.0% | BP | spa | 73 | 0 | 44 | 60.3% | 2.60 | 73 | 100.0% / 77.3% | 1, 90.9% / 90.9% |
| color | depolarizing | 15.0% | Tuned BP | ms | 73 | 0 | 44 | 60.3% | 2.60 | 73 | 100.0% / 77.3% | 1, 90.9% / 90.9% |
| color | depolarizing | 15.0% | Q-BP | spa | 73 | 10 | 34 | 60.3% | 5.73 | 73 | 100.0% / 77.3% | 1, 100.0% / 100.0% |
| color | depolarizing | 15.0% | Tuned Q-BP | spa | 73 | 10 | 34 | 60.3% | 5.73 | 73 | 100.0% / 77.3% | 1, 100.0% / 100.0% |
| color | x_bsc | 2.0% | BP | spa | 73 | 0 | 38 | 52.1% | 1.47 | 73 | 100.0% / 92.1% | 2, 52.8% / 100.0% |
| color | x_bsc | 2.0% | Tuned BP | ms | 73 | 0 | 38 | 52.1% | 1.47 | 73 | 100.0% / 92.1% | 2, 52.8% / 100.0% |
| color | x_bsc | 2.0% | Q-BP | spa | 73 | 0 | 38 | 52.1% | 1.47 | 73 | 100.0% / 92.1% | 2, 52.8% / 100.0% |
| color | x_bsc | 2.0% | Tuned Q-BP | ms | 73 | 0 | 38 | 52.1% | 1.47 | 73 | 100.0% / 92.1% | 2, 52.8% / 100.0% |
| color | x_bsc | 6.0% | BP | spa | 73 | 0 | 33 | 45.2% | 1.53 | 73 | 100.0% / 87.9% | 2, 45.8% / 100.0% |
| color | x_bsc | 6.0% | Tuned BP | ms | 73 | 0 | 33 | 45.2% | 1.53 | 73 | 100.0% / 87.9% | 2, 45.8% / 100.0% |
| color | x_bsc | 6.0% | Q-BP | spa | 73 | 0 | 33 | 45.2% | 1.53 | 73 | 100.0% / 87.9% | 2, 45.8% / 100.0% |
| color | x_bsc | 6.0% | Tuned Q-BP | ms | 73 | 0 | 33 | 45.2% | 1.53 | 73 | 100.0% / 87.9% | 2, 45.8% / 100.0% |
| color | x_bsc | 10.0% | BP | spa | 73 | 0 | 39 | 53.4% | 1.45 | 73 | 100.0% / 79.5% | 0, 100.0% / 79.5% |
| color | x_bsc | 10.0% | Tuned BP | ms | 73 | 0 | 39 | 53.4% | 1.45 | 73 | 100.0% / 79.5% | 0, 100.0% / 79.5% |
| color | x_bsc | 10.0% | Q-BP | spa | 73 | 0 | 39 | 53.4% | 1.45 | 73 | 100.0% / 79.5% | 0, 100.0% / 79.5% |
| color | x_bsc | 10.0% | Tuned Q-BP | ms | 73 | 0 | 39 | 53.4% | 1.45 | 73 | 100.0% / 79.5% | 0, 100.0% / 79.5% |
| gross | depolarizing | 3.0% | BP | spa | 73 | 39 | 0 | 53.4% | 19.33 | 24 | 81.2% / 100.0% | 2, 54.2% / 100.0% |
| gross | depolarizing | 3.0% | Tuned BP | spa-d.2 | 73 | 33 | 0 | 45.2% | 18.38 | 24 | 68.8% / 100.0% | 2, 45.8% / 100.0% |
| gross | depolarizing | 3.0% | Q-BP | spa | 73 | 30 | 0 | 41.1% | 16.47 | 24 | 62.5% / 100.0% | — |
| gross | depolarizing | 3.0% | Tuned Q-BP | spa-d.2 | 73 | 31 | 0 | 42.5% | 16.23 | 24 | 64.6% / 100.0% | — |
| gross | depolarizing | 9.0% | BP | spa | 73 | 26 | 0 | 35.6% | 18.37 | 24 | 54.2% / 100.0% | 1, 54.2% / 100.0% |
| gross | depolarizing | 9.0% | Tuned BP | spa-d.2 | 73 | 21 | 0 | 28.8% | 17.18 | 24 | 43.8% / 100.0% | 1, 43.8% / 100.0% |
| gross | depolarizing | 9.0% | Q-BP | spa | 73 | 25 | 0 | 34.2% | 16.66 | 24 | 52.1% / 100.0% | 1, 52.1% / 100.0% |
| gross | depolarizing | 9.0% | Tuned Q-BP | spa-d.2 | 73 | 22 | 0 | 30.1% | 15.33 | 24 | 45.8% / 100.0% | 1, 45.8% / 100.0% |
| gross | depolarizing | 15.0% | BP | spa | 73 | 32 | 0 | 43.8% | 19.56 | 24 | 66.7% / 100.0% | 1, 66.7% / 100.0% |
| gross | depolarizing | 15.0% | Tuned BP | ms-d.3 | 73 | 44 | 0 | 60.3% | 20.27 | 24 | 91.7% / 100.0% | 1, 91.7% / 100.0% |
| gross | depolarizing | 15.0% | Q-BP | spa | 73 | 37 | 0 | 50.7% | 18.90 | 24 | 77.1% / 100.0% | 0, 77.1% / 100.0% |
| gross | depolarizing | 15.0% | Tuned Q-BP | spa | 73 | 37 | 0 | 50.7% | 18.90 | 24 | 77.1% / 100.0% | 0, 77.1% / 100.0% |
| gross | x_bsc | 2.0% | BP | spa | 73 | 37 | 0 | 50.7% | 18.04 | 24 | 77.1% / 100.0% | 0, 77.1% / 100.0% |
| gross | x_bsc | 2.0% | Tuned BP | spa-d.5 | 73 | 8 | 0 | 11.0% | 12.03 | 24 | 16.7% / 100.0% | 0, 16.7% / 100.0% |
| gross | x_bsc | 2.0% | Q-BP | spa | 73 | 37 | 0 | 50.7% | 18.04 | 24 | 77.1% / 100.0% | 0, 77.1% / 100.0% |
| gross | x_bsc | 2.0% | Tuned Q-BP | spa-d.5 | 73 | 8 | 0 | 11.0% | 12.03 | 24 | 16.7% / 100.0% | 0, 16.7% / 100.0% |
| gross | x_bsc | 6.0% | BP | spa | 73 | 30 | 0 | 41.1% | 18.41 | 24 | 62.5% / 100.0% | 0, 62.5% / 100.0% |
| gross | x_bsc | 6.0% | Tuned BP | ms-d.3 | 73 | 44 | 0 | 60.3% | 19.62 | 24 | 91.7% / 100.0% | 0, 91.7% / 100.0% |
| gross | x_bsc | 6.0% | Q-BP | spa | 73 | 30 | 0 | 41.1% | 18.41 | 24 | 62.5% / 100.0% | 0, 62.5% / 100.0% |
| gross | x_bsc | 6.0% | Tuned Q-BP | ms-d.3 | 73 | 44 | 0 | 60.3% | 19.62 | 24 | 91.7% / 100.0% | 0, 91.7% / 100.0% |
| gross | x_bsc | 10.0% | BP | spa | 73 | 22 | 0 | 30.1% | 16.16 | 24 | 45.8% / 100.0% | 0, 45.8% / 100.0% |
| gross | x_bsc | 10.0% | Tuned BP | ms-d.3 | 73 | 42 | 0 | 57.5% | 18.82 | 24 | 87.5% / 100.0% | 0, 87.5% / 100.0% |
| gross | x_bsc | 10.0% | Q-BP | spa | 73 | 22 | 0 | 30.1% | 16.16 | 24 | 45.8% / 100.0% | 0, 45.8% / 100.0% |
| gross | x_bsc | 10.0% | Tuned Q-BP | ms-d.3 | 73 | 42 | 0 | 57.5% | 18.82 | 24 | 87.5% / 100.0% | 0, 87.5% / 100.0% |
| hgp225 | depolarizing | 3.0% | BP | spa | 73 | 31 | 6 | 50.7% | 17.01 | 0 | — / 0.0% | 4, 51.4% / 100.0% |
| hgp225 | depolarizing | 3.0% | Tuned BP | nms-a.75-d.3 | 73 | 32 | 4 | 49.3% | 16.33 | 0 | — / 0.0% | 4, 50.0% / 100.0% |
| hgp225 | depolarizing | 3.0% | Q-BP | spa | 73 | 28 | 9 | 50.7% | 14.05 | 0 | — / 0.0% | 4, 51.4% / 100.0% |
| hgp225 | depolarizing | 3.0% | Tuned Q-BP | nms-a.75-d.3 | 73 | 30 | 5 | 47.9% | 13.93 | 0 | — / 0.0% | 4, 48.6% / 100.0% |
| hgp225 | depolarizing | 9.0% | BP | spa | 73 | 27 | 2 | 39.7% | 14.18 | 0 | — / 0.0% | — |
| hgp225 | depolarizing | 9.0% | Tuned BP | ms-d.3 | 73 | 27 | 4 | 42.5% | 14.81 | 0 | — / 0.0% | 0, — / 0.0% |
| hgp225 | depolarizing | 9.0% | Q-BP | spa | 73 | 24 | 6 | 41.1% | 11.93 | 0 | — / 0.0% | 2, 47.9% / 76.7% |
| hgp225 | depolarizing | 9.0% | Tuned Q-BP | ms-d.3 | 73 | 25 | 6 | 42.5% | 11.96 | 0 | — / 0.0% | 2, 50.0% / 77.4% |
| hgp225 | depolarizing | 15.0% | BP | spa | 73 | 33 | 1 | 46.6% | 18.14 | 0 | — / 0.0% | — |
| hgp225 | depolarizing | 15.0% | Tuned BP | ms-d.3 | 73 | 32 | 4 | 49.3% | 18.03 | 0 | — / 0.0% | — |
| hgp225 | depolarizing | 15.0% | Q-BP | spa | 73 | 27 | 2 | 39.7% | 12.90 | 0 | — / 0.0% | 1, 41.7% / 69.0% |
| hgp225 | depolarizing | 15.0% | Tuned Q-BP | spa-d.2 | 73 | 27 | 2 | 39.7% | 12.78 | 0 | — / 0.0% | 2, 41.7% / 69.0% |
| hgp225 | x_bsc | 2.0% | BP | spa | 73 | 28 | 2 | 41.1% | 14.10 | 1 | 100.0% / 3.3% | 4, 41.7% / 100.0% |
| hgp225 | x_bsc | 2.0% | Tuned BP | nms-a.75-d.3 | 73 | 27 | 2 | 39.7% | 12.58 | 1 | 100.0% / 3.4% | 4, 40.3% / 100.0% |
| hgp225 | x_bsc | 2.0% | Q-BP | spa | 73 | 28 | 2 | 41.1% | 14.10 | 1 | 100.0% / 3.3% | 4, 41.7% / 100.0% |
| hgp225 | x_bsc | 2.0% | Tuned Q-BP | nms-a.75-d.3 | 73 | 27 | 2 | 39.7% | 12.58 | 1 | 100.0% / 3.4% | 4, 40.3% / 100.0% |
| hgp225 | x_bsc | 6.0% | BP | spa | 73 | 33 | 1 | 46.6% | 14.85 | 1 | 100.0% / 2.9% | 2, 56.2% / 79.4% |
| hgp225 | x_bsc | 6.0% | Tuned BP | nms-a.75-d.3 | 73 | 33 | 2 | 47.9% | 14.84 | 1 | 100.0% / 2.9% | 1, 58.3% / 80.0% |
| hgp225 | x_bsc | 6.0% | Q-BP | spa | 73 | 33 | 1 | 46.6% | 14.85 | 1 | 100.0% / 2.9% | 2, 56.2% / 79.4% |
| hgp225 | x_bsc | 6.0% | Tuned Q-BP | nms-a.75-d.3 | 73 | 33 | 2 | 47.9% | 14.84 | 1 | 100.0% / 2.9% | 1, 58.3% / 80.0% |
| hgp225 | x_bsc | 10.0% | BP | spa | 73 | 32 | 1 | 45.2% | 14.70 | 0 | — / 0.0% | 1, 52.1% / 75.8% |
| hgp225 | x_bsc | 10.0% | Tuned BP | ms-d.3 | 73 | 31 | 2 | 45.2% | 14.63 | 0 | — / 0.0% | 1, 50.0% / 72.7% |
| hgp225 | x_bsc | 10.0% | Q-BP | spa | 73 | 32 | 1 | 45.2% | 14.70 | 0 | — / 0.0% | 1, 52.1% / 75.8% |
| hgp225 | x_bsc | 10.0% | Tuned Q-BP | ms-d.3 | 73 | 31 | 2 | 45.2% | 14.63 | 0 | — / 0.0% | 1, 50.0% / 72.7% |
| lp-tanner | depolarizing | 3.0% | BP | spa | 73 | 35 | 0 | 47.9% | 19.58 | 0 | 72.9% / 100.0% | 2, 48.6% / 100.0% |
| lp-tanner | depolarizing | 3.0% | Tuned BP | nms-a.75-d.3 | 73 | 0 | 0 | 0.0% | 5.55 | 0 | 0.0% / — | — |
| lp-tanner | depolarizing | 3.0% | Q-BP | spa | 73 | 28 | 0 | 38.4% | 18.18 | 0 | 58.3% / 100.0% | — |
| lp-tanner | depolarizing | 3.0% | Tuned Q-BP | spa-d.2 | 73 | 0 | 0 | 0.0% | 4.32 | 0 | 0.0% / — | — |
| lp-tanner | depolarizing | 9.0% | BP | spa | 73 | 0 | 0 | 0.0% | 4.66 | 0 | 0.0% / — | 2, 0.0% / — |
| lp-tanner | depolarizing | 9.0% | Tuned BP | spa-d.2 | 73 | 0 | 0 | 0.0% | 6.04 | 0 | 0.0% / — | 2, 0.0% / — |
| lp-tanner | depolarizing | 9.0% | Q-BP | spa | 73 | 2 | 0 | 2.7% | 6.40 | 0 | 4.2% / 100.0% | 1, 4.2% / 100.0% |
| lp-tanner | depolarizing | 9.0% | Tuned Q-BP | spa-d.2 | 73 | 0 | 0 | 0.0% | 5.05 | 0 | 0.0% / — | 1, 0.0% / — |
| lp-tanner | depolarizing | 15.0% | BP | spa | 73 | 0 | 0 | 0.0% | 6.29 | 0 | 0.0% / — | — |
| lp-tanner | depolarizing | 15.0% | Tuned BP | ms | 73 | 57 | 0 | 78.1% | 24.77 | 0 | 100.0% / 84.2% | — |
| lp-tanner | depolarizing | 15.0% | Q-BP | spa | 73 | 27 | 0 | 37.0% | 18.56 | 0 | 56.2% / 100.0% | 0, 56.2% / 100.0% |
| lp-tanner | depolarizing | 15.0% | Tuned Q-BP | spa | 73 | 27 | 0 | 37.0% | 18.56 | 0 | 56.2% / 100.0% | 0, 56.2% / 100.0% |
| lp-tanner | x_bsc | 2.0% | BP | spa | 73 | 30 | 0 | 41.1% | 18.55 | 0 | 62.5% / 100.0% | 2, 41.7% / 100.0% |
| lp-tanner | x_bsc | 2.0% | Tuned BP | nms-a.75-d.3 | 73 | 0 | 0 | 0.0% | 4.59 | 0 | 0.0% / — | — |
| lp-tanner | x_bsc | 2.0% | Q-BP | spa | 73 | 30 | 0 | 41.1% | 18.55 | 0 | 62.5% / 100.0% | 2, 41.7% / 100.0% |
| lp-tanner | x_bsc | 2.0% | Tuned Q-BP | nms-a.75-d.3 | 73 | 0 | 0 | 0.0% | 4.59 | 0 | 0.0% / — | — |
| lp-tanner | x_bsc | 6.0% | BP | spa | 73 | 1 | 0 | 1.4% | 3.90 | 0 | 2.1% / 100.0% | 0, 2.1% / 100.0% |
| lp-tanner | x_bsc | 6.0% | Tuned BP | spa-d.2 | 73 | 0 | 0 | 0.0% | 4.92 | 0 | 0.0% / — | 0, 0.0% / — |
| lp-tanner | x_bsc | 6.0% | Q-BP | spa | 73 | 1 | 0 | 1.4% | 3.90 | 0 | 2.1% / 100.0% | 0, 2.1% / 100.0% |
| lp-tanner | x_bsc | 6.0% | Tuned Q-BP | spa-d.2 | 73 | 0 | 0 | 0.0% | 4.92 | 0 | 0.0% / — | 0, 0.0% / — |
| lp-tanner | x_bsc | 10.0% | BP | spa | 73 | 0 | 0 | 0.0% | 4.96 | 0 | 0.0% / — | — |
| lp-tanner | x_bsc | 10.0% | Tuned BP | ms | 73 | 55 | 0 | 75.3% | 23.21 | 0 | 97.9% / 85.5% | — |
| lp-tanner | x_bsc | 10.0% | Q-BP | spa | 73 | 0 | 0 | 0.0% | 4.96 | 0 | 0.0% / — | — |
| lp-tanner | x_bsc | 10.0% | Tuned Q-BP | ms | 73 | 54 | 0 | 74.0% | 22.64 | 0 | 95.8% / 85.2% | — |
| surface | depolarizing | 3.0% | BP | spa | 73 | 39 | 7 | 63.0% | 17.64 | 73 | 95.8% / 100.0% | 2, 63.9% / 100.0% |
| surface | depolarizing | 3.0% | Tuned BP | ms | 73 | 39 | 7 | 63.0% | 17.64 | 73 | 95.8% / 100.0% | 2, 63.9% / 100.0% |
| surface | depolarizing | 3.0% | Q-BP | spa | 73 | 42 | 4 | 63.0% | 17.86 | 73 | 95.8% / 100.0% | 2, 63.9% / 100.0% |
| surface | depolarizing | 3.0% | Tuned Q-BP | spa-d.2 | 73 | 36 | 4 | 54.8% | 16.07 | 73 | 83.3% / 100.0% | 2, 55.6% / 100.0% |
| surface | depolarizing | 9.0% | BP | spa | 73 | 41 | 7 | 65.8% | 18.40 | 73 | 100.0% / 100.0% | 1, 100.0% / 100.0% |
| surface | depolarizing | 9.0% | Tuned BP | ms | 73 | 41 | 7 | 65.8% | 18.40 | 73 | 100.0% / 100.0% | 1, 100.0% / 100.0% |
| surface | depolarizing | 9.0% | Q-BP | spa | 73 | 46 | 2 | 65.8% | 19.64 | 73 | 100.0% / 100.0% | 1, 100.0% / 100.0% |
| surface | depolarizing | 9.0% | Tuned Q-BP | ms-d.3 | 73 | 27 | 7 | 46.6% | 13.88 | 73 | 70.8% / 100.0% | 1, 70.8% / 100.0% |
| surface | depolarizing | 15.0% | BP | spa | 73 | 44 | 4 | 65.8% | 19.53 | 73 | 100.0% / 100.0% | 1, 100.0% / 100.0% |
| surface | depolarizing | 15.0% | Tuned BP | ms | 73 | 44 | 4 | 65.8% | 19.53 | 73 | 100.0% / 100.0% | 1, 100.0% / 100.0% |
| surface | depolarizing | 15.0% | Q-BP | spa | 73 | 45 | 2 | 64.4% | 19.36 | 73 | 97.9% / 100.0% | 1, 97.9% / 100.0% |
| surface | depolarizing | 15.0% | Tuned Q-BP | ms-d.3 | 73 | 30 | 4 | 46.6% | 14.88 | 73 | 70.8% / 100.0% | 1, 70.8% / 100.0% |
| surface | x_bsc | 2.0% | BP | spa | 73 | 34 | 10 | 60.3% | 14.70 | 73 | 91.7% / 100.0% | 0, 91.7% / 100.0% |
| surface | x_bsc | 2.0% | Tuned BP | ms | 73 | 34 | 10 | 60.3% | 14.70 | 73 | 91.7% / 100.0% | 0, 91.7% / 100.0% |
| surface | x_bsc | 2.0% | Q-BP | spa | 73 | 34 | 10 | 60.3% | 14.70 | 73 | 91.7% / 100.0% | 0, 91.7% / 100.0% |
| surface | x_bsc | 2.0% | Tuned Q-BP | ms | 73 | 34 | 10 | 60.3% | 14.70 | 73 | 91.7% / 100.0% | 0, 91.7% / 100.0% |
| surface | x_bsc | 6.0% | BP | spa | 73 | 36 | 10 | 63.0% | 15.49 | 73 | 95.8% / 100.0% | 0, 95.8% / 100.0% |
| surface | x_bsc | 6.0% | Tuned BP | ms | 73 | 36 | 10 | 63.0% | 15.49 | 73 | 95.8% / 100.0% | 0, 95.8% / 100.0% |
| surface | x_bsc | 6.0% | Q-BP | spa | 73 | 36 | 10 | 63.0% | 15.49 | 73 | 95.8% / 100.0% | 0, 95.8% / 100.0% |
| surface | x_bsc | 6.0% | Tuned Q-BP | ms | 73 | 36 | 10 | 63.0% | 15.49 | 73 | 95.8% / 100.0% | 0, 95.8% / 100.0% |
| surface | x_bsc | 10.0% | BP | spa | 73 | 39 | 7 | 63.0% | 16.60 | 73 | 95.8% / 100.0% | 0, 95.8% / 100.0% |
| surface | x_bsc | 10.0% | Tuned BP | spa-d.5 | 73 | 39 | 7 | 63.0% | 16.67 | 73 | 95.8% / 100.0% | 0, 95.8% / 100.0% |
| surface | x_bsc | 10.0% | Q-BP | spa | 73 | 39 | 7 | 63.0% | 16.60 | 73 | 95.8% / 100.0% | 0, 95.8% / 100.0% |
| surface | x_bsc | 10.0% | Tuned Q-BP | spa-d.5 | 73 | 39 | 7 | 63.0% | 16.67 | 73 | 95.8% / 100.0% | 0, 95.8% / 100.0% |

## Decoder path posteriors

Beam assignments and virtual aSCED parities condition the physical posterior on a *hypothetical* path. The decoder computes these hypotheses from the observed syndrome. Their selected path is therefore distinct from a new observation about the injected error. PriorTilt uses transient effective log odds to reweight the physical posterior into the decoder's tilted model. Comparisons respect the evidence scope recorded for each path and the underlying support used for normalization. On depolarizing data a CSS-sector tilt reweights the joint physical distribution using the indicated sector alone. This evaluates an explicit tilted distribution on the joint support, alongside the sector decoder's own marginal computation. The aSCED event conditions on the proposed virtual checks even if that path returns a candidate valid only for the original checks.

The path study covers **2,688 decoder-trials** across the supplied shards. The trials were sampled by gap and decoder outcome. Rates in the path table apply to that subset. Events within a traversal are dependent, and the path posterior table describes their observed changes. Exact-syndrome, exact-planted-class and candidate-list posterior normalizations have different supports.

Beam uses the same 10-sweep min-sum root as its unbranched control, then adds at most eight five-sweep branch units per sector at width two. aSCED compares unsplit BP4 with the same per-path profile and 20-sweep cap. Its four virtual paths consume extra aggregate work. PriorTilt compares a 30-sweep per-sector budget with and without prior offsets, using a 10-sweep root and up to four five-sweep rounds for the tilt. Actual effort can differ due to stopping. These controls test the interventions at the stated caps. The main BP/Q-BP table uses different kernels or work limits where the specifications differ.

| Code | Channel | p | Method | Subset | Gap and score | Trials | Eventful trials | Syndrome failures | Logical failures | Rescues / regressions vs plain method | Matched control | Matched trials | Rescues / regressions vs matched control |
| --- | --- | ---: | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| 4d-toric | depolarizing | 3.0% | asced | challenge_subset | positive_gap (candidate) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| 4d-toric | depolarizing | 3.0% | asced | challenge_subset | zero_gap (candidate) | 3 | 3 | 0 | 1 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 3 | 0 / 0 |
| 4d-toric | depolarizing | 3.0% | asced | challenge_subset | zero_gap (certified) | 2 | 2 | 0 | 0 | 2 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 2 / 0 |
| 4d-toric | depolarizing | 3.0% | asced | iid_subset | positive_gap (candidate) | 4 | 4 | 1 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| 4d-toric | depolarizing | 3.0% | asced | iid_subset | zero_gap (candidate) | 5 | 5 | 2 | 0 | 0 / 2 | unsplit BP4 (20 sweeps, same profile) | 5 | 0 / 0 |
| 4d-toric | depolarizing | 3.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| 4d-toric | depolarizing | 3.0% | beam | challenge_subset | zero_gap (candidate) | 3 | 2 | 0 | 1 | 1 / 1 | unbranched identical root (10 sweeps per sector) | 3 | 2 / 0 |
| 4d-toric | depolarizing | 3.0% | beam | challenge_subset | zero_gap (certified) | 2 | 2 | 0 | 0 | 2 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 2 / 0 |
| 4d-toric | depolarizing | 3.0% | beam | iid_subset | positive_gap (candidate) | 4 | 2 | 0 | 1 | 1 / 0 | unbranched identical root (10 sweeps per sector) | 4 | 1 / 0 |
| 4d-toric | depolarizing | 3.0% | beam | iid_subset | zero_gap (candidate) | 5 | 5 | 1 | 1 | 2 / 1 | unbranched identical root (10 sweeps per sector) | 5 | 3 / 0 |
| 4d-toric | depolarizing | 3.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| 4d-toric | depolarizing | 3.0% | priortilt | challenge_subset | zero_gap (candidate) | 3 | 2 | 2 | 1 | 0 / 2 | no prior offsets (30 sweeps per sector) | 3 | 0 / 1 |
| 4d-toric | depolarizing | 3.0% | priortilt | challenge_subset | zero_gap (certified) | 2 | 2 | 1 | 1 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| 4d-toric | depolarizing | 3.0% | priortilt | iid_subset | positive_gap (candidate) | 4 | 2 | 2 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| 4d-toric | depolarizing | 3.0% | priortilt | iid_subset | zero_gap (candidate) | 5 | 5 | 3 | 2 | 0 / 2 | no prior offsets (30 sweeps per sector) | 5 | 0 / 0 |
| 4d-toric | depolarizing | 9.0% | asced | challenge_subset | positive_gap (candidate) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| 4d-toric | depolarizing | 9.0% | asced | challenge_subset | zero_gap (candidate) | 3 | 3 | 0 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 3 | 1 / 0 |
| 4d-toric | depolarizing | 9.0% | asced | challenge_subset | zero_gap (certified) | 2 | 2 | 0 | 0 | 2 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 2 / 0 |
| 4d-toric | depolarizing | 9.0% | asced | iid_subset | positive_gap (candidate) | 4 | 4 | 0 | 1 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| 4d-toric | depolarizing | 9.0% | asced | iid_subset | zero_gap (candidate) | 5 | 5 | 0 | 1 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 5 | 1 / 0 |
| 4d-toric | depolarizing | 9.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| 4d-toric | depolarizing | 9.0% | beam | challenge_subset | zero_gap (candidate) | 3 | 2 | 2 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 3 | 0 / 0 |
| 4d-toric | depolarizing | 9.0% | beam | challenge_subset | zero_gap (certified) | 2 | 2 | 2 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| 4d-toric | depolarizing | 9.0% | beam | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| 4d-toric | depolarizing | 9.0% | beam | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 3 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| 4d-toric | depolarizing | 9.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| 4d-toric | depolarizing | 9.0% | priortilt | challenge_subset | zero_gap (candidate) | 3 | 2 | 2 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 3 | 0 / 0 |
| 4d-toric | depolarizing | 9.0% | priortilt | challenge_subset | zero_gap (certified) | 2 | 2 | 1 | 0 | 1 / 0 | no prior offsets (30 sweeps per sector) | 2 | 1 / 0 |
| 4d-toric | depolarizing | 9.0% | priortilt | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 4 | 0 / 1 |
| 4d-toric | depolarizing | 9.0% | priortilt | iid_subset | zero_gap (candidate) | 5 | 5 | 2 | 3 | 0 / 3 | no prior offsets (30 sweeps per sector) | 5 | 0 / 0 |
| 4d-toric | depolarizing | 15.0% | asced | challenge_subset | positive_gap (candidate) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| 4d-toric | depolarizing | 15.0% | asced | challenge_subset | zero_gap (candidate) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| 4d-toric | depolarizing | 15.0% | asced | challenge_subset | zero_gap (certified) | 3 | 3 | 0 | 0 | 3 / 0 | unsplit BP4 (20 sweeps, same profile) | 3 | 3 / 0 |
| 4d-toric | depolarizing | 15.0% | asced | iid_subset | positive_gap (candidate) | 4 | 4 | 0 | 1 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 1 / 0 |
| 4d-toric | depolarizing | 15.0% | asced | iid_subset | zero_gap (candidate) | 5 | 5 | 0 | 3 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 5 | 0 / 0 |
| 4d-toric | depolarizing | 15.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| 4d-toric | depolarizing | 15.0% | beam | challenge_subset | zero_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| 4d-toric | depolarizing | 15.0% | beam | challenge_subset | zero_gap (certified) | 3 | 3 | 3 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 3 | 0 / 0 |
| 4d-toric | depolarizing | 15.0% | beam | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| 4d-toric | depolarizing | 15.0% | beam | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| 4d-toric | depolarizing | 15.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| 4d-toric | depolarizing | 15.0% | priortilt | challenge_subset | zero_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| 4d-toric | depolarizing | 15.0% | priortilt | challenge_subset | zero_gap (certified) | 3 | 3 | 2 | 1 | 0 / 0 | no prior offsets (30 sweeps per sector) | 3 | 0 / 0 |
| 4d-toric | depolarizing | 15.0% | priortilt | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| 4d-toric | depolarizing | 15.0% | priortilt | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 5 | 0 / 0 |
| 4d-toric | x_bsc | 2.0% | asced | challenge_subset | positive_gap (candidate) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| 4d-toric | x_bsc | 2.0% | asced | challenge_subset | zero_gap (candidate) | 3 | 3 | 0 | 1 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 3 | 0 / 0 |
| 4d-toric | x_bsc | 2.0% | asced | challenge_subset | zero_gap (certified) | 2 | 2 | 0 | 0 | 2 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 2 / 0 |
| 4d-toric | x_bsc | 2.0% | asced | iid_subset | positive_gap (candidate) | 4 | 4 | 1 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 1 / 0 |
| 4d-toric | x_bsc | 2.0% | asced | iid_subset | zero_gap (candidate) | 3 | 3 | 0 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 3 | 1 / 0 |
| 4d-toric | x_bsc | 2.0% | asced | iid_subset | zero_gap (certified) | 2 | 2 | 1 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 1 / 0 |
| 4d-toric | x_bsc | 2.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| 4d-toric | x_bsc | 2.0% | beam | challenge_subset | zero_gap (candidate) | 3 | 2 | 2 | 0 | 0 / 1 | unbranched identical root (10 sweeps per sector) | 3 | 0 / 0 |
| 4d-toric | x_bsc | 2.0% | beam | challenge_subset | zero_gap (certified) | 2 | 2 | 0 | 0 | 2 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 2 / 0 |
| 4d-toric | x_bsc | 2.0% | beam | iid_subset | positive_gap (candidate) | 4 | 2 | 0 | 0 | 2 / 0 | unbranched identical root (10 sweeps per sector) | 4 | 2 / 0 |
| 4d-toric | x_bsc | 2.0% | beam | iid_subset | zero_gap (candidate) | 3 | 1 | 0 | 0 | 1 / 0 | unbranched identical root (10 sweeps per sector) | 3 | 1 / 0 |
| 4d-toric | x_bsc | 2.0% | beam | iid_subset | zero_gap (certified) | 2 | 2 | 0 | 0 | 2 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 2 / 0 |
| 4d-toric | x_bsc | 2.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| 4d-toric | x_bsc | 2.0% | priortilt | challenge_subset | zero_gap (candidate) | 3 | 1 | 1 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 3 | 0 / 0 |
| 4d-toric | x_bsc | 2.0% | priortilt | challenge_subset | zero_gap (certified) | 2 | 2 | 1 | 0 | 1 / 0 | no prior offsets (30 sweeps per sector) | 2 | 1 / 0 |
| 4d-toric | x_bsc | 2.0% | priortilt | iid_subset | positive_gap (candidate) | 4 | 2 | 1 | 1 | 0 / 0 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| 4d-toric | x_bsc | 2.0% | priortilt | iid_subset | zero_gap (candidate) | 3 | 1 | 1 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 3 | 0 / 0 |
| 4d-toric | x_bsc | 2.0% | priortilt | iid_subset | zero_gap (certified) | 2 | 2 | 2 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| 4d-toric | x_bsc | 6.0% | asced | challenge_subset | positive_gap (candidate) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| 4d-toric | x_bsc | 6.0% | asced | challenge_subset | zero_gap (candidate) | 3 | 3 | 0 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 3 | 1 / 0 |
| 4d-toric | x_bsc | 6.0% | asced | challenge_subset | zero_gap (certified) | 2 | 2 | 0 | 0 | 2 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 2 / 0 |
| 4d-toric | x_bsc | 6.0% | asced | iid_subset | positive_gap (candidate) | 4 | 4 | 1 | 1 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| 4d-toric | x_bsc | 6.0% | asced | iid_subset | zero_gap (candidate) | 5 | 5 | 2 | 1 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 5 | 0 / 0 |
| 4d-toric | x_bsc | 6.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| 4d-toric | x_bsc | 6.0% | beam | challenge_subset | zero_gap (candidate) | 3 | 2 | 2 | 0 | 0 / 1 | unbranched identical root (10 sweeps per sector) | 3 | 0 / 0 |
| 4d-toric | x_bsc | 6.0% | beam | challenge_subset | zero_gap (certified) | 2 | 2 | 2 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| 4d-toric | x_bsc | 6.0% | beam | iid_subset | positive_gap (candidate) | 4 | 3 | 3 | 0 | 0 / 1 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| 4d-toric | x_bsc | 6.0% | beam | iid_subset | zero_gap (candidate) | 5 | 5 | 4 | 0 | 0 / 1 | unbranched identical root (10 sweeps per sector) | 5 | 1 / 0 |
| 4d-toric | x_bsc | 6.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| 4d-toric | x_bsc | 6.0% | priortilt | challenge_subset | zero_gap (candidate) | 3 | 2 | 1 | 0 | 1 / 1 | no prior offsets (30 sweeps per sector) | 3 | 1 / 0 |
| 4d-toric | x_bsc | 6.0% | priortilt | challenge_subset | zero_gap (certified) | 2 | 2 | 1 | 1 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| 4d-toric | x_bsc | 6.0% | priortilt | iid_subset | positive_gap (candidate) | 4 | 3 | 0 | 1 | 1 / 0 | no prior offsets (30 sweeps per sector) | 4 | 2 / 0 |
| 4d-toric | x_bsc | 6.0% | priortilt | iid_subset | zero_gap (candidate) | 5 | 5 | 2 | 1 | 0 / 0 | no prior offsets (30 sweeps per sector) | 5 | 1 / 0 |
| 4d-toric | x_bsc | 10.0% | asced | challenge_subset | positive_gap (candidate) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| 4d-toric | x_bsc | 10.0% | asced | challenge_subset | zero_gap (candidate) | 3 | 3 | 0 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 3 | 1 / 0 |
| 4d-toric | x_bsc | 10.0% | asced | challenge_subset | zero_gap (certified) | 2 | 2 | 0 | 0 | 2 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 2 / 0 |
| 4d-toric | x_bsc | 10.0% | asced | iid_subset | positive_gap (candidate) | 4 | 4 | 1 | 1 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| 4d-toric | x_bsc | 10.0% | asced | iid_subset | zero_gap (candidate) | 5 | 5 | 0 | 2 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 5 | 0 / 0 |
| 4d-toric | x_bsc | 10.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| 4d-toric | x_bsc | 10.0% | beam | challenge_subset | zero_gap (candidate) | 3 | 2 | 2 | 0 | 0 / 1 | unbranched identical root (10 sweeps per sector) | 3 | 0 / 0 |
| 4d-toric | x_bsc | 10.0% | beam | challenge_subset | zero_gap (certified) | 2 | 2 | 2 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| 4d-toric | x_bsc | 10.0% | beam | iid_subset | positive_gap (candidate) | 4 | 4 | 3 | 0 | 0 / 1 | unbranched identical root (10 sweeps per sector) | 4 | 1 / 0 |
| 4d-toric | x_bsc | 10.0% | beam | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| 4d-toric | x_bsc | 10.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| 4d-toric | x_bsc | 10.0% | priortilt | challenge_subset | zero_gap (candidate) | 3 | 2 | 2 | 0 | 0 / 1 | no prior offsets (30 sweeps per sector) | 3 | 0 / 0 |
| 4d-toric | x_bsc | 10.0% | priortilt | challenge_subset | zero_gap (certified) | 2 | 2 | 1 | 0 | 1 / 0 | no prior offsets (30 sweeps per sector) | 2 | 1 / 0 |
| 4d-toric | x_bsc | 10.0% | priortilt | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 4 | 0 / 1 |
| 4d-toric | x_bsc | 10.0% | priortilt | iid_subset | zero_gap (candidate) | 5 | 5 | 2 | 2 | 0 / 1 | no prior offsets (30 sweeps per sector) | 5 | 1 / 0 |
| a5 | depolarizing | 3.0% | asced | challenge_subset | positive_gap (candidate) | 3 | 3 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 3 | 0 / 0 |
| a5 | depolarizing | 3.0% | asced | challenge_subset | zero_gap (candidate) | 7 | 7 | 2 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 7 | 2 / 1 |
| a5 | depolarizing | 3.0% | asced | iid_subset | positive_gap (candidate) | 6 | 6 | 0 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 6 | 1 / 0 |
| a5 | depolarizing | 3.0% | beam | challenge_subset | positive_gap (candidate) | 3 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 3 | 0 / 0 |
| a5 | depolarizing | 3.0% | beam | challenge_subset | zero_gap (candidate) | 7 | 7 | 0 | 0 | 3 / 0 | unbranched identical root (10 sweeps per sector) | 7 | 7 / 0 |
| a5 | depolarizing | 3.0% | beam | iid_subset | positive_gap (candidate) | 6 | 3 | 3 | 0 | 0 / 1 | unbranched identical root (10 sweeps per sector) | 6 | 0 / 0 |
| a5 | depolarizing | 3.0% | priortilt | challenge_subset | positive_gap (candidate) | 3 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 3 | 0 / 0 |
| a5 | depolarizing | 3.0% | priortilt | challenge_subset | zero_gap (candidate) | 7 | 7 | 3 | 0 | 2 / 2 | no prior offsets (30 sweeps per sector) | 7 | 4 / 0 |
| a5 | depolarizing | 3.0% | priortilt | iid_subset | positive_gap (candidate) | 6 | 3 | 3 | 0 | 0 / 1 | no prior offsets (30 sweeps per sector) | 6 | 0 / 0 |
| a5 | depolarizing | 9.0% | asced | challenge_subset | positive_gap (candidate) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| a5 | depolarizing | 9.0% | asced | challenge_subset | zero_gap (candidate) | 5 | 5 | 0 | 0 | 2 / 0 | unsplit BP4 (20 sweeps, same profile) | 5 | 2 / 0 |
| a5 | depolarizing | 9.0% | asced | iid_subset | positive_gap (candidate) | 4 | 4 | 1 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 1 |
| a5 | depolarizing | 9.0% | asced | iid_subset | zero_gap (candidate) | 5 | 5 | 1 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 5 | 0 / 0 |
| a5 | depolarizing | 9.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| a5 | depolarizing | 9.0% | beam | challenge_subset | zero_gap (candidate) | 5 | 5 | 1 | 0 | 2 / 1 | unbranched identical root (10 sweeps per sector) | 5 | 4 / 0 |
| a5 | depolarizing | 9.0% | beam | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| a5 | depolarizing | 9.0% | beam | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| a5 | depolarizing | 9.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| a5 | depolarizing | 9.0% | priortilt | challenge_subset | zero_gap (candidate) | 5 | 5 | 2 | 0 | 1 / 1 | no prior offsets (30 sweeps per sector) | 5 | 3 / 0 |
| a5 | depolarizing | 9.0% | priortilt | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| a5 | depolarizing | 9.0% | priortilt | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 5 | 0 / 0 |
| a5 | depolarizing | 15.0% | asced | challenge_subset | positive_gap (candidate) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| a5 | depolarizing | 15.0% | asced | challenge_subset | zero_gap (candidate) | 5 | 5 | 0 | 0 | 3 / 0 | unsplit BP4 (20 sweeps, same profile) | 5 | 0 / 0 |
| a5 | depolarizing | 15.0% | asced | iid_subset | positive_gap (candidate) | 4 | 4 | 2 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| a5 | depolarizing | 15.0% | asced | iid_subset | zero_gap (candidate) | 5 | 5 | 3 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 5 | 0 / 0 |
| a5 | depolarizing | 15.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| a5 | depolarizing | 15.0% | beam | challenge_subset | zero_gap (candidate) | 5 | 4 | 2 | 0 | 1 / 2 | unbranched identical root (10 sweeps per sector) | 5 | 2 / 0 |
| a5 | depolarizing | 15.0% | beam | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| a5 | depolarizing | 15.0% | beam | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| a5 | depolarizing | 15.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| a5 | depolarizing | 15.0% | priortilt | challenge_subset | zero_gap (candidate) | 5 | 4 | 0 | 0 | 1 / 0 | no prior offsets (30 sweeps per sector) | 5 | 4 / 0 |
| a5 | depolarizing | 15.0% | priortilt | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| a5 | depolarizing | 15.0% | priortilt | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 5 | 0 / 0 |
| a5 | x_bsc | 2.0% | asced | challenge_subset | positive_gap (candidate) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| a5 | x_bsc | 2.0% | asced | challenge_subset | zero_gap (candidate) | 6 | 6 | 1 | 0 | 2 / 0 | unsplit BP4 (20 sweeps, same profile) | 6 | 3 / 1 |
| a5 | x_bsc | 2.0% | asced | iid_subset | positive_gap (candidate) | 5 | 5 | 1 | 0 | 2 / 0 | unsplit BP4 (20 sweeps, same profile) | 5 | 0 / 0 |
| a5 | x_bsc | 2.0% | asced | iid_subset | zero_gap (candidate) | 3 | 3 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 3 | 0 / 0 |
| a5 | x_bsc | 2.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| a5 | x_bsc | 2.0% | beam | challenge_subset | zero_gap (candidate) | 6 | 5 | 0 | 0 | 3 / 0 | unbranched identical root (10 sweeps per sector) | 6 | 5 / 0 |
| a5 | x_bsc | 2.0% | beam | iid_subset | positive_gap (candidate) | 5 | 5 | 3 | 0 | 2 / 2 | unbranched identical root (10 sweeps per sector) | 5 | 2 / 0 |
| a5 | x_bsc | 2.0% | beam | iid_subset | zero_gap (candidate) | 3 | 3 | 2 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 3 | 1 / 0 |
| a5 | x_bsc | 2.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| a5 | x_bsc | 2.0% | priortilt | challenge_subset | zero_gap (candidate) | 6 | 5 | 1 | 0 | 2 / 0 | no prior offsets (30 sweeps per sector) | 6 | 2 / 0 |
| a5 | x_bsc | 2.0% | priortilt | iid_subset | positive_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 5 | 0 / 0 |
| a5 | x_bsc | 2.0% | priortilt | iid_subset | zero_gap (candidate) | 3 | 3 | 3 | 0 | 0 / 3 | no prior offsets (30 sweeps per sector) | 3 | 0 / 0 |
| a5 | x_bsc | 6.0% | asced | challenge_subset | positive_gap (candidate) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| a5 | x_bsc | 6.0% | asced | challenge_subset | zero_gap (candidate) | 5 | 5 | 0 | 0 | 3 / 0 | unsplit BP4 (20 sweeps, same profile) | 5 | 4 / 0 |
| a5 | x_bsc | 6.0% | asced | iid_subset | positive_gap (candidate) | 4 | 4 | 2 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| a5 | x_bsc | 6.0% | asced | iid_subset | zero_gap (candidate) | 5 | 5 | 3 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 5 | 0 / 0 |
| a5 | x_bsc | 6.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| a5 | x_bsc | 6.0% | beam | challenge_subset | zero_gap (candidate) | 5 | 5 | 2 | 0 | 1 / 0 | unbranched identical root (10 sweeps per sector) | 5 | 3 / 0 |
| a5 | x_bsc | 6.0% | beam | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| a5 | x_bsc | 6.0% | beam | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| a5 | x_bsc | 6.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| a5 | x_bsc | 6.0% | priortilt | challenge_subset | zero_gap (candidate) | 5 | 5 | 3 | 0 | 2 / 2 | no prior offsets (30 sweeps per sector) | 5 | 2 / 0 |
| a5 | x_bsc | 6.0% | priortilt | iid_subset | positive_gap (candidate) | 4 | 4 | 3 | 0 | 0 / 1 | no prior offsets (30 sweeps per sector) | 4 | 1 / 0 |
| a5 | x_bsc | 6.0% | priortilt | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 5 | 0 / 0 |
| a5 | x_bsc | 10.0% | asced | challenge_subset | positive_gap (candidate) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| a5 | x_bsc | 10.0% | asced | challenge_subset | zero_gap (candidate) | 5 | 5 | 0 | 0 | 3 / 0 | unsplit BP4 (20 sweeps, same profile) | 5 | 1 / 0 |
| a5 | x_bsc | 10.0% | asced | iid_subset | positive_gap (candidate) | 4 | 4 | 2 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| a5 | x_bsc | 10.0% | asced | iid_subset | zero_gap (candidate) | 5 | 5 | 4 | 0 | 0 / 1 | unsplit BP4 (20 sweeps, same profile) | 5 | 0 / 1 |
| a5 | x_bsc | 10.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| a5 | x_bsc | 10.0% | beam | challenge_subset | zero_gap (candidate) | 5 | 5 | 2 | 0 | 2 / 1 | unbranched identical root (10 sweeps per sector) | 5 | 3 / 0 |
| a5 | x_bsc | 10.0% | beam | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| a5 | x_bsc | 10.0% | beam | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| a5 | x_bsc | 10.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| a5 | x_bsc | 10.0% | priortilt | challenge_subset | zero_gap (candidate) | 5 | 5 | 4 | 0 | 1 / 2 | no prior offsets (30 sweeps per sector) | 5 | 1 / 2 |
| a5 | x_bsc | 10.0% | priortilt | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| a5 | x_bsc | 10.0% | priortilt | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 5 | 0 / 0 |
| b1 | depolarizing | 3.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| b1 | depolarizing | 3.0% | beam | challenge_subset | zero_gap (candidate) | 4 | 4 | 0 | 0 | 2 / 0 | unbranched identical root (10 sweeps per sector) | 4 | 4 / 0 |
| b1 | depolarizing | 3.0% | beam | iid_subset | positive_gap (candidate) | 5 | 3 | 0 | 0 | 3 / 0 | unbranched identical root (10 sweeps per sector) | 5 | 3 / 0 |
| b1 | depolarizing | 3.0% | beam | iid_subset | zero_gap (candidate) | 5 | 5 | 1 | 0 | 1 / 0 | unbranched identical root (10 sweeps per sector) | 5 | 4 / 0 |
| b1 | depolarizing | 3.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| b1 | depolarizing | 3.0% | priortilt | challenge_subset | zero_gap (candidate) | 4 | 4 | 3 | 0 | 1 / 2 | no prior offsets (30 sweeps per sector) | 4 | 1 / 0 |
| b1 | depolarizing | 3.0% | priortilt | iid_subset | positive_gap (candidate) | 5 | 3 | 2 | 0 | 1 / 0 | no prior offsets (30 sweeps per sector) | 5 | 0 / 0 |
| b1 | depolarizing | 3.0% | priortilt | iid_subset | zero_gap (candidate) | 5 | 5 | 4 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 5 | 1 / 0 |
| b1 | depolarizing | 9.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| b1 | depolarizing | 9.0% | beam | challenge_subset | zero_gap (candidate) | 5 | 5 | 0 | 0 | 2 / 0 | unbranched identical root (10 sweeps per sector) | 5 | 5 / 0 |
| b1 | depolarizing | 9.0% | beam | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| b1 | depolarizing | 9.0% | beam | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 3 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| b1 | depolarizing | 9.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| b1 | depolarizing | 9.0% | priortilt | challenge_subset | zero_gap (candidate) | 5 | 5 | 3 | 0 | 0 / 1 | no prior offsets (30 sweeps per sector) | 5 | 2 / 0 |
| b1 | depolarizing | 9.0% | priortilt | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| b1 | depolarizing | 9.0% | priortilt | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 3 | no prior offsets (30 sweeps per sector) | 5 | 0 / 0 |
| b1 | depolarizing | 15.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| b1 | depolarizing | 15.0% | beam | challenge_subset | zero_gap (candidate) | 6 | 6 | 0 | 0 | 1 / 0 | unbranched identical root (10 sweeps per sector) | 6 | 6 / 0 |
| b1 | depolarizing | 15.0% | beam | iid_subset | positive_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| b1 | depolarizing | 15.0% | beam | iid_subset | zero_gap (candidate) | 3 | 3 | 3 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 3 | 0 / 0 |
| b1 | depolarizing | 15.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| b1 | depolarizing | 15.0% | priortilt | challenge_subset | zero_gap (candidate) | 6 | 6 | 4 | 0 | 0 / 3 | no prior offsets (30 sweeps per sector) | 6 | 2 / 0 |
| b1 | depolarizing | 15.0% | priortilt | iid_subset | positive_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 5 | 0 / 0 |
| b1 | depolarizing | 15.0% | priortilt | iid_subset | zero_gap (candidate) | 3 | 3 | 3 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 3 | 0 / 0 |
| b1 | x_bsc | 2.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| b1 | x_bsc | 2.0% | beam | challenge_subset | zero_gap (candidate) | 6 | 6 | 1 | 0 | 3 / 1 | unbranched identical root (10 sweeps per sector) | 6 | 5 / 0 |
| b1 | x_bsc | 2.0% | beam | iid_subset | positive_gap (candidate) | 2 | 1 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 1 / 0 |
| b1 | x_bsc | 2.0% | beam | iid_subset | zero_gap (candidate) | 6 | 5 | 1 | 0 | 2 / 0 | unbranched identical root (10 sweeps per sector) | 6 | 4 / 0 |
| b1 | x_bsc | 2.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| b1 | x_bsc | 2.0% | priortilt | challenge_subset | zero_gap (candidate) | 6 | 6 | 5 | 0 | 1 / 3 | no prior offsets (30 sweeps per sector) | 6 | 1 / 0 |
| b1 | x_bsc | 2.0% | priortilt | iid_subset | positive_gap (candidate) | 2 | 1 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| b1 | x_bsc | 2.0% | priortilt | iid_subset | zero_gap (candidate) | 6 | 5 | 5 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 6 | 0 / 0 |
| b1 | x_bsc | 6.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| b1 | x_bsc | 6.0% | beam | challenge_subset | zero_gap (candidate) | 5 | 5 | 1 | 0 | 2 / 0 | unbranched identical root (10 sweeps per sector) | 5 | 4 / 0 |
| b1 | x_bsc | 6.0% | beam | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| b1 | x_bsc | 6.0% | beam | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| b1 | x_bsc | 6.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| b1 | x_bsc | 6.0% | priortilt | challenge_subset | zero_gap (candidate) | 5 | 5 | 2 | 0 | 2 / 1 | no prior offsets (30 sweeps per sector) | 5 | 3 / 0 |
| b1 | x_bsc | 6.0% | priortilt | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| b1 | x_bsc | 6.0% | priortilt | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 5 | 0 / 0 |
| b1 | x_bsc | 10.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| b1 | x_bsc | 10.0% | beam | challenge_subset | zero_gap (candidate) | 5 | 5 | 0 | 0 | 3 / 0 | unbranched identical root (10 sweeps per sector) | 5 | 5 / 0 |
| b1 | x_bsc | 10.0% | beam | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| b1 | x_bsc | 10.0% | beam | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| b1 | x_bsc | 10.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| b1 | x_bsc | 10.0% | priortilt | challenge_subset | zero_gap (candidate) | 5 | 5 | 4 | 0 | 1 / 2 | no prior offsets (30 sweeps per sector) | 5 | 1 / 0 |
| b1 | x_bsc | 10.0% | priortilt | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| b1 | x_bsc | 10.0% | priortilt | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 5 | 0 / 0 |
| bb108 | depolarizing | 3.0% | asced | challenge_subset | positive_gap (candidate) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| bb108 | depolarizing | 3.0% | asced | challenge_subset | zero_gap (candidate) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| bb108 | depolarizing | 3.0% | asced | challenge_subset | zero_gap (certified) | 3 | 3 | 1 | 0 | 0 / 1 | unsplit BP4 (20 sweeps, same profile) | 3 | 2 / 1 |
| bb108 | depolarizing | 3.0% | asced | iid_subset | positive_gap (candidate) | 4 | 4 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| bb108 | depolarizing | 3.0% | asced | iid_subset | zero_gap (candidate) | 5 | 5 | 1 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 5 | 0 / 0 |
| bb108 | depolarizing | 3.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| bb108 | depolarizing | 3.0% | beam | challenge_subset | zero_gap (candidate) | 2 | 1 | 1 | 0 | 1 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| bb108 | depolarizing | 3.0% | beam | challenge_subset | zero_gap (certified) | 3 | 3 | 1 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 3 | 2 / 0 |
| bb108 | depolarizing | 3.0% | beam | iid_subset | positive_gap (candidate) | 4 | 2 | 2 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| bb108 | depolarizing | 3.0% | beam | iid_subset | zero_gap (candidate) | 5 | 5 | 4 | 0 | 1 / 2 | unbranched identical root (10 sweeps per sector) | 5 | 1 / 0 |
| bb108 | depolarizing | 3.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| bb108 | depolarizing | 3.0% | priortilt | challenge_subset | zero_gap (candidate) | 2 | 1 | 0 | 0 | 2 / 0 | no prior offsets (30 sweeps per sector) | 2 | 1 / 0 |
| bb108 | depolarizing | 3.0% | priortilt | challenge_subset | zero_gap (certified) | 3 | 3 | 2 | 0 | 1 / 2 | no prior offsets (30 sweeps per sector) | 3 | 1 / 0 |
| bb108 | depolarizing | 3.0% | priortilt | iid_subset | positive_gap (candidate) | 4 | 2 | 2 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| bb108 | depolarizing | 3.0% | priortilt | iid_subset | zero_gap (candidate) | 5 | 5 | 2 | 0 | 2 / 1 | no prior offsets (30 sweeps per sector) | 5 | 3 / 0 |
| bb108 | depolarizing | 9.0% | asced | challenge_subset | positive_gap (candidate) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| bb108 | depolarizing | 9.0% | asced | challenge_subset | zero_gap (candidate) | 1 | 1 | 1 | 0 | 0 / 1 | unsplit BP4 (20 sweeps, same profile) | 1 | 0 / 0 |
| bb108 | depolarizing | 9.0% | asced | challenge_subset | zero_gap (certified) | 4 | 4 | 1 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 3 / 1 |
| bb108 | depolarizing | 9.0% | asced | iid_subset | positive_gap (candidate) | 4 | 4 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| bb108 | depolarizing | 9.0% | asced | iid_subset | zero_gap (candidate) | 5 | 5 | 1 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 5 | 0 / 0 |
| bb108 | depolarizing | 9.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| bb108 | depolarizing | 9.0% | beam | challenge_subset | zero_gap (candidate) | 1 | 1 | 1 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 1 | 0 / 0 |
| bb108 | depolarizing | 9.0% | beam | challenge_subset | zero_gap (certified) | 4 | 4 | 4 | 0 | 0 / 3 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| bb108 | depolarizing | 9.0% | beam | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| bb108 | depolarizing | 9.0% | beam | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| bb108 | depolarizing | 9.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| bb108 | depolarizing | 9.0% | priortilt | challenge_subset | zero_gap (candidate) | 1 | 1 | 1 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 1 | 0 / 0 |
| bb108 | depolarizing | 9.0% | priortilt | challenge_subset | zero_gap (certified) | 4 | 4 | 0 | 0 | 1 / 0 | no prior offsets (30 sweeps per sector) | 4 | 4 / 0 |
| bb108 | depolarizing | 9.0% | priortilt | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| bb108 | depolarizing | 9.0% | priortilt | iid_subset | zero_gap (candidate) | 5 | 5 | 4 | 0 | 0 / 1 | no prior offsets (30 sweeps per sector) | 5 | 1 / 0 |
| bb108 | depolarizing | 15.0% | asced | challenge_subset | positive_gap (candidate) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| bb108 | depolarizing | 15.0% | asced | challenge_subset | zero_gap (candidate) | 3 | 3 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 3 | 0 / 0 |
| bb108 | depolarizing | 15.0% | asced | challenge_subset | zero_gap (certified) | 2 | 2 | 0 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 2 / 0 |
| bb108 | depolarizing | 15.0% | asced | iid_subset | positive_gap (candidate) | 4 | 4 | 2 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| bb108 | depolarizing | 15.0% | asced | iid_subset | zero_gap (candidate) | 5 | 5 | 2 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 5 | 1 / 0 |
| bb108 | depolarizing | 15.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| bb108 | depolarizing | 15.0% | beam | challenge_subset | zero_gap (candidate) | 3 | 3 | 2 | 0 | 0 / 1 | unbranched identical root (10 sweeps per sector) | 3 | 1 / 0 |
| bb108 | depolarizing | 15.0% | beam | challenge_subset | zero_gap (certified) | 2 | 2 | 2 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| bb108 | depolarizing | 15.0% | beam | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| bb108 | depolarizing | 15.0% | beam | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| bb108 | depolarizing | 15.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| bb108 | depolarizing | 15.0% | priortilt | challenge_subset | zero_gap (candidate) | 3 | 3 | 0 | 0 | 1 / 0 | no prior offsets (30 sweeps per sector) | 3 | 2 / 0 |
| bb108 | depolarizing | 15.0% | priortilt | challenge_subset | zero_gap (certified) | 2 | 2 | 0 | 0 | 2 / 0 | no prior offsets (30 sweeps per sector) | 2 | 2 / 0 |
| bb108 | depolarizing | 15.0% | priortilt | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| bb108 | depolarizing | 15.0% | priortilt | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 5 | 0 / 0 |
| bb108 | x_bsc | 2.0% | asced | challenge_subset | positive_gap (candidate) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| bb108 | x_bsc | 2.0% | asced | challenge_subset | zero_gap (candidate) | 2 | 2 | 1 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 1 / 1 |
| bb108 | x_bsc | 2.0% | asced | challenge_subset | zero_gap (certified) | 3 | 3 | 1 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 3 | 1 / 0 |
| bb108 | x_bsc | 2.0% | asced | iid_subset | positive_gap (candidate) | 4 | 4 | 1 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| bb108 | x_bsc | 2.0% | asced | iid_subset | zero_gap (candidate) | 4 | 4 | 1 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 1 / 1 |
| bb108 | x_bsc | 2.0% | asced | iid_subset | zero_gap (certified) | 1 | 1 | 0 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 1 | 0 / 0 |
| bb108 | x_bsc | 2.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| bb108 | x_bsc | 2.0% | beam | challenge_subset | zero_gap (candidate) | 2 | 2 | 2 | 0 | 0 / 1 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| bb108 | x_bsc | 2.0% | beam | challenge_subset | zero_gap (certified) | 3 | 3 | 0 | 0 | 2 / 0 | unbranched identical root (10 sweeps per sector) | 3 | 3 / 0 |
| bb108 | x_bsc | 2.0% | beam | iid_subset | positive_gap (candidate) | 4 | 2 | 2 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| bb108 | x_bsc | 2.0% | beam | iid_subset | zero_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| bb108 | x_bsc | 2.0% | beam | iid_subset | zero_gap (certified) | 1 | 1 | 1 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 1 | 0 / 0 |
| bb108 | x_bsc | 2.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| bb108 | x_bsc | 2.0% | priortilt | challenge_subset | zero_gap (candidate) | 2 | 2 | 0 | 0 | 1 / 0 | no prior offsets (30 sweeps per sector) | 2 | 2 / 0 |
| bb108 | x_bsc | 2.0% | priortilt | challenge_subset | zero_gap (certified) | 3 | 3 | 1 | 0 | 1 / 0 | no prior offsets (30 sweeps per sector) | 3 | 2 / 0 |
| bb108 | x_bsc | 2.0% | priortilt | iid_subset | positive_gap (candidate) | 4 | 2 | 1 | 0 | 1 / 0 | no prior offsets (30 sweeps per sector) | 4 | 1 / 0 |
| bb108 | x_bsc | 2.0% | priortilt | iid_subset | zero_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| bb108 | x_bsc | 2.0% | priortilt | iid_subset | zero_gap (certified) | 1 | 1 | 0 | 0 | 1 / 0 | no prior offsets (30 sweeps per sector) | 1 | 1 / 0 |
| bb108 | x_bsc | 6.0% | asced | challenge_subset | positive_gap (candidate) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| bb108 | x_bsc | 6.0% | asced | challenge_subset | zero_gap (candidate) | 2 | 2 | 0 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 1 / 0 |
| bb108 | x_bsc | 6.0% | asced | challenge_subset | zero_gap (certified) | 3 | 3 | 2 | 0 | 1 / 1 | unsplit BP4 (20 sweeps, same profile) | 3 | 1 / 0 |
| bb108 | x_bsc | 6.0% | asced | iid_subset | positive_gap (candidate) | 4 | 4 | 2 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| bb108 | x_bsc | 6.0% | asced | iid_subset | zero_gap (candidate) | 5 | 5 | 1 | 0 | 2 / 0 | unsplit BP4 (20 sweeps, same profile) | 5 | 0 / 0 |
| bb108 | x_bsc | 6.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| bb108 | x_bsc | 6.0% | beam | challenge_subset | zero_gap (candidate) | 2 | 2 | 2 | 0 | 0 / 1 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| bb108 | x_bsc | 6.0% | beam | challenge_subset | zero_gap (certified) | 3 | 3 | 3 | 0 | 0 / 1 | unbranched identical root (10 sweeps per sector) | 3 | 0 / 0 |
| bb108 | x_bsc | 6.0% | beam | iid_subset | positive_gap (candidate) | 4 | 3 | 3 | 0 | 0 / 1 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| bb108 | x_bsc | 6.0% | beam | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| bb108 | x_bsc | 6.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| bb108 | x_bsc | 6.0% | priortilt | challenge_subset | zero_gap (candidate) | 2 | 2 | 1 | 0 | 1 / 1 | no prior offsets (30 sweeps per sector) | 2 | 1 / 0 |
| bb108 | x_bsc | 6.0% | priortilt | challenge_subset | zero_gap (certified) | 3 | 3 | 2 | 0 | 1 / 1 | no prior offsets (30 sweeps per sector) | 3 | 1 / 0 |
| bb108 | x_bsc | 6.0% | priortilt | iid_subset | positive_gap (candidate) | 4 | 3 | 3 | 0 | 0 / 1 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| bb108 | x_bsc | 6.0% | priortilt | iid_subset | zero_gap (candidate) | 5 | 5 | 4 | 0 | 1 / 2 | no prior offsets (30 sweeps per sector) | 5 | 1 / 0 |
| bb108 | x_bsc | 10.0% | asced | challenge_subset | positive_gap (candidate) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| bb108 | x_bsc | 10.0% | asced | challenge_subset | zero_gap (candidate) | 2 | 2 | 0 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 1 / 0 |
| bb108 | x_bsc | 10.0% | asced | challenge_subset | zero_gap (certified) | 3 | 3 | 2 | 0 | 1 / 1 | unsplit BP4 (20 sweeps, same profile) | 3 | 1 / 0 |
| bb108 | x_bsc | 10.0% | asced | iid_subset | positive_gap (candidate) | 4 | 4 | 3 | 0 | 0 / 1 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| bb108 | x_bsc | 10.0% | asced | iid_subset | zero_gap (candidate) | 5 | 5 | 3 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 5 | 0 / 0 |
| bb108 | x_bsc | 10.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| bb108 | x_bsc | 10.0% | beam | challenge_subset | zero_gap (candidate) | 2 | 2 | 2 | 0 | 0 / 1 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| bb108 | x_bsc | 10.0% | beam | challenge_subset | zero_gap (certified) | 3 | 3 | 3 | 0 | 0 / 1 | unbranched identical root (10 sweeps per sector) | 3 | 0 / 0 |
| bb108 | x_bsc | 10.0% | beam | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| bb108 | x_bsc | 10.0% | beam | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| bb108 | x_bsc | 10.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| bb108 | x_bsc | 10.0% | priortilt | challenge_subset | zero_gap (candidate) | 2 | 2 | 0 | 0 | 1 / 0 | no prior offsets (30 sweeps per sector) | 2 | 2 / 0 |
| bb108 | x_bsc | 10.0% | priortilt | challenge_subset | zero_gap (certified) | 3 | 3 | 1 | 0 | 1 / 0 | no prior offsets (30 sweeps per sector) | 3 | 2 / 0 |
| bb108 | x_bsc | 10.0% | priortilt | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| bb108 | x_bsc | 10.0% | priortilt | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 5 | 0 / 0 |
| bb72 | depolarizing | 3.0% | asced | challenge_subset | positive_gap (candidate) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| bb72 | depolarizing | 3.0% | asced | challenge_subset | zero_gap (candidate) | 4 | 4 | 0 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 1 / 0 |
| bb72 | depolarizing | 3.0% | asced | challenge_subset | zero_gap (certified) | 2 | 2 | 1 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 1 / 0 |
| bb72 | depolarizing | 3.0% | asced | iid_subset | positive_gap (candidate) | 5 | 5 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 5 | 0 / 0 |
| bb72 | depolarizing | 3.0% | asced | iid_subset | zero_gap (candidate) | 2 | 2 | 0 | 1 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 1 |
| bb72 | depolarizing | 3.0% | asced | iid_subset | zero_gap (certified) | 1 | 1 | 1 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 1 | 0 / 0 |
| bb72 | depolarizing | 3.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| bb72 | depolarizing | 3.0% | beam | challenge_subset | zero_gap (candidate) | 4 | 3 | 3 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| bb72 | depolarizing | 3.0% | beam | challenge_subset | zero_gap (certified) | 2 | 2 | 2 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| bb72 | depolarizing | 3.0% | beam | iid_subset | positive_gap (candidate) | 5 | 3 | 2 | 1 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| bb72 | depolarizing | 3.0% | beam | iid_subset | zero_gap (candidate) | 2 | 2 | 2 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| bb72 | depolarizing | 3.0% | beam | iid_subset | zero_gap (certified) | 1 | 1 | 1 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 1 | 0 / 0 |
| bb72 | depolarizing | 3.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| bb72 | depolarizing | 3.0% | priortilt | challenge_subset | zero_gap (candidate) | 4 | 3 | 2 | 0 | 1 / 2 | no prior offsets (30 sweeps per sector) | 4 | 1 / 0 |
| bb72 | depolarizing | 3.0% | priortilt | challenge_subset | zero_gap (certified) | 2 | 2 | 1 | 0 | 1 / 0 | no prior offsets (30 sweeps per sector) | 2 | 1 / 0 |
| bb72 | depolarizing | 3.0% | priortilt | iid_subset | positive_gap (candidate) | 5 | 3 | 3 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 5 | 0 / 0 |
| bb72 | depolarizing | 3.0% | priortilt | iid_subset | zero_gap (candidate) | 2 | 2 | 2 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| bb72 | depolarizing | 3.0% | priortilt | iid_subset | zero_gap (certified) | 1 | 1 | 0 | 0 | 1 / 0 | no prior offsets (30 sweeps per sector) | 1 | 1 / 0 |
| bb72 | depolarizing | 9.0% | asced | challenge_subset | positive_gap (candidate) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| bb72 | depolarizing | 9.0% | asced | challenge_subset | zero_gap (candidate) | 3 | 3 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 3 | 0 / 0 |
| bb72 | depolarizing | 9.0% | asced | challenge_subset | zero_gap (certified) | 2 | 2 | 0 | 0 | 2 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 2 / 0 |
| bb72 | depolarizing | 9.0% | asced | iid_subset | positive_gap (candidate) | 4 | 4 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| bb72 | depolarizing | 9.0% | asced | iid_subset | zero_gap (candidate) | 5 | 5 | 0 | 2 | 0 / 1 | unsplit BP4 (20 sweeps, same profile) | 5 | 0 / 0 |
| bb72 | depolarizing | 9.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| bb72 | depolarizing | 9.0% | beam | challenge_subset | zero_gap (candidate) | 3 | 1 | 1 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 3 | 0 / 0 |
| bb72 | depolarizing | 9.0% | beam | challenge_subset | zero_gap (certified) | 2 | 2 | 2 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| bb72 | depolarizing | 9.0% | beam | iid_subset | positive_gap (candidate) | 4 | 2 | 2 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| bb72 | depolarizing | 9.0% | beam | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| bb72 | depolarizing | 9.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| bb72 | depolarizing | 9.0% | priortilt | challenge_subset | zero_gap (candidate) | 3 | 2 | 2 | 0 | 0 / 1 | no prior offsets (30 sweeps per sector) | 3 | 0 / 0 |
| bb72 | depolarizing | 9.0% | priortilt | challenge_subset | zero_gap (certified) | 2 | 2 | 0 | 1 | 1 / 0 | no prior offsets (30 sweeps per sector) | 2 | 1 / 0 |
| bb72 | depolarizing | 9.0% | priortilt | iid_subset | positive_gap (candidate) | 4 | 2 | 2 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| bb72 | depolarizing | 9.0% | priortilt | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 5 | 0 / 0 |
| bb72 | depolarizing | 15.0% | asced | challenge_subset | positive_gap (candidate) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| bb72 | depolarizing | 15.0% | asced | challenge_subset | zero_gap (candidate) | 3 | 3 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 3 | 0 / 0 |
| bb72 | depolarizing | 15.0% | asced | challenge_subset | zero_gap (certified) | 2 | 2 | 0 | 0 | 2 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 2 / 0 |
| bb72 | depolarizing | 15.0% | asced | iid_subset | positive_gap (candidate) | 4 | 4 | 0 | 2 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| bb72 | depolarizing | 15.0% | asced | iid_subset | zero_gap (candidate) | 5 | 5 | 3 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 5 | 0 / 0 |
| bb72 | depolarizing | 15.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| bb72 | depolarizing | 15.0% | beam | challenge_subset | zero_gap (candidate) | 3 | 3 | 2 | 0 | 1 / 2 | unbranched identical root (10 sweeps per sector) | 3 | 1 / 0 |
| bb72 | depolarizing | 15.0% | beam | challenge_subset | zero_gap (certified) | 2 | 2 | 2 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| bb72 | depolarizing | 15.0% | beam | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| bb72 | depolarizing | 15.0% | beam | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| bb72 | depolarizing | 15.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| bb72 | depolarizing | 15.0% | priortilt | challenge_subset | zero_gap (candidate) | 3 | 3 | 2 | 0 | 1 / 2 | no prior offsets (30 sweeps per sector) | 3 | 1 / 0 |
| bb72 | depolarizing | 15.0% | priortilt | challenge_subset | zero_gap (certified) | 2 | 2 | 0 | 0 | 2 / 0 | no prior offsets (30 sweeps per sector) | 2 | 2 / 0 |
| bb72 | depolarizing | 15.0% | priortilt | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| bb72 | depolarizing | 15.0% | priortilt | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 5 | 0 / 0 |
| bb72 | x_bsc | 2.0% | asced | challenge_subset | positive_gap (candidate) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| bb72 | x_bsc | 2.0% | asced | challenge_subset | zero_gap (candidate) | 3 | 3 | 0 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 3 | 1 / 0 |
| bb72 | x_bsc | 2.0% | asced | challenge_subset | zero_gap (certified) | 2 | 2 | 1 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 1 / 0 |
| bb72 | x_bsc | 2.0% | asced | iid_subset | positive_gap (candidate) | 4 | 4 | 0 | 2 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| bb72 | x_bsc | 2.0% | asced | iid_subset | zero_gap (candidate) | 4 | 4 | 0 | 0 | 2 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| bb72 | x_bsc | 2.0% | asced | iid_subset | zero_gap (certified) | 1 | 1 | 1 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 1 | 0 / 0 |
| bb72 | x_bsc | 2.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| bb72 | x_bsc | 2.0% | beam | challenge_subset | zero_gap (candidate) | 3 | 2 | 2 | 0 | 0 / 1 | unbranched identical root (10 sweeps per sector) | 3 | 0 / 0 |
| bb72 | x_bsc | 2.0% | beam | challenge_subset | zero_gap (certified) | 2 | 2 | 2 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| bb72 | x_bsc | 2.0% | beam | iid_subset | positive_gap (candidate) | 4 | 3 | 2 | 1 | 0 / 1 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| bb72 | x_bsc | 2.0% | beam | iid_subset | zero_gap (candidate) | 4 | 3 | 3 | 0 | 0 / 1 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| bb72 | x_bsc | 2.0% | beam | iid_subset | zero_gap (certified) | 1 | 1 | 1 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 1 | 0 / 0 |
| bb72 | x_bsc | 2.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| bb72 | x_bsc | 2.0% | priortilt | challenge_subset | zero_gap (candidate) | 3 | 3 | 2 | 1 | 0 / 2 | no prior offsets (30 sweeps per sector) | 3 | 0 / 0 |
| bb72 | x_bsc | 2.0% | priortilt | challenge_subset | zero_gap (certified) | 2 | 2 | 1 | 1 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| bb72 | x_bsc | 2.0% | priortilt | iid_subset | positive_gap (candidate) | 4 | 3 | 1 | 1 | 0 / 0 | no prior offsets (30 sweeps per sector) | 4 | 1 / 0 |
| bb72 | x_bsc | 2.0% | priortilt | iid_subset | zero_gap (candidate) | 4 | 3 | 1 | 0 | 2 / 1 | no prior offsets (30 sweeps per sector) | 4 | 2 / 0 |
| bb72 | x_bsc | 2.0% | priortilt | iid_subset | zero_gap (certified) | 1 | 1 | 0 | 0 | 1 / 0 | no prior offsets (30 sweeps per sector) | 1 | 1 / 0 |
| bb72 | x_bsc | 6.0% | asced | challenge_subset | positive_gap (candidate) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| bb72 | x_bsc | 6.0% | asced | challenge_subset | zero_gap (candidate) | 3 | 3 | 0 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 3 | 0 / 0 |
| bb72 | x_bsc | 6.0% | asced | challenge_subset | zero_gap (certified) | 2 | 2 | 1 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 1 / 0 |
| bb72 | x_bsc | 6.0% | asced | iid_subset | positive_gap (candidate) | 4 | 4 | 0 | 2 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| bb72 | x_bsc | 6.0% | asced | iid_subset | zero_gap (candidate) | 5 | 5 | 1 | 1 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 5 | 0 / 0 |
| bb72 | x_bsc | 6.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| bb72 | x_bsc | 6.0% | beam | challenge_subset | zero_gap (candidate) | 3 | 3 | 3 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 3 | 0 / 0 |
| bb72 | x_bsc | 6.0% | beam | challenge_subset | zero_gap (certified) | 2 | 2 | 2 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| bb72 | x_bsc | 6.0% | beam | iid_subset | positive_gap (candidate) | 4 | 2 | 2 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| bb72 | x_bsc | 6.0% | beam | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| bb72 | x_bsc | 6.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| bb72 | x_bsc | 6.0% | priortilt | challenge_subset | zero_gap (candidate) | 3 | 3 | 1 | 0 | 1 / 1 | no prior offsets (30 sweeps per sector) | 3 | 2 / 0 |
| bb72 | x_bsc | 6.0% | priortilt | challenge_subset | zero_gap (certified) | 2 | 2 | 0 | 0 | 2 / 0 | no prior offsets (30 sweeps per sector) | 2 | 2 / 0 |
| bb72 | x_bsc | 6.0% | priortilt | iid_subset | positive_gap (candidate) | 4 | 2 | 2 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| bb72 | x_bsc | 6.0% | priortilt | iid_subset | zero_gap (candidate) | 5 | 5 | 3 | 2 | 0 / 2 | no prior offsets (30 sweeps per sector) | 5 | 0 / 0 |
| bb72 | x_bsc | 10.0% | asced | challenge_subset | positive_gap (candidate) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| bb72 | x_bsc | 10.0% | asced | challenge_subset | zero_gap (candidate) | 3 | 3 | 0 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 3 | 1 / 0 |
| bb72 | x_bsc | 10.0% | asced | challenge_subset | zero_gap (certified) | 2 | 2 | 1 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 1 / 0 |
| bb72 | x_bsc | 10.0% | asced | iid_subset | positive_gap (candidate) | 4 | 4 | 0 | 2 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| bb72 | x_bsc | 10.0% | asced | iid_subset | zero_gap (candidate) | 5 | 5 | 3 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 5 | 1 / 0 |
| bb72 | x_bsc | 10.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| bb72 | x_bsc | 10.0% | beam | challenge_subset | zero_gap (candidate) | 3 | 3 | 3 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 3 | 0 / 0 |
| bb72 | x_bsc | 10.0% | beam | challenge_subset | zero_gap (certified) | 2 | 2 | 2 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| bb72 | x_bsc | 10.0% | beam | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| bb72 | x_bsc | 10.0% | beam | iid_subset | zero_gap (candidate) | 5 | 4 | 4 | 0 | 0 / 1 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| bb72 | x_bsc | 10.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| bb72 | x_bsc | 10.0% | priortilt | challenge_subset | zero_gap (candidate) | 3 | 3 | 1 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 3 | 2 / 0 |
| bb72 | x_bsc | 10.0% | priortilt | challenge_subset | zero_gap (certified) | 2 | 2 | 0 | 2 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| bb72 | x_bsc | 10.0% | priortilt | iid_subset | positive_gap (candidate) | 4 | 4 | 3 | 1 | 0 / 2 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| bb72 | x_bsc | 10.0% | priortilt | iid_subset | zero_gap (candidate) | 5 | 4 | 3 | 1 | 0 / 1 | no prior offsets (30 sweeps per sector) | 5 | 0 / 0 |
| color | depolarizing | 3.0% | asced | challenge_subset | positive_gap (certified) | 4 | 4 | 0 | 1 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 1 / 0 |
| color | depolarizing | 3.0% | asced | challenge_subset | zero_gap (certified) | 3 | 3 | 0 | 3 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 3 | 0 / 0 |
| color | depolarizing | 3.0% | asced | iid_subset | positive_gap (certified) | 4 | 4 | 2 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| color | depolarizing | 3.0% | asced | iid_subset | zero_gap (certified) | 5 | 5 | 0 | 3 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 5 | 0 / 0 |
| color | depolarizing | 3.0% | beam | challenge_subset | positive_gap (certified) | 4 | 0 | 0 | 2 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| color | depolarizing | 3.0% | beam | challenge_subset | zero_gap (certified) | 3 | 0 | 0 | 3 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 3 | 0 / 0 |
| color | depolarizing | 3.0% | beam | iid_subset | positive_gap (certified) | 4 | 0 | 0 | 1 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| color | depolarizing | 3.0% | beam | iid_subset | zero_gap (certified) | 5 | 0 | 0 | 3 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| color | depolarizing | 3.0% | priortilt | challenge_subset | positive_gap (certified) | 4 | 0 | 0 | 2 | 0 / 0 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| color | depolarizing | 3.0% | priortilt | challenge_subset | zero_gap (certified) | 3 | 0 | 0 | 3 | 0 / 0 | no prior offsets (30 sweeps per sector) | 3 | 0 / 0 |
| color | depolarizing | 3.0% | priortilt | iid_subset | positive_gap (certified) | 4 | 1 | 0 | 1 | 0 / 0 | no prior offsets (30 sweeps per sector) | 4 | 1 / 0 |
| color | depolarizing | 3.0% | priortilt | iid_subset | zero_gap (certified) | 5 | 2 | 0 | 5 | 0 / 2 | no prior offsets (30 sweeps per sector) | 5 | 0 / 0 |
| color | depolarizing | 9.0% | asced | challenge_subset | positive_gap (certified) | 4 | 4 | 0 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 1 / 0 |
| color | depolarizing | 9.0% | asced | challenge_subset | zero_gap (certified) | 3 | 3 | 0 | 3 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 3 | 0 / 0 |
| color | depolarizing | 9.0% | asced | iid_subset | positive_gap (certified) | 4 | 4 | 0 | 0 | 2 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 2 / 0 |
| color | depolarizing | 9.0% | asced | iid_subset | zero_gap (certified) | 5 | 5 | 0 | 5 | 0 / 2 | unsplit BP4 (20 sweeps, same profile) | 5 | 0 / 2 |
| color | depolarizing | 9.0% | beam | challenge_subset | positive_gap (certified) | 4 | 0 | 0 | 1 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| color | depolarizing | 9.0% | beam | challenge_subset | zero_gap (certified) | 3 | 0 | 0 | 3 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 3 | 0 / 0 |
| color | depolarizing | 9.0% | beam | iid_subset | positive_gap (certified) | 4 | 0 | 0 | 1 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| color | depolarizing | 9.0% | beam | iid_subset | zero_gap (certified) | 5 | 0 | 0 | 3 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| color | depolarizing | 9.0% | priortilt | challenge_subset | positive_gap (certified) | 4 | 1 | 0 | 1 | 0 / 0 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| color | depolarizing | 9.0% | priortilt | challenge_subset | zero_gap (certified) | 3 | 0 | 0 | 3 | 0 / 0 | no prior offsets (30 sweeps per sector) | 3 | 0 / 0 |
| color | depolarizing | 9.0% | priortilt | iid_subset | positive_gap (certified) | 4 | 1 | 0 | 1 | 0 / 0 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| color | depolarizing | 9.0% | priortilt | iid_subset | zero_gap (certified) | 5 | 3 | 0 | 4 | 0 / 1 | no prior offsets (30 sweeps per sector) | 5 | 1 / 0 |
| color | depolarizing | 15.0% | asced | challenge_subset | positive_gap (certified) | 4 | 4 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| color | depolarizing | 15.0% | asced | challenge_subset | zero_gap (certified) | 3 | 3 | 0 | 3 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 3 | 0 / 0 |
| color | depolarizing | 15.0% | asced | iid_subset | positive_gap (certified) | 4 | 4 | 0 | 1 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| color | depolarizing | 15.0% | asced | iid_subset | zero_gap (certified) | 5 | 5 | 0 | 5 | 0 / 2 | unsplit BP4 (20 sweeps, same profile) | 5 | 0 / 2 |
| color | depolarizing | 15.0% | beam | challenge_subset | positive_gap (certified) | 4 | 0 | 0 | 2 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| color | depolarizing | 15.0% | beam | challenge_subset | zero_gap (certified) | 3 | 0 | 0 | 3 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 3 | 0 / 0 |
| color | depolarizing | 15.0% | beam | iid_subset | positive_gap (certified) | 4 | 0 | 0 | 2 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| color | depolarizing | 15.0% | beam | iid_subset | zero_gap (certified) | 5 | 0 | 0 | 3 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| color | depolarizing | 15.0% | priortilt | challenge_subset | positive_gap (certified) | 4 | 2 | 0 | 2 | 0 / 0 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| color | depolarizing | 15.0% | priortilt | challenge_subset | zero_gap (certified) | 3 | 0 | 0 | 3 | 0 / 0 | no prior offsets (30 sweeps per sector) | 3 | 0 / 0 |
| color | depolarizing | 15.0% | priortilt | iid_subset | positive_gap (certified) | 4 | 1 | 0 | 2 | 0 / 0 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| color | depolarizing | 15.0% | priortilt | iid_subset | zero_gap (certified) | 5 | 2 | 0 | 3 | 0 / 0 | no prior offsets (30 sweeps per sector) | 5 | 2 / 0 |
| color | x_bsc | 2.0% | asced | challenge_subset | positive_gap (certified) | 4 | 4 | 0 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 1 / 0 |
| color | x_bsc | 2.0% | asced | challenge_subset | zero_gap (certified) | 3 | 3 | 0 | 3 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 3 | 0 / 0 |
| color | x_bsc | 2.0% | asced | iid_subset | positive_gap (certified) | 4 | 4 | 0 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 1 / 0 |
| color | x_bsc | 2.0% | asced | iid_subset | zero_gap (certified) | 5 | 5 | 0 | 5 | 0 / 1 | unsplit BP4 (20 sweeps, same profile) | 5 | 0 / 1 |
| color | x_bsc | 2.0% | beam | challenge_subset | positive_gap (certified) | 4 | 0 | 0 | 1 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| color | x_bsc | 2.0% | beam | challenge_subset | zero_gap (certified) | 3 | 0 | 0 | 3 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 3 | 0 / 0 |
| color | x_bsc | 2.0% | beam | iid_subset | positive_gap (certified) | 4 | 0 | 0 | 1 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| color | x_bsc | 2.0% | beam | iid_subset | zero_gap (certified) | 5 | 0 | 0 | 4 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| color | x_bsc | 2.0% | priortilt | challenge_subset | positive_gap (certified) | 4 | 1 | 0 | 1 | 0 / 0 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| color | x_bsc | 2.0% | priortilt | challenge_subset | zero_gap (certified) | 3 | 0 | 0 | 3 | 0 / 0 | no prior offsets (30 sweeps per sector) | 3 | 0 / 0 |
| color | x_bsc | 2.0% | priortilt | iid_subset | positive_gap (certified) | 4 | 1 | 0 | 0 | 1 / 0 | no prior offsets (30 sweeps per sector) | 4 | 1 / 0 |
| color | x_bsc | 2.0% | priortilt | iid_subset | zero_gap (certified) | 5 | 1 | 0 | 4 | 0 / 0 | no prior offsets (30 sweeps per sector) | 5 | 1 / 0 |
| color | x_bsc | 6.0% | asced | challenge_subset | positive_gap (certified) | 3 | 3 | 0 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 3 | 1 / 0 |
| color | x_bsc | 6.0% | asced | challenge_subset | zero_gap (certified) | 3 | 3 | 0 | 3 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 3 | 0 / 0 |
| color | x_bsc | 6.0% | asced | iid_subset | positive_gap (certified) | 5 | 5 | 0 | 0 | 3 / 0 | unsplit BP4 (20 sweeps, same profile) | 5 | 3 / 0 |
| color | x_bsc | 6.0% | asced | iid_subset | zero_gap (certified) | 5 | 5 | 0 | 5 | 0 / 2 | unsplit BP4 (20 sweeps, same profile) | 5 | 0 / 2 |
| color | x_bsc | 6.0% | beam | challenge_subset | positive_gap (certified) | 3 | 0 | 0 | 1 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 3 | 0 / 0 |
| color | x_bsc | 6.0% | beam | challenge_subset | zero_gap (certified) | 3 | 0 | 0 | 3 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 3 | 0 / 0 |
| color | x_bsc | 6.0% | beam | iid_subset | positive_gap (certified) | 5 | 0 | 0 | 3 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| color | x_bsc | 6.0% | beam | iid_subset | zero_gap (certified) | 5 | 0 | 0 | 3 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| color | x_bsc | 6.0% | priortilt | challenge_subset | positive_gap (certified) | 3 | 1 | 0 | 0 | 1 / 0 | no prior offsets (30 sweeps per sector) | 3 | 1 / 0 |
| color | x_bsc | 6.0% | priortilt | challenge_subset | zero_gap (certified) | 3 | 0 | 0 | 3 | 0 / 0 | no prior offsets (30 sweeps per sector) | 3 | 0 / 0 |
| color | x_bsc | 6.0% | priortilt | iid_subset | positive_gap (certified) | 5 | 3 | 0 | 3 | 0 / 0 | no prior offsets (30 sweeps per sector) | 5 | 0 / 0 |
| color | x_bsc | 6.0% | priortilt | iid_subset | zero_gap (certified) | 5 | 2 | 0 | 4 | 0 / 1 | no prior offsets (30 sweeps per sector) | 5 | 1 / 0 |
| color | x_bsc | 10.0% | asced | challenge_subset | positive_gap (certified) | 3 | 3 | 0 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 3 | 1 / 0 |
| color | x_bsc | 10.0% | asced | challenge_subset | zero_gap (certified) | 3 | 3 | 0 | 3 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 3 | 0 / 0 |
| color | x_bsc | 10.0% | asced | iid_subset | positive_gap (certified) | 5 | 5 | 0 | 0 | 3 / 0 | unsplit BP4 (20 sweeps, same profile) | 5 | 3 / 0 |
| color | x_bsc | 10.0% | asced | iid_subset | zero_gap (certified) | 5 | 5 | 0 | 5 | 0 / 2 | unsplit BP4 (20 sweeps, same profile) | 5 | 0 / 2 |
| color | x_bsc | 10.0% | beam | challenge_subset | positive_gap (certified) | 3 | 0 | 0 | 1 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 3 | 0 / 0 |
| color | x_bsc | 10.0% | beam | challenge_subset | zero_gap (certified) | 3 | 0 | 0 | 3 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 3 | 0 / 0 |
| color | x_bsc | 10.0% | beam | iid_subset | positive_gap (certified) | 5 | 0 | 0 | 3 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| color | x_bsc | 10.0% | beam | iid_subset | zero_gap (certified) | 5 | 0 | 0 | 3 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| color | x_bsc | 10.0% | priortilt | challenge_subset | positive_gap (certified) | 3 | 1 | 0 | 1 | 0 / 0 | no prior offsets (30 sweeps per sector) | 3 | 0 / 0 |
| color | x_bsc | 10.0% | priortilt | challenge_subset | zero_gap (certified) | 3 | 0 | 0 | 3 | 0 / 0 | no prior offsets (30 sweeps per sector) | 3 | 0 / 0 |
| color | x_bsc | 10.0% | priortilt | iid_subset | positive_gap (certified) | 5 | 3 | 0 | 3 | 0 / 0 | no prior offsets (30 sweeps per sector) | 5 | 0 / 0 |
| color | x_bsc | 10.0% | priortilt | iid_subset | zero_gap (certified) | 5 | 2 | 0 | 4 | 0 / 1 | no prior offsets (30 sweeps per sector) | 5 | 1 / 0 |
| gross | depolarizing | 3.0% | asced | challenge_subset | positive_gap (candidate) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| gross | depolarizing | 3.0% | asced | challenge_subset | zero_gap (candidate) | 3 | 3 | 1 | 0 | 1 / 1 | unsplit BP4 (20 sweeps, same profile) | 3 | 1 / 0 |
| gross | depolarizing | 3.0% | asced | challenge_subset | zero_gap (certified) | 2 | 2 | 1 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 1 / 0 |
| gross | depolarizing | 3.0% | asced | iid_subset | positive_gap (candidate) | 4 | 4 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| gross | depolarizing | 3.0% | asced | iid_subset | zero_gap (candidate) | 4 | 4 | 0 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| gross | depolarizing | 3.0% | asced | iid_subset | zero_gap (certified) | 1 | 1 | 1 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 1 | 0 / 0 |
| gross | depolarizing | 3.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| gross | depolarizing | 3.0% | beam | challenge_subset | zero_gap (candidate) | 3 | 3 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 3 | 3 / 0 |
| gross | depolarizing | 3.0% | beam | challenge_subset | zero_gap (certified) | 2 | 2 | 0 | 0 | 2 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 2 / 0 |
| gross | depolarizing | 3.0% | beam | iid_subset | positive_gap (candidate) | 4 | 2 | 2 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| gross | depolarizing | 3.0% | beam | iid_subset | zero_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| gross | depolarizing | 3.0% | beam | iid_subset | zero_gap (certified) | 1 | 1 | 0 | 0 | 1 / 0 | unbranched identical root (10 sweeps per sector) | 1 | 1 / 0 |
| gross | depolarizing | 3.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| gross | depolarizing | 3.0% | priortilt | challenge_subset | zero_gap (candidate) | 3 | 3 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 3 | 3 / 0 |
| gross | depolarizing | 3.0% | priortilt | challenge_subset | zero_gap (certified) | 2 | 2 | 2 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| gross | depolarizing | 3.0% | priortilt | iid_subset | positive_gap (candidate) | 4 | 2 | 0 | 0 | 2 / 0 | no prior offsets (30 sweeps per sector) | 4 | 2 / 0 |
| gross | depolarizing | 3.0% | priortilt | iid_subset | zero_gap (candidate) | 4 | 4 | 2 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 4 | 2 / 0 |
| gross | depolarizing | 3.0% | priortilt | iid_subset | zero_gap (certified) | 1 | 1 | 1 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 1 | 0 / 0 |
| gross | depolarizing | 9.0% | asced | challenge_subset | positive_gap (candidate) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| gross | depolarizing | 9.0% | asced | challenge_subset | zero_gap (candidate) | 2 | 2 | 0 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| gross | depolarizing | 9.0% | asced | challenge_subset | zero_gap (certified) | 3 | 3 | 1 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 3 | 2 / 0 |
| gross | depolarizing | 9.0% | asced | iid_subset | positive_gap (candidate) | 4 | 4 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| gross | depolarizing | 9.0% | asced | iid_subset | zero_gap (candidate) | 5 | 5 | 0 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 5 | 1 / 0 |
| gross | depolarizing | 9.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| gross | depolarizing | 9.0% | beam | challenge_subset | zero_gap (candidate) | 2 | 2 | 2 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| gross | depolarizing | 9.0% | beam | challenge_subset | zero_gap (certified) | 3 | 3 | 1 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 3 | 2 / 0 |
| gross | depolarizing | 9.0% | beam | iid_subset | positive_gap (candidate) | 4 | 2 | 2 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| gross | depolarizing | 9.0% | beam | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| gross | depolarizing | 9.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| gross | depolarizing | 9.0% | priortilt | challenge_subset | zero_gap (candidate) | 2 | 2 | 1 | 0 | 1 / 0 | no prior offsets (30 sweeps per sector) | 2 | 1 / 0 |
| gross | depolarizing | 9.0% | priortilt | challenge_subset | zero_gap (certified) | 3 | 3 | 0 | 0 | 1 / 0 | no prior offsets (30 sweeps per sector) | 3 | 3 / 0 |
| gross | depolarizing | 9.0% | priortilt | iid_subset | positive_gap (candidate) | 4 | 2 | 2 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| gross | depolarizing | 9.0% | priortilt | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 5 | 0 / 0 |
| gross | depolarizing | 15.0% | asced | challenge_subset | positive_gap (candidate) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| gross | depolarizing | 15.0% | asced | challenge_subset | zero_gap (candidate) | 2 | 2 | 0 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 1 / 0 |
| gross | depolarizing | 15.0% | asced | challenge_subset | zero_gap (certified) | 3 | 3 | 0 | 0 | 2 / 0 | unsplit BP4 (20 sweeps, same profile) | 3 | 3 / 0 |
| gross | depolarizing | 15.0% | asced | iid_subset | positive_gap (candidate) | 4 | 4 | 2 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| gross | depolarizing | 15.0% | asced | iid_subset | zero_gap (candidate) | 5 | 5 | 3 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 5 | 0 / 0 |
| gross | depolarizing | 15.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| gross | depolarizing | 15.0% | beam | challenge_subset | zero_gap (candidate) | 2 | 2 | 1 | 0 | 1 / 1 | unbranched identical root (10 sweeps per sector) | 2 | 1 / 0 |
| gross | depolarizing | 15.0% | beam | challenge_subset | zero_gap (certified) | 3 | 3 | 2 | 0 | 1 / 2 | unbranched identical root (10 sweeps per sector) | 3 | 1 / 0 |
| gross | depolarizing | 15.0% | beam | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| gross | depolarizing | 15.0% | beam | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| gross | depolarizing | 15.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| gross | depolarizing | 15.0% | priortilt | challenge_subset | zero_gap (candidate) | 2 | 2 | 1 | 0 | 1 / 1 | no prior offsets (30 sweeps per sector) | 2 | 1 / 0 |
| gross | depolarizing | 15.0% | priortilt | challenge_subset | zero_gap (certified) | 3 | 3 | 1 | 0 | 1 / 1 | no prior offsets (30 sweeps per sector) | 3 | 2 / 0 |
| gross | depolarizing | 15.0% | priortilt | iid_subset | positive_gap (candidate) | 4 | 4 | 3 | 0 | 0 / 1 | no prior offsets (30 sweeps per sector) | 4 | 1 / 0 |
| gross | depolarizing | 15.0% | priortilt | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 5 | 0 / 0 |
| gross | x_bsc | 2.0% | asced | challenge_subset | positive_gap (candidate) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| gross | x_bsc | 2.0% | asced | challenge_subset | zero_gap (candidate) | 4 | 4 | 0 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 1 / 0 |
| gross | x_bsc | 2.0% | asced | challenge_subset | zero_gap (certified) | 2 | 2 | 1 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 1 / 1 |
| gross | x_bsc | 2.0% | asced | iid_subset | positive_gap (candidate) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| gross | x_bsc | 2.0% | asced | iid_subset | zero_gap (candidate) | 6 | 6 | 2 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 6 | 0 / 2 |
| gross | x_bsc | 2.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| gross | x_bsc | 2.0% | beam | challenge_subset | zero_gap (candidate) | 4 | 4 | 2 | 0 | 0 / 1 | unbranched identical root (10 sweeps per sector) | 4 | 2 / 0 |
| gross | x_bsc | 2.0% | beam | challenge_subset | zero_gap (certified) | 2 | 2 | 0 | 0 | 2 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 2 / 0 |
| gross | x_bsc | 2.0% | beam | iid_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| gross | x_bsc | 2.0% | beam | iid_subset | zero_gap (candidate) | 6 | 6 | 5 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 6 | 1 / 0 |
| gross | x_bsc | 2.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| gross | x_bsc | 2.0% | priortilt | challenge_subset | zero_gap (candidate) | 4 | 4 | 2 | 0 | 1 / 2 | no prior offsets (30 sweeps per sector) | 4 | 2 / 0 |
| gross | x_bsc | 2.0% | priortilt | challenge_subset | zero_gap (certified) | 2 | 2 | 1 | 0 | 1 / 0 | no prior offsets (30 sweeps per sector) | 2 | 1 / 0 |
| gross | x_bsc | 2.0% | priortilt | iid_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| gross | x_bsc | 2.0% | priortilt | iid_subset | zero_gap (candidate) | 6 | 6 | 3 | 0 | 2 / 2 | no prior offsets (30 sweeps per sector) | 6 | 3 / 0 |
| gross | x_bsc | 6.0% | asced | challenge_subset | positive_gap (candidate) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| gross | x_bsc | 6.0% | asced | challenge_subset | zero_gap (candidate) | 2 | 2 | 1 | 0 | 1 / 1 | unsplit BP4 (20 sweeps, same profile) | 2 | 1 / 0 |
| gross | x_bsc | 6.0% | asced | challenge_subset | zero_gap (certified) | 3 | 3 | 2 | 0 | 1 / 1 | unsplit BP4 (20 sweeps, same profile) | 3 | 1 / 0 |
| gross | x_bsc | 6.0% | asced | iid_subset | positive_gap (candidate) | 4 | 4 | 1 | 1 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| gross | x_bsc | 6.0% | asced | iid_subset | zero_gap (candidate) | 5 | 5 | 2 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 5 | 0 / 0 |
| gross | x_bsc | 6.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| gross | x_bsc | 6.0% | beam | challenge_subset | zero_gap (candidate) | 2 | 2 | 2 | 0 | 0 / 1 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| gross | x_bsc | 6.0% | beam | challenge_subset | zero_gap (certified) | 3 | 3 | 1 | 0 | 1 / 0 | unbranched identical root (10 sweeps per sector) | 3 | 2 / 0 |
| gross | x_bsc | 6.0% | beam | iid_subset | positive_gap (candidate) | 4 | 3 | 3 | 0 | 0 / 1 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| gross | x_bsc | 6.0% | beam | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| gross | x_bsc | 6.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| gross | x_bsc | 6.0% | priortilt | challenge_subset | zero_gap (candidate) | 2 | 2 | 1 | 0 | 1 / 1 | no prior offsets (30 sweeps per sector) | 2 | 1 / 0 |
| gross | x_bsc | 6.0% | priortilt | challenge_subset | zero_gap (certified) | 3 | 3 | 2 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 3 | 1 / 0 |
| gross | x_bsc | 6.0% | priortilt | iid_subset | positive_gap (candidate) | 4 | 3 | 3 | 0 | 0 / 1 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| gross | x_bsc | 6.0% | priortilt | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 5 | 0 / 0 |
| gross | x_bsc | 10.0% | asced | challenge_subset | positive_gap (candidate) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| gross | x_bsc | 10.0% | asced | challenge_subset | zero_gap (candidate) | 2 | 2 | 0 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| gross | x_bsc | 10.0% | asced | challenge_subset | zero_gap (certified) | 3 | 3 | 0 | 0 | 2 / 0 | unsplit BP4 (20 sweeps, same profile) | 3 | 3 / 0 |
| gross | x_bsc | 10.0% | asced | iid_subset | positive_gap (candidate) | 4 | 4 | 2 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| gross | x_bsc | 10.0% | asced | iid_subset | zero_gap (candidate) | 5 | 5 | 2 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 5 | 0 / 0 |
| gross | x_bsc | 10.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| gross | x_bsc | 10.0% | beam | challenge_subset | zero_gap (candidate) | 2 | 1 | 0 | 0 | 1 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 1 / 0 |
| gross | x_bsc | 10.0% | beam | challenge_subset | zero_gap (certified) | 3 | 3 | 2 | 0 | 1 / 1 | unbranched identical root (10 sweeps per sector) | 3 | 1 / 0 |
| gross | x_bsc | 10.0% | beam | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| gross | x_bsc | 10.0% | beam | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| gross | x_bsc | 10.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| gross | x_bsc | 10.0% | priortilt | challenge_subset | zero_gap (candidate) | 2 | 1 | 1 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| gross | x_bsc | 10.0% | priortilt | challenge_subset | zero_gap (certified) | 3 | 3 | 2 | 0 | 1 / 1 | no prior offsets (30 sweeps per sector) | 3 | 1 / 0 |
| gross | x_bsc | 10.0% | priortilt | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| gross | x_bsc | 10.0% | priortilt | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 5 | 0 / 0 |
| hgp225 | depolarizing | 3.0% | asced | challenge_subset | positive_gap (candidate) | 7 | 7 | 3 | 1 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 7 | 0 / 0 |
| hgp225 | depolarizing | 3.0% | asced | iid_subset | positive_gap (candidate) | 8 | 8 | 4 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 8 | 0 / 0 |
| hgp225 | depolarizing | 3.0% | asced | iid_subset | zero_gap (candidate) | 1 | 1 | 1 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 1 | 0 / 0 |
| hgp225 | depolarizing | 3.0% | beam | challenge_subset | positive_gap (candidate) | 7 | 5 | 0 | 3 | 1 / 0 | unbranched identical root (10 sweeps per sector) | 7 | 2 / 0 |
| hgp225 | depolarizing | 3.0% | beam | iid_subset | positive_gap (candidate) | 8 | 4 | 1 | 5 | 1 / 3 | unbranched identical root (10 sweeps per sector) | 8 | 1 / 0 |
| hgp225 | depolarizing | 3.0% | beam | iid_subset | zero_gap (candidate) | 1 | 1 | 0 | 1 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 1 | 0 / 0 |
| hgp225 | depolarizing | 3.0% | priortilt | challenge_subset | positive_gap (candidate) | 7 | 5 | 3 | 2 | 0 / 1 | no prior offsets (30 sweeps per sector) | 7 | 0 / 0 |
| hgp225 | depolarizing | 3.0% | priortilt | iid_subset | positive_gap (candidate) | 8 | 4 | 3 | 4 | 0 / 3 | no prior offsets (30 sweeps per sector) | 8 | 0 / 1 |
| hgp225 | depolarizing | 3.0% | priortilt | iid_subset | zero_gap (candidate) | 1 | 1 | 1 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 1 | 0 / 0 |
| hgp225 | depolarizing | 9.0% | asced | challenge_subset | positive_gap (candidate) | 6 | 6 | 2 | 1 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 6 | 0 / 0 |
| hgp225 | depolarizing | 9.0% | asced | iid_subset | positive_gap (candidate) | 6 | 6 | 3 | 1 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 6 | 0 / 0 |
| hgp225 | depolarizing | 9.0% | asced | iid_subset | zero_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| hgp225 | depolarizing | 9.0% | beam | challenge_subset | positive_gap (candidate) | 6 | 3 | 2 | 0 | 1 / 0 | unbranched identical root (10 sweeps per sector) | 6 | 1 / 0 |
| hgp225 | depolarizing | 9.0% | beam | iid_subset | positive_gap (candidate) | 6 | 6 | 5 | 0 | 0 / 1 | unbranched identical root (10 sweeps per sector) | 6 | 1 / 0 |
| hgp225 | depolarizing | 9.0% | beam | iid_subset | zero_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| hgp225 | depolarizing | 9.0% | priortilt | challenge_subset | positive_gap (candidate) | 6 | 4 | 2 | 1 | 0 / 0 | no prior offsets (30 sweeps per sector) | 6 | 1 / 0 |
| hgp225 | depolarizing | 9.0% | priortilt | iid_subset | positive_gap (candidate) | 6 | 6 | 4 | 2 | 0 / 2 | no prior offsets (30 sweeps per sector) | 6 | 0 / 1 |
| hgp225 | depolarizing | 9.0% | priortilt | iid_subset | zero_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| hgp225 | depolarizing | 15.0% | asced | challenge_subset | positive_gap (candidate) | 8 | 8 | 2 | 2 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 8 | 0 / 0 |
| hgp225 | depolarizing | 15.0% | asced | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| hgp225 | depolarizing | 15.0% | asced | iid_subset | zero_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| hgp225 | depolarizing | 15.0% | beam | challenge_subset | positive_gap (candidate) | 8 | 6 | 1 | 3 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 8 | 2 / 0 |
| hgp225 | depolarizing | 15.0% | beam | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| hgp225 | depolarizing | 15.0% | beam | iid_subset | zero_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| hgp225 | depolarizing | 15.0% | priortilt | challenge_subset | positive_gap (candidate) | 8 | 6 | 3 | 2 | 1 / 2 | no prior offsets (30 sweeps per sector) | 8 | 1 / 0 |
| hgp225 | depolarizing | 15.0% | priortilt | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| hgp225 | depolarizing | 15.0% | priortilt | iid_subset | zero_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| hgp225 | x_bsc | 2.0% | asced | challenge_subset | positive_gap (candidate) | 6 | 6 | 3 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 6 | 0 / 0 |
| hgp225 | x_bsc | 2.0% | asced | challenge_subset | zero_gap (certified) | 1 | 1 | 1 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 1 | 0 / 0 |
| hgp225 | x_bsc | 2.0% | asced | iid_subset | positive_gap (candidate) | 7 | 7 | 3 | 1 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 7 | 0 / 0 |
| hgp225 | x_bsc | 2.0% | asced | iid_subset | zero_gap (certified) | 2 | 2 | 2 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| hgp225 | x_bsc | 2.0% | beam | challenge_subset | positive_gap (candidate) | 6 | 3 | 1 | 3 | 0 / 1 | unbranched identical root (10 sweeps per sector) | 6 | 0 / 0 |
| hgp225 | x_bsc | 2.0% | beam | challenge_subset | zero_gap (certified) | 1 | 1 | 0 | 1 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 1 | 0 / 0 |
| hgp225 | x_bsc | 2.0% | beam | iid_subset | positive_gap (candidate) | 7 | 3 | 0 | 2 | 2 / 0 | unbranched identical root (10 sweeps per sector) | 7 | 2 / 0 |
| hgp225 | x_bsc | 2.0% | beam | iid_subset | zero_gap (certified) | 2 | 2 | 1 | 1 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| hgp225 | x_bsc | 2.0% | priortilt | challenge_subset | positive_gap (candidate) | 6 | 3 | 2 | 2 | 0 / 1 | no prior offsets (30 sweeps per sector) | 6 | 0 / 0 |
| hgp225 | x_bsc | 2.0% | priortilt | challenge_subset | zero_gap (certified) | 1 | 1 | 1 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 1 | 0 / 0 |
| hgp225 | x_bsc | 2.0% | priortilt | iid_subset | positive_gap (candidate) | 7 | 3 | 0 | 6 | 0 / 2 | no prior offsets (30 sweeps per sector) | 7 | 0 / 1 |
| hgp225 | x_bsc | 2.0% | priortilt | iid_subset | zero_gap (certified) | 2 | 2 | 1 | 1 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| hgp225 | x_bsc | 6.0% | asced | challenge_subset | positive_gap (candidate) | 6 | 6 | 3 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 6 | 0 / 0 |
| hgp225 | x_bsc | 6.0% | asced | challenge_subset | zero_gap (certified) | 1 | 1 | 1 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 1 | 0 / 0 |
| hgp225 | x_bsc | 6.0% | asced | iid_subset | positive_gap (candidate) | 6 | 6 | 3 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 6 | 0 / 0 |
| hgp225 | x_bsc | 6.0% | asced | iid_subset | zero_gap (candidate) | 3 | 3 | 3 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 3 | 0 / 0 |
| hgp225 | x_bsc | 6.0% | beam | challenge_subset | positive_gap (candidate) | 6 | 4 | 0 | 4 | 0 / 1 | unbranched identical root (10 sweeps per sector) | 6 | 0 / 0 |
| hgp225 | x_bsc | 6.0% | beam | challenge_subset | zero_gap (certified) | 1 | 1 | 0 | 1 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 1 | 0 / 0 |
| hgp225 | x_bsc | 6.0% | beam | iid_subset | positive_gap (candidate) | 6 | 5 | 3 | 1 | 0 / 1 | unbranched identical root (10 sweeps per sector) | 6 | 2 / 0 |
| hgp225 | x_bsc | 6.0% | beam | iid_subset | zero_gap (candidate) | 3 | 3 | 3 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 3 | 0 / 0 |
| hgp225 | x_bsc | 6.0% | priortilt | challenge_subset | positive_gap (candidate) | 6 | 4 | 2 | 1 | 0 / 0 | no prior offsets (30 sweeps per sector) | 6 | 1 / 0 |
| hgp225 | x_bsc | 6.0% | priortilt | challenge_subset | zero_gap (certified) | 1 | 1 | 1 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 1 | 0 / 0 |
| hgp225 | x_bsc | 6.0% | priortilt | iid_subset | positive_gap (candidate) | 6 | 5 | 3 | 2 | 0 / 2 | no prior offsets (30 sweeps per sector) | 6 | 1 / 1 |
| hgp225 | x_bsc | 6.0% | priortilt | iid_subset | zero_gap (candidate) | 3 | 3 | 3 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 3 | 0 / 0 |
| hgp225 | x_bsc | 10.0% | asced | challenge_subset | positive_gap (candidate) | 8 | 8 | 4 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 8 | 0 / 0 |
| hgp225 | x_bsc | 10.0% | asced | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| hgp225 | x_bsc | 10.0% | asced | iid_subset | zero_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| hgp225 | x_bsc | 10.0% | beam | challenge_subset | positive_gap (candidate) | 8 | 5 | 1 | 3 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 8 | 1 / 0 |
| hgp225 | x_bsc | 10.0% | beam | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| hgp225 | x_bsc | 10.0% | beam | iid_subset | zero_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| hgp225 | x_bsc | 10.0% | priortilt | challenge_subset | positive_gap (candidate) | 8 | 5 | 4 | 1 | 0 / 1 | no prior offsets (30 sweeps per sector) | 8 | 0 / 1 |
| hgp225 | x_bsc | 10.0% | priortilt | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| hgp225 | x_bsc | 10.0% | priortilt | iid_subset | zero_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| lp-tanner | depolarizing | 3.0% | beam | challenge_subset | positive_gap (candidate) | 3 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 3 | 0 / 0 |
| lp-tanner | depolarizing | 3.0% | beam | challenge_subset | zero_gap (candidate) | 7 | 7 | 0 | 0 | 4 / 0 | unbranched identical root (10 sweeps per sector) | 7 | 7 / 0 |
| lp-tanner | depolarizing | 3.0% | beam | iid_subset | positive_gap (candidate) | 6 | 4 | 1 | 0 | 2 / 0 | unbranched identical root (10 sweeps per sector) | 6 | 3 / 0 |
| lp-tanner | depolarizing | 3.0% | priortilt | challenge_subset | positive_gap (candidate) | 3 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 3 | 0 / 0 |
| lp-tanner | depolarizing | 3.0% | priortilt | challenge_subset | zero_gap (candidate) | 7 | 7 | 6 | 0 | 1 / 3 | no prior offsets (30 sweeps per sector) | 7 | 1 / 0 |
| lp-tanner | depolarizing | 3.0% | priortilt | iid_subset | positive_gap (candidate) | 6 | 3 | 3 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 6 | 0 / 0 |
| lp-tanner | depolarizing | 9.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| lp-tanner | depolarizing | 9.0% | beam | challenge_subset | zero_gap (candidate) | 4 | 4 | 1 | 0 | 0 / 1 | unbranched identical root (10 sweeps per sector) | 4 | 3 / 0 |
| lp-tanner | depolarizing | 9.0% | beam | iid_subset | positive_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| lp-tanner | depolarizing | 9.0% | beam | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| lp-tanner | depolarizing | 9.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 1 | 1 | 0 | 0 / 1 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| lp-tanner | depolarizing | 9.0% | priortilt | challenge_subset | zero_gap (candidate) | 4 | 4 | 3 | 0 | 0 / 3 | no prior offsets (30 sweeps per sector) | 4 | 1 / 0 |
| lp-tanner | depolarizing | 9.0% | priortilt | iid_subset | positive_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 5 | 0 / 0 |
| lp-tanner | depolarizing | 9.0% | priortilt | iid_subset | zero_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 5 | 0 / 0 |
| lp-tanner | depolarizing | 15.0% | beam | challenge_subset | positive_gap (candidate) | 3 | 1 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 3 | 1 / 0 |
| lp-tanner | depolarizing | 15.0% | beam | challenge_subset | zero_gap (candidate) | 6 | 6 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 6 | 6 / 0 |
| lp-tanner | depolarizing | 15.0% | beam | iid_subset | positive_gap (candidate) | 3 | 3 | 3 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 3 | 0 / 0 |
| lp-tanner | depolarizing | 15.0% | beam | iid_subset | zero_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| lp-tanner | depolarizing | 15.0% | priortilt | challenge_subset | positive_gap (candidate) | 3 | 1 | 1 | 0 | 0 / 1 | no prior offsets (30 sweeps per sector) | 3 | 0 / 0 |
| lp-tanner | depolarizing | 15.0% | priortilt | challenge_subset | zero_gap (candidate) | 6 | 6 | 5 | 0 | 0 / 5 | no prior offsets (30 sweeps per sector) | 6 | 1 / 0 |
| lp-tanner | depolarizing | 15.0% | priortilt | iid_subset | positive_gap (candidate) | 3 | 3 | 3 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 3 | 0 / 0 |
| lp-tanner | depolarizing | 15.0% | priortilt | iid_subset | zero_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| lp-tanner | x_bsc | 2.0% | beam | challenge_subset | positive_gap (candidate) | 3 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 3 | 0 / 0 |
| lp-tanner | x_bsc | 2.0% | beam | challenge_subset | zero_gap (candidate) | 7 | 7 | 0 | 0 | 4 / 0 | unbranched identical root (10 sweeps per sector) | 7 | 7 / 0 |
| lp-tanner | x_bsc | 2.0% | beam | iid_subset | positive_gap (candidate) | 3 | 1 | 1 | 0 | 0 / 1 | unbranched identical root (10 sweeps per sector) | 3 | 0 / 0 |
| lp-tanner | x_bsc | 2.0% | beam | iid_subset | zero_gap (candidate) | 3 | 3 | 1 | 0 | 0 / 1 | unbranched identical root (10 sweeps per sector) | 3 | 2 / 0 |
| lp-tanner | x_bsc | 2.0% | priortilt | challenge_subset | positive_gap (candidate) | 3 | 1 | 1 | 0 | 0 / 1 | no prior offsets (30 sweeps per sector) | 3 | 0 / 0 |
| lp-tanner | x_bsc | 2.0% | priortilt | challenge_subset | zero_gap (candidate) | 7 | 7 | 4 | 0 | 2 / 2 | no prior offsets (30 sweeps per sector) | 7 | 3 / 0 |
| lp-tanner | x_bsc | 2.0% | priortilt | iid_subset | positive_gap (candidate) | 3 | 1 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 3 | 1 / 0 |
| lp-tanner | x_bsc | 2.0% | priortilt | iid_subset | zero_gap (candidate) | 3 | 3 | 2 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 3 | 1 / 0 |
| lp-tanner | x_bsc | 6.0% | beam | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| lp-tanner | x_bsc | 6.0% | beam | challenge_subset | zero_gap (candidate) | 3 | 3 | 0 | 0 | 1 / 0 | unbranched identical root (10 sweeps per sector) | 3 | 3 / 0 |
| lp-tanner | x_bsc | 6.0% | beam | iid_subset | positive_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| lp-tanner | x_bsc | 6.0% | beam | iid_subset | zero_gap (candidate) | 6 | 6 | 6 | 0 | 0 / 3 | unbranched identical root (10 sweeps per sector) | 6 | 0 / 0 |
| lp-tanner | x_bsc | 6.0% | priortilt | challenge_subset | positive_gap (candidate) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| lp-tanner | x_bsc | 6.0% | priortilt | challenge_subset | zero_gap (candidate) | 3 | 3 | 2 | 0 | 0 / 1 | no prior offsets (30 sweeps per sector) | 3 | 1 / 0 |
| lp-tanner | x_bsc | 6.0% | priortilt | iid_subset | positive_gap (candidate) | 5 | 5 | 5 | 0 | 0 / 2 | no prior offsets (30 sweeps per sector) | 5 | 0 / 0 |
| lp-tanner | x_bsc | 6.0% | priortilt | iid_subset | zero_gap (candidate) | 6 | 6 | 6 | 0 | 0 / 3 | no prior offsets (30 sweeps per sector) | 6 | 0 / 0 |
| lp-tanner | x_bsc | 10.0% | beam | challenge_subset | positive_gap (candidate) | 4 | 1 | 1 | 0 | 0 / 1 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| lp-tanner | x_bsc | 10.0% | beam | challenge_subset | zero_gap (candidate) | 4 | 4 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 4 | 4 / 0 |
| lp-tanner | x_bsc | 10.0% | beam | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| lp-tanner | x_bsc | 10.0% | beam | iid_subset | zero_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| lp-tanner | x_bsc | 10.0% | priortilt | challenge_subset | positive_gap (candidate) | 4 | 1 | 1 | 0 | 0 / 1 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| lp-tanner | x_bsc | 10.0% | priortilt | challenge_subset | zero_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 4 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| lp-tanner | x_bsc | 10.0% | priortilt | iid_subset | positive_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| lp-tanner | x_bsc | 10.0% | priortilt | iid_subset | zero_gap (candidate) | 4 | 4 | 4 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| surface | depolarizing | 3.0% | asced | challenge_subset | positive_gap (certified) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| surface | depolarizing | 3.0% | asced | challenge_subset | zero_gap (certified) | 5 | 5 | 2 | 2 | 1 / 2 | unsplit BP4 (20 sweeps, same profile) | 5 | 1 / 2 |
| surface | depolarizing | 3.0% | asced | iid_subset | positive_gap (certified) | 5 | 5 | 0 | 0 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 5 | 1 / 0 |
| surface | depolarizing | 3.0% | asced | iid_subset | zero_gap (certified) | 4 | 4 | 0 | 0 | 3 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 3 / 0 |
| surface | depolarizing | 3.0% | beam | challenge_subset | positive_gap (certified) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| surface | depolarizing | 3.0% | beam | challenge_subset | zero_gap (certified) | 5 | 3 | 0 | 1 | 2 / 0 | unbranched identical root (10 sweeps per sector) | 5 | 2 / 0 |
| surface | depolarizing | 3.0% | beam | iid_subset | positive_gap (certified) | 5 | 3 | 0 | 1 | 2 / 0 | unbranched identical root (10 sweeps per sector) | 5 | 2 / 0 |
| surface | depolarizing | 3.0% | beam | iid_subset | zero_gap (certified) | 4 | 2 | 0 | 1 | 2 / 0 | unbranched identical root (10 sweeps per sector) | 4 | 2 / 0 |
| surface | depolarizing | 3.0% | priortilt | challenge_subset | positive_gap (certified) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| surface | depolarizing | 3.0% | priortilt | challenge_subset | zero_gap (certified) | 5 | 3 | 1 | 0 | 2 / 0 | no prior offsets (30 sweeps per sector) | 5 | 2 / 0 |
| surface | depolarizing | 3.0% | priortilt | iid_subset | positive_gap (certified) | 5 | 3 | 1 | 1 | 1 / 0 | no prior offsets (30 sweeps per sector) | 5 | 1 / 0 |
| surface | depolarizing | 3.0% | priortilt | iid_subset | zero_gap (certified) | 4 | 2 | 1 | 2 | 0 / 0 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| surface | depolarizing | 9.0% | asced | challenge_subset | positive_gap (certified) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| surface | depolarizing | 9.0% | asced | challenge_subset | zero_gap (certified) | 3 | 3 | 1 | 0 | 2 / 0 | unsplit BP4 (20 sweeps, same profile) | 3 | 1 / 0 |
| surface | depolarizing | 9.0% | asced | iid_subset | positive_gap (certified) | 6 | 6 | 0 | 1 | 2 / 0 | unsplit BP4 (20 sweeps, same profile) | 6 | 1 / 0 |
| surface | depolarizing | 9.0% | asced | iid_subset | zero_gap (certified) | 5 | 5 | 2 | 2 | 0 / 1 | unsplit BP4 (20 sweeps, same profile) | 5 | 0 / 1 |
| surface | depolarizing | 9.0% | beam | challenge_subset | positive_gap (certified) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| surface | depolarizing | 9.0% | beam | challenge_subset | zero_gap (certified) | 3 | 3 | 0 | 0 | 3 / 0 | unbranched identical root (10 sweeps per sector) | 3 | 3 / 0 |
| surface | depolarizing | 9.0% | beam | iid_subset | positive_gap (certified) | 6 | 0 | 0 | 1 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 6 | 0 / 0 |
| surface | depolarizing | 9.0% | beam | iid_subset | zero_gap (certified) | 5 | 2 | 0 | 0 | 2 / 0 | unbranched identical root (10 sweeps per sector) | 5 | 2 / 0 |
| surface | depolarizing | 9.0% | priortilt | challenge_subset | positive_gap (certified) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| surface | depolarizing | 9.0% | priortilt | challenge_subset | zero_gap (certified) | 3 | 3 | 1 | 0 | 2 / 0 | no prior offsets (30 sweeps per sector) | 3 | 2 / 0 |
| surface | depolarizing | 9.0% | priortilt | iid_subset | positive_gap (certified) | 6 | 0 | 0 | 1 | 0 / 0 | no prior offsets (30 sweeps per sector) | 6 | 0 / 0 |
| surface | depolarizing | 9.0% | priortilt | iid_subset | zero_gap (certified) | 5 | 2 | 1 | 0 | 1 / 0 | no prior offsets (30 sweeps per sector) | 5 | 1 / 0 |
| surface | depolarizing | 15.0% | asced | challenge_subset | positive_gap (certified) | 3 | 3 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 3 | 0 / 0 |
| surface | depolarizing | 15.0% | asced | challenge_subset | zero_gap (certified) | 3 | 3 | 0 | 1 | 2 / 0 | unsplit BP4 (20 sweeps, same profile) | 3 | 2 / 0 |
| surface | depolarizing | 15.0% | asced | iid_subset | positive_gap (certified) | 6 | 6 | 0 | 2 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 6 | 0 / 0 |
| surface | depolarizing | 15.0% | asced | iid_subset | zero_gap (certified) | 4 | 4 | 0 | 3 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| surface | depolarizing | 15.0% | beam | challenge_subset | positive_gap (certified) | 3 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 3 | 0 / 0 |
| surface | depolarizing | 15.0% | beam | challenge_subset | zero_gap (certified) | 3 | 3 | 0 | 0 | 3 / 0 | unbranched identical root (10 sweeps per sector) | 3 | 3 / 0 |
| surface | depolarizing | 15.0% | beam | iid_subset | positive_gap (certified) | 6 | 1 | 0 | 2 | 1 / 0 | unbranched identical root (10 sweeps per sector) | 6 | 1 / 0 |
| surface | depolarizing | 15.0% | beam | iid_subset | zero_gap (certified) | 4 | 2 | 0 | 2 | 1 / 0 | unbranched identical root (10 sweeps per sector) | 4 | 1 / 0 |
| surface | depolarizing | 15.0% | priortilt | challenge_subset | positive_gap (certified) | 3 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 3 | 0 / 0 |
| surface | depolarizing | 15.0% | priortilt | challenge_subset | zero_gap (certified) | 3 | 3 | 0 | 1 | 2 / 0 | no prior offsets (30 sweeps per sector) | 3 | 2 / 0 |
| surface | depolarizing | 15.0% | priortilt | iid_subset | positive_gap (certified) | 6 | 1 | 0 | 2 | 1 / 0 | no prior offsets (30 sweeps per sector) | 6 | 1 / 0 |
| surface | depolarizing | 15.0% | priortilt | iid_subset | zero_gap (certified) | 4 | 2 | 1 | 2 | 0 / 0 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| surface | x_bsc | 2.0% | asced | challenge_subset | positive_gap (certified) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| surface | x_bsc | 2.0% | asced | challenge_subset | zero_gap (certified) | 5 | 5 | 1 | 1 | 2 / 1 | unsplit BP4 (20 sweeps, same profile) | 5 | 2 / 1 |
| surface | x_bsc | 2.0% | asced | iid_subset | positive_gap (certified) | 5 | 5 | 0 | 3 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 5 | 0 / 0 |
| surface | x_bsc | 2.0% | asced | iid_subset | zero_gap (certified) | 4 | 4 | 0 | 2 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 1 / 0 |
| surface | x_bsc | 2.0% | beam | challenge_subset | positive_gap (certified) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| surface | x_bsc | 2.0% | beam | challenge_subset | zero_gap (certified) | 5 | 3 | 0 | 1 | 2 / 0 | unbranched identical root (10 sweeps per sector) | 5 | 2 / 0 |
| surface | x_bsc | 2.0% | beam | iid_subset | positive_gap (certified) | 5 | 0 | 0 | 3 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 5 | 0 / 0 |
| surface | x_bsc | 2.0% | beam | iid_subset | zero_gap (certified) | 4 | 2 | 0 | 1 | 2 / 0 | unbranched identical root (10 sweeps per sector) | 4 | 2 / 0 |
| surface | x_bsc | 2.0% | priortilt | challenge_subset | positive_gap (certified) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| surface | x_bsc | 2.0% | priortilt | challenge_subset | zero_gap (certified) | 5 | 3 | 1 | 1 | 1 / 0 | no prior offsets (30 sweeps per sector) | 5 | 1 / 0 |
| surface | x_bsc | 2.0% | priortilt | iid_subset | positive_gap (certified) | 5 | 0 | 0 | 3 | 0 / 0 | no prior offsets (30 sweeps per sector) | 5 | 0 / 0 |
| surface | x_bsc | 2.0% | priortilt | iid_subset | zero_gap (certified) | 4 | 2 | 0 | 1 | 2 / 0 | no prior offsets (30 sweeps per sector) | 4 | 2 / 0 |
| surface | x_bsc | 6.0% | asced | challenge_subset | positive_gap (certified) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| surface | x_bsc | 6.0% | asced | challenge_subset | zero_gap (certified) | 5 | 5 | 0 | 1 | 2 / 0 | unsplit BP4 (20 sweeps, same profile) | 5 | 2 / 0 |
| surface | x_bsc | 6.0% | asced | iid_subset | positive_gap (certified) | 4 | 4 | 0 | 2 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 0 / 0 |
| surface | x_bsc | 6.0% | asced | iid_subset | zero_gap (certified) | 5 | 5 | 1 | 1 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 5 | 1 / 0 |
| surface | x_bsc | 6.0% | beam | challenge_subset | positive_gap (certified) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| surface | x_bsc | 6.0% | beam | challenge_subset | zero_gap (certified) | 5 | 2 | 0 | 1 | 2 / 0 | unbranched identical root (10 sweeps per sector) | 5 | 2 / 0 |
| surface | x_bsc | 6.0% | beam | iid_subset | positive_gap (certified) | 4 | 0 | 0 | 2 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 4 | 0 / 0 |
| surface | x_bsc | 6.0% | beam | iid_subset | zero_gap (certified) | 5 | 2 | 0 | 1 | 2 / 0 | unbranched identical root (10 sweeps per sector) | 5 | 2 / 0 |
| surface | x_bsc | 6.0% | priortilt | challenge_subset | positive_gap (certified) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| surface | x_bsc | 6.0% | priortilt | challenge_subset | zero_gap (certified) | 5 | 2 | 0 | 2 | 1 / 0 | no prior offsets (30 sweeps per sector) | 5 | 1 / 0 |
| surface | x_bsc | 6.0% | priortilt | iid_subset | positive_gap (certified) | 4 | 0 | 0 | 2 | 0 / 0 | no prior offsets (30 sweeps per sector) | 4 | 0 / 0 |
| surface | x_bsc | 6.0% | priortilt | iid_subset | zero_gap (certified) | 5 | 2 | 0 | 1 | 2 / 0 | no prior offsets (30 sweeps per sector) | 5 | 2 / 0 |
| surface | x_bsc | 10.0% | asced | challenge_subset | positive_gap (certified) | 2 | 2 | 0 | 0 | 0 / 0 | unsplit BP4 (20 sweeps, same profile) | 2 | 0 / 0 |
| surface | x_bsc | 10.0% | asced | challenge_subset | zero_gap (certified) | 5 | 5 | 1 | 1 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 5 | 1 / 0 |
| surface | x_bsc | 10.0% | asced | iid_subset | positive_gap (certified) | 4 | 4 | 0 | 1 | 1 / 0 | unsplit BP4 (20 sweeps, same profile) | 4 | 1 / 0 |
| surface | x_bsc | 10.0% | asced | iid_subset | zero_gap (certified) | 5 | 5 | 3 | 0 | 1 / 1 | unsplit BP4 (20 sweeps, same profile) | 5 | 1 / 1 |
| surface | x_bsc | 10.0% | beam | challenge_subset | positive_gap (certified) | 2 | 0 | 0 | 0 | 0 / 0 | unbranched identical root (10 sweeps per sector) | 2 | 0 / 0 |
| surface | x_bsc | 10.0% | beam | challenge_subset | zero_gap (certified) | 5 | 2 | 0 | 1 | 2 / 0 | unbranched identical root (10 sweeps per sector) | 5 | 2 / 0 |
| surface | x_bsc | 10.0% | beam | iid_subset | positive_gap (certified) | 4 | 2 | 0 | 1 | 1 / 0 | unbranched identical root (10 sweeps per sector) | 4 | 1 / 0 |
| surface | x_bsc | 10.0% | beam | iid_subset | zero_gap (certified) | 5 | 3 | 0 | 1 | 2 / 0 | unbranched identical root (10 sweeps per sector) | 5 | 2 / 0 |
| surface | x_bsc | 10.0% | priortilt | challenge_subset | positive_gap (certified) | 2 | 0 | 0 | 0 | 0 / 0 | no prior offsets (30 sweeps per sector) | 2 | 0 / 0 |
| surface | x_bsc | 10.0% | priortilt | challenge_subset | zero_gap (certified) | 5 | 2 | 1 | 1 | 1 / 0 | no prior offsets (30 sweeps per sector) | 5 | 1 / 0 |
| surface | x_bsc | 10.0% | priortilt | iid_subset | positive_gap (certified) | 4 | 2 | 0 | 1 | 1 / 0 | no prior offsets (30 sweeps per sector) | 4 | 1 / 0 |
| surface | x_bsc | 10.0% | priortilt | iid_subset | zero_gap (certified) | 5 | 3 | 0 | 0 | 3 / 0 | no prior offsets (30 sweeps per sector) | 5 | 3 / 0 |

| Method | Posterior scope | Events | Mean leading probability before → after | Gap increased / decreased | Ties split | New singleton / empty support | Leaders changed / comparable |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| asced | candidate_list | 2,304 | 68.6% → 67.1% | 411 / 294 | 363 | 0 / 806 | 922 / 1,498 |
| asced | exact_planted_class | 192 | 71.5% → 57.6% | 28 / 54 | 26 | 0 / 0 | 144 / 192 |
| asced | exact_syndrome | 576 | 76.4% → 57.3% | 41 / 186 | 32 | 0 / 192 | 240 / 384 |
| beam | candidate_list | 3,645 | 63.0% → 76.0% | 1,383 / 415 | 1,219 | 46 / 201 | 2,154 / 3,444 |
| beam | exact_planted_class | 22 | 61.1% → 86.0% | 15 / 2 | 14 | 0 / 0 | 4 / 22 |
| beam | exact_syndrome | 22 | 29.0% → 59.3% | 16 / 0 | 16 | 0 / 0 | 6 / 22 |
| priortilt | candidate_list | 2,782 | 62.3% → 74.8% | 1,568 / 683 | 1,463 | 0 / 0 | 1,612 / 2,782 |
| priortilt | exact_planted_class | 52 | 58.8% → 61.7% | 13 / 6 | 12 | 0 / 0 | 13 / 52 |
| priortilt | exact_syndrome | 74 | 63.3% → 66.9% | 24 / 13 | 16 | 0 / 0 | 17 / 74 |

The [path posterior table](path-summary.csv) retains the breakdown by code, channel, rate, method, cohort and posterior scope, including the retained original mass. Proposal probability measures the full candidate for aSCED and the proposed binary sector projection for beam or PriorTilt. A proposal outside the support has probability zero under that path model. The full-syndrome, planted-class and list supports correspond respectively to conditioning on the syndrome alone, on syndrome and true class, and on membership in the retained list. Individual traversals and posterior snapshots remain in their corresponding run strata.

## Syndrome catalogues

Each catalogue starts with the smallest reported gaps. Filter on the certified bounds for an arbitrary cutoff. The logical label disambiguates classes that share a syndrome, and the physical error, leading representatives and corrections use the local I/X/Z/Y integer labels.

| Code | Channel | Physical p | Catalogue | Cutoff evidence | Manifest | Path evidence |
| --- | --- | ---: | --- | --- | --- | --- |
| 4d-toric | depolarizing | 3.0% | [Cases](../runs/4d-toric/4d-toric/depolarizing/0.02/syndromes.csv.gz) | [Curve](../runs/4d-toric/4d-toric/depolarizing/0.02/thresholds.csv.gz) | [Settings](../runs/4d-toric/4d-toric/depolarizing/0.02/manifest.json) | [Events](../runs/4d-toric/4d-toric/depolarizing/0.02/path_posteriors.jsonl.gz) |
| 4d-toric | depolarizing | 9.0% | [Cases](../runs/4d-toric/4d-toric/depolarizing/0.06/syndromes.csv.gz) | [Curve](../runs/4d-toric/4d-toric/depolarizing/0.06/thresholds.csv.gz) | [Settings](../runs/4d-toric/4d-toric/depolarizing/0.06/manifest.json) | [Events](../runs/4d-toric/4d-toric/depolarizing/0.06/path_posteriors.jsonl.gz) |
| 4d-toric | depolarizing | 15.0% | [Cases](../runs/4d-toric/4d-toric/depolarizing/0.1/syndromes.csv.gz) | [Curve](../runs/4d-toric/4d-toric/depolarizing/0.1/thresholds.csv.gz) | [Settings](../runs/4d-toric/4d-toric/depolarizing/0.1/manifest.json) | [Events](../runs/4d-toric/4d-toric/depolarizing/0.1/path_posteriors.jsonl.gz) |
| 4d-toric | x_bsc | 2.0% | [Cases](../runs/4d-toric/4d-toric/x_bsc/0.02/syndromes.csv.gz) | [Curve](../runs/4d-toric/4d-toric/x_bsc/0.02/thresholds.csv.gz) | [Settings](../runs/4d-toric/4d-toric/x_bsc/0.02/manifest.json) | [Events](../runs/4d-toric/4d-toric/x_bsc/0.02/path_posteriors.jsonl.gz) |
| 4d-toric | x_bsc | 6.0% | [Cases](../runs/4d-toric/4d-toric/x_bsc/0.06/syndromes.csv.gz) | [Curve](../runs/4d-toric/4d-toric/x_bsc/0.06/thresholds.csv.gz) | [Settings](../runs/4d-toric/4d-toric/x_bsc/0.06/manifest.json) | [Events](../runs/4d-toric/4d-toric/x_bsc/0.06/path_posteriors.jsonl.gz) |
| 4d-toric | x_bsc | 10.0% | [Cases](../runs/4d-toric/4d-toric/x_bsc/0.1/syndromes.csv.gz) | [Curve](../runs/4d-toric/4d-toric/x_bsc/0.1/thresholds.csv.gz) | [Settings](../runs/4d-toric/4d-toric/x_bsc/0.1/manifest.json) | [Events](../runs/4d-toric/4d-toric/x_bsc/0.1/path_posteriors.jsonl.gz) |
| a5 | depolarizing | 3.0% | [Cases](../runs/a5/a5/depolarizing/0.02/syndromes.csv.gz) | [Curve](../runs/a5/a5/depolarizing/0.02/thresholds.csv.gz) | [Settings](../runs/a5/a5/depolarizing/0.02/manifest.json) | [Events](../runs/a5/a5/depolarizing/0.02/path_posteriors.jsonl.gz) |
| a5 | depolarizing | 9.0% | [Cases](../runs/a5/a5/depolarizing/0.06/syndromes.csv.gz) | [Curve](../runs/a5/a5/depolarizing/0.06/thresholds.csv.gz) | [Settings](../runs/a5/a5/depolarizing/0.06/manifest.json) | [Events](../runs/a5/a5/depolarizing/0.06/path_posteriors.jsonl.gz) |
| a5 | depolarizing | 15.0% | [Cases](../runs/a5/a5/depolarizing/0.1/syndromes.csv.gz) | [Curve](../runs/a5/a5/depolarizing/0.1/thresholds.csv.gz) | [Settings](../runs/a5/a5/depolarizing/0.1/manifest.json) | [Events](../runs/a5/a5/depolarizing/0.1/path_posteriors.jsonl.gz) |
| a5 | x_bsc | 2.0% | [Cases](../runs/a5/a5/x_bsc/0.02/syndromes.csv.gz) | [Curve](../runs/a5/a5/x_bsc/0.02/thresholds.csv.gz) | [Settings](../runs/a5/a5/x_bsc/0.02/manifest.json) | [Events](../runs/a5/a5/x_bsc/0.02/path_posteriors.jsonl.gz) |
| a5 | x_bsc | 6.0% | [Cases](../runs/a5/a5/x_bsc/0.06/syndromes.csv.gz) | [Curve](../runs/a5/a5/x_bsc/0.06/thresholds.csv.gz) | [Settings](../runs/a5/a5/x_bsc/0.06/manifest.json) | [Events](../runs/a5/a5/x_bsc/0.06/path_posteriors.jsonl.gz) |
| a5 | x_bsc | 10.0% | [Cases](../runs/a5/a5/x_bsc/0.1/syndromes.csv.gz) | [Curve](../runs/a5/a5/x_bsc/0.1/thresholds.csv.gz) | [Settings](../runs/a5/a5/x_bsc/0.1/manifest.json) | [Events](../runs/a5/a5/x_bsc/0.1/path_posteriors.jsonl.gz) |
| b1 | depolarizing | 3.0% | [Cases](../runs/b1/b1/depolarizing/0.02/syndromes.csv.gz) | [Curve](../runs/b1/b1/depolarizing/0.02/thresholds.csv.gz) | [Settings](../runs/b1/b1/depolarizing/0.02/manifest.json) | [Events](../runs/b1/b1/depolarizing/0.02/path_posteriors.jsonl.gz) |
| b1 | depolarizing | 9.0% | [Cases](../runs/b1/b1/depolarizing/0.06/syndromes.csv.gz) | [Curve](../runs/b1/b1/depolarizing/0.06/thresholds.csv.gz) | [Settings](../runs/b1/b1/depolarizing/0.06/manifest.json) | [Events](../runs/b1/b1/depolarizing/0.06/path_posteriors.jsonl.gz) |
| b1 | depolarizing | 15.0% | [Cases](../runs/b1/b1/depolarizing/0.1/syndromes.csv.gz) | [Curve](../runs/b1/b1/depolarizing/0.1/thresholds.csv.gz) | [Settings](../runs/b1/b1/depolarizing/0.1/manifest.json) | [Events](../runs/b1/b1/depolarizing/0.1/path_posteriors.jsonl.gz) |
| b1 | x_bsc | 2.0% | [Cases](../runs/b1/b1/x_bsc/0.02/syndromes.csv.gz) | [Curve](../runs/b1/b1/x_bsc/0.02/thresholds.csv.gz) | [Settings](../runs/b1/b1/x_bsc/0.02/manifest.json) | [Events](../runs/b1/b1/x_bsc/0.02/path_posteriors.jsonl.gz) |
| b1 | x_bsc | 6.0% | [Cases](../runs/b1/b1/x_bsc/0.06/syndromes.csv.gz) | [Curve](../runs/b1/b1/x_bsc/0.06/thresholds.csv.gz) | [Settings](../runs/b1/b1/x_bsc/0.06/manifest.json) | [Events](../runs/b1/b1/x_bsc/0.06/path_posteriors.jsonl.gz) |
| b1 | x_bsc | 10.0% | [Cases](../runs/b1/b1/x_bsc/0.1/syndromes.csv.gz) | [Curve](../runs/b1/b1/x_bsc/0.1/thresholds.csv.gz) | [Settings](../runs/b1/b1/x_bsc/0.1/manifest.json) | [Events](../runs/b1/b1/x_bsc/0.1/path_posteriors.jsonl.gz) |
| bb108 | depolarizing | 3.0% | [Cases](../runs/bb108/bb108/depolarizing/0.02/syndromes.csv.gz) | [Curve](../runs/bb108/bb108/depolarizing/0.02/thresholds.csv.gz) | [Settings](../runs/bb108/bb108/depolarizing/0.02/manifest.json) | [Events](../runs/bb108/bb108/depolarizing/0.02/path_posteriors.jsonl.gz) |
| bb108 | depolarizing | 9.0% | [Cases](../runs/bb108/bb108/depolarizing/0.06/syndromes.csv.gz) | [Curve](../runs/bb108/bb108/depolarizing/0.06/thresholds.csv.gz) | [Settings](../runs/bb108/bb108/depolarizing/0.06/manifest.json) | [Events](../runs/bb108/bb108/depolarizing/0.06/path_posteriors.jsonl.gz) |
| bb108 | depolarizing | 15.0% | [Cases](../runs/bb108/bb108/depolarizing/0.1/syndromes.csv.gz) | [Curve](../runs/bb108/bb108/depolarizing/0.1/thresholds.csv.gz) | [Settings](../runs/bb108/bb108/depolarizing/0.1/manifest.json) | [Events](../runs/bb108/bb108/depolarizing/0.1/path_posteriors.jsonl.gz) |
| bb108 | x_bsc | 2.0% | [Cases](../runs/bb108/bb108/x_bsc/0.02/syndromes.csv.gz) | [Curve](../runs/bb108/bb108/x_bsc/0.02/thresholds.csv.gz) | [Settings](../runs/bb108/bb108/x_bsc/0.02/manifest.json) | [Events](../runs/bb108/bb108/x_bsc/0.02/path_posteriors.jsonl.gz) |
| bb108 | x_bsc | 6.0% | [Cases](../runs/bb108/bb108/x_bsc/0.06/syndromes.csv.gz) | [Curve](../runs/bb108/bb108/x_bsc/0.06/thresholds.csv.gz) | [Settings](../runs/bb108/bb108/x_bsc/0.06/manifest.json) | [Events](../runs/bb108/bb108/x_bsc/0.06/path_posteriors.jsonl.gz) |
| bb108 | x_bsc | 10.0% | [Cases](../runs/bb108/bb108/x_bsc/0.1/syndromes.csv.gz) | [Curve](../runs/bb108/bb108/x_bsc/0.1/thresholds.csv.gz) | [Settings](../runs/bb108/bb108/x_bsc/0.1/manifest.json) | [Events](../runs/bb108/bb108/x_bsc/0.1/path_posteriors.jsonl.gz) |
| bb72 | depolarizing | 3.0% | [Cases](../runs/bb72/bb72/depolarizing/0.02/syndromes.csv.gz) | [Curve](../runs/bb72/bb72/depolarizing/0.02/thresholds.csv.gz) | [Settings](../runs/bb72/bb72/depolarizing/0.02/manifest.json) | [Events](../runs/bb72/bb72/depolarizing/0.02/path_posteriors.jsonl.gz) |
| bb72 | depolarizing | 9.0% | [Cases](../runs/bb72/bb72/depolarizing/0.06/syndromes.csv.gz) | [Curve](../runs/bb72/bb72/depolarizing/0.06/thresholds.csv.gz) | [Settings](../runs/bb72/bb72/depolarizing/0.06/manifest.json) | [Events](../runs/bb72/bb72/depolarizing/0.06/path_posteriors.jsonl.gz) |
| bb72 | depolarizing | 15.0% | [Cases](../runs/bb72/bb72/depolarizing/0.1/syndromes.csv.gz) | [Curve](../runs/bb72/bb72/depolarizing/0.1/thresholds.csv.gz) | [Settings](../runs/bb72/bb72/depolarizing/0.1/manifest.json) | [Events](../runs/bb72/bb72/depolarizing/0.1/path_posteriors.jsonl.gz) |
| bb72 | x_bsc | 2.0% | [Cases](../runs/bb72/bb72/x_bsc/0.02/syndromes.csv.gz) | [Curve](../runs/bb72/bb72/x_bsc/0.02/thresholds.csv.gz) | [Settings](../runs/bb72/bb72/x_bsc/0.02/manifest.json) | [Events](../runs/bb72/bb72/x_bsc/0.02/path_posteriors.jsonl.gz) |
| bb72 | x_bsc | 6.0% | [Cases](../runs/bb72/bb72/x_bsc/0.06/syndromes.csv.gz) | [Curve](../runs/bb72/bb72/x_bsc/0.06/thresholds.csv.gz) | [Settings](../runs/bb72/bb72/x_bsc/0.06/manifest.json) | [Events](../runs/bb72/bb72/x_bsc/0.06/path_posteriors.jsonl.gz) |
| bb72 | x_bsc | 10.0% | [Cases](../runs/bb72/bb72/x_bsc/0.1/syndromes.csv.gz) | [Curve](../runs/bb72/bb72/x_bsc/0.1/thresholds.csv.gz) | [Settings](../runs/bb72/bb72/x_bsc/0.1/manifest.json) | [Events](../runs/bb72/bb72/x_bsc/0.1/path_posteriors.jsonl.gz) |
| color | depolarizing | 3.0% | [Cases](../runs/color/color/depolarizing/0.02/syndromes.csv.gz) | [Curve](../runs/color/color/depolarizing/0.02/thresholds.csv.gz) | [Settings](../runs/color/color/depolarizing/0.02/manifest.json) | [Events](../runs/color/color/depolarizing/0.02/path_posteriors.jsonl.gz) |
| color | depolarizing | 9.0% | [Cases](../runs/color/color/depolarizing/0.06/syndromes.csv.gz) | [Curve](../runs/color/color/depolarizing/0.06/thresholds.csv.gz) | [Settings](../runs/color/color/depolarizing/0.06/manifest.json) | [Events](../runs/color/color/depolarizing/0.06/path_posteriors.jsonl.gz) |
| color | depolarizing | 15.0% | [Cases](../runs/color/color/depolarizing/0.1/syndromes.csv.gz) | [Curve](../runs/color/color/depolarizing/0.1/thresholds.csv.gz) | [Settings](../runs/color/color/depolarizing/0.1/manifest.json) | [Events](../runs/color/color/depolarizing/0.1/path_posteriors.jsonl.gz) |
| color | x_bsc | 2.0% | [Cases](../runs/color/color/x_bsc/0.02/syndromes.csv.gz) | [Curve](../runs/color/color/x_bsc/0.02/thresholds.csv.gz) | [Settings](../runs/color/color/x_bsc/0.02/manifest.json) | [Events](../runs/color/color/x_bsc/0.02/path_posteriors.jsonl.gz) |
| color | x_bsc | 6.0% | [Cases](../runs/color/color/x_bsc/0.06/syndromes.csv.gz) | [Curve](../runs/color/color/x_bsc/0.06/thresholds.csv.gz) | [Settings](../runs/color/color/x_bsc/0.06/manifest.json) | [Events](../runs/color/color/x_bsc/0.06/path_posteriors.jsonl.gz) |
| color | x_bsc | 10.0% | [Cases](../runs/color/color/x_bsc/0.1/syndromes.csv.gz) | [Curve](../runs/color/color/x_bsc/0.1/thresholds.csv.gz) | [Settings](../runs/color/color/x_bsc/0.1/manifest.json) | [Events](../runs/color/color/x_bsc/0.1/path_posteriors.jsonl.gz) |
| gross | depolarizing | 3.0% | [Cases](../runs/gross/gross/depolarizing/0.02/syndromes.csv.gz) | [Curve](../runs/gross/gross/depolarizing/0.02/thresholds.csv.gz) | [Settings](../runs/gross/gross/depolarizing/0.02/manifest.json) | [Events](../runs/gross/gross/depolarizing/0.02/path_posteriors.jsonl.gz) |
| gross | depolarizing | 9.0% | [Cases](../runs/gross/gross/depolarizing/0.06/syndromes.csv.gz) | [Curve](../runs/gross/gross/depolarizing/0.06/thresholds.csv.gz) | [Settings](../runs/gross/gross/depolarizing/0.06/manifest.json) | [Events](../runs/gross/gross/depolarizing/0.06/path_posteriors.jsonl.gz) |
| gross | depolarizing | 15.0% | [Cases](../runs/gross/gross/depolarizing/0.1/syndromes.csv.gz) | [Curve](../runs/gross/gross/depolarizing/0.1/thresholds.csv.gz) | [Settings](../runs/gross/gross/depolarizing/0.1/manifest.json) | [Events](../runs/gross/gross/depolarizing/0.1/path_posteriors.jsonl.gz) |
| gross | x_bsc | 2.0% | [Cases](../runs/gross/gross/x_bsc/0.02/syndromes.csv.gz) | [Curve](../runs/gross/gross/x_bsc/0.02/thresholds.csv.gz) | [Settings](../runs/gross/gross/x_bsc/0.02/manifest.json) | [Events](../runs/gross/gross/x_bsc/0.02/path_posteriors.jsonl.gz) |
| gross | x_bsc | 6.0% | [Cases](../runs/gross/gross/x_bsc/0.06/syndromes.csv.gz) | [Curve](../runs/gross/gross/x_bsc/0.06/thresholds.csv.gz) | [Settings](../runs/gross/gross/x_bsc/0.06/manifest.json) | [Events](../runs/gross/gross/x_bsc/0.06/path_posteriors.jsonl.gz) |
| gross | x_bsc | 10.0% | [Cases](../runs/gross/gross/x_bsc/0.1/syndromes.csv.gz) | [Curve](../runs/gross/gross/x_bsc/0.1/thresholds.csv.gz) | [Settings](../runs/gross/gross/x_bsc/0.1/manifest.json) | [Events](../runs/gross/gross/x_bsc/0.1/path_posteriors.jsonl.gz) |
| hgp225 | depolarizing | 3.0% | [Cases](../runs/hgp225/hgp225/depolarizing/0.02/syndromes.csv.gz) | [Curve](../runs/hgp225/hgp225/depolarizing/0.02/thresholds.csv.gz) | [Settings](../runs/hgp225/hgp225/depolarizing/0.02/manifest.json) | [Events](../runs/hgp225/hgp225/depolarizing/0.02/path_posteriors.jsonl.gz) |
| hgp225 | depolarizing | 9.0% | [Cases](../runs/hgp225/hgp225/depolarizing/0.06/syndromes.csv.gz) | [Curve](../runs/hgp225/hgp225/depolarizing/0.06/thresholds.csv.gz) | [Settings](../runs/hgp225/hgp225/depolarizing/0.06/manifest.json) | [Events](../runs/hgp225/hgp225/depolarizing/0.06/path_posteriors.jsonl.gz) |
| hgp225 | depolarizing | 15.0% | [Cases](../runs/hgp225/hgp225/depolarizing/0.1/syndromes.csv.gz) | [Curve](../runs/hgp225/hgp225/depolarizing/0.1/thresholds.csv.gz) | [Settings](../runs/hgp225/hgp225/depolarizing/0.1/manifest.json) | [Events](../runs/hgp225/hgp225/depolarizing/0.1/path_posteriors.jsonl.gz) |
| hgp225 | x_bsc | 2.0% | [Cases](../runs/hgp225/hgp225/x_bsc/0.02/syndromes.csv.gz) | [Curve](../runs/hgp225/hgp225/x_bsc/0.02/thresholds.csv.gz) | [Settings](../runs/hgp225/hgp225/x_bsc/0.02/manifest.json) | [Events](../runs/hgp225/hgp225/x_bsc/0.02/path_posteriors.jsonl.gz) |
| hgp225 | x_bsc | 6.0% | [Cases](../runs/hgp225/hgp225/x_bsc/0.06/syndromes.csv.gz) | [Curve](../runs/hgp225/hgp225/x_bsc/0.06/thresholds.csv.gz) | [Settings](../runs/hgp225/hgp225/x_bsc/0.06/manifest.json) | [Events](../runs/hgp225/hgp225/x_bsc/0.06/path_posteriors.jsonl.gz) |
| hgp225 | x_bsc | 10.0% | [Cases](../runs/hgp225/hgp225/x_bsc/0.1/syndromes.csv.gz) | [Curve](../runs/hgp225/hgp225/x_bsc/0.1/thresholds.csv.gz) | [Settings](../runs/hgp225/hgp225/x_bsc/0.1/manifest.json) | [Events](../runs/hgp225/hgp225/x_bsc/0.1/path_posteriors.jsonl.gz) |
| lp-tanner | depolarizing | 3.0% | [Cases](../runs/lp-tanner/lp-tanner/depolarizing/0.02/syndromes.csv.gz) | [Curve](../runs/lp-tanner/lp-tanner/depolarizing/0.02/thresholds.csv.gz) | [Settings](../runs/lp-tanner/lp-tanner/depolarizing/0.02/manifest.json) | [Events](../runs/lp-tanner/lp-tanner/depolarizing/0.02/path_posteriors.jsonl.gz) |
| lp-tanner | depolarizing | 9.0% | [Cases](../runs/lp-tanner/lp-tanner/depolarizing/0.06/syndromes.csv.gz) | [Curve](../runs/lp-tanner/lp-tanner/depolarizing/0.06/thresholds.csv.gz) | [Settings](../runs/lp-tanner/lp-tanner/depolarizing/0.06/manifest.json) | [Events](../runs/lp-tanner/lp-tanner/depolarizing/0.06/path_posteriors.jsonl.gz) |
| lp-tanner | depolarizing | 15.0% | [Cases](../runs/lp-tanner/lp-tanner/depolarizing/0.1/syndromes.csv.gz) | [Curve](../runs/lp-tanner/lp-tanner/depolarizing/0.1/thresholds.csv.gz) | [Settings](../runs/lp-tanner/lp-tanner/depolarizing/0.1/manifest.json) | [Events](../runs/lp-tanner/lp-tanner/depolarizing/0.1/path_posteriors.jsonl.gz) |
| lp-tanner | x_bsc | 2.0% | [Cases](../runs/lp-tanner/lp-tanner/x_bsc/0.02/syndromes.csv.gz) | [Curve](../runs/lp-tanner/lp-tanner/x_bsc/0.02/thresholds.csv.gz) | [Settings](../runs/lp-tanner/lp-tanner/x_bsc/0.02/manifest.json) | [Events](../runs/lp-tanner/lp-tanner/x_bsc/0.02/path_posteriors.jsonl.gz) |
| lp-tanner | x_bsc | 6.0% | [Cases](../runs/lp-tanner/lp-tanner/x_bsc/0.06/syndromes.csv.gz) | [Curve](../runs/lp-tanner/lp-tanner/x_bsc/0.06/thresholds.csv.gz) | [Settings](../runs/lp-tanner/lp-tanner/x_bsc/0.06/manifest.json) | [Events](../runs/lp-tanner/lp-tanner/x_bsc/0.06/path_posteriors.jsonl.gz) |
| lp-tanner | x_bsc | 10.0% | [Cases](../runs/lp-tanner/lp-tanner/x_bsc/0.1/syndromes.csv.gz) | [Curve](../runs/lp-tanner/lp-tanner/x_bsc/0.1/thresholds.csv.gz) | [Settings](../runs/lp-tanner/lp-tanner/x_bsc/0.1/manifest.json) | [Events](../runs/lp-tanner/lp-tanner/x_bsc/0.1/path_posteriors.jsonl.gz) |
| surface | depolarizing | 3.0% | [Cases](../runs/surface/surface/depolarizing/0.02/syndromes.csv.gz) | [Curve](../runs/surface/surface/depolarizing/0.02/thresholds.csv.gz) | [Settings](../runs/surface/surface/depolarizing/0.02/manifest.json) | [Events](../runs/surface/surface/depolarizing/0.02/path_posteriors.jsonl.gz) |
| surface | depolarizing | 9.0% | [Cases](../runs/surface/surface/depolarizing/0.06/syndromes.csv.gz) | [Curve](../runs/surface/surface/depolarizing/0.06/thresholds.csv.gz) | [Settings](../runs/surface/surface/depolarizing/0.06/manifest.json) | [Events](../runs/surface/surface/depolarizing/0.06/path_posteriors.jsonl.gz) |
| surface | depolarizing | 15.0% | [Cases](../runs/surface/surface/depolarizing/0.1/syndromes.csv.gz) | [Curve](../runs/surface/surface/depolarizing/0.1/thresholds.csv.gz) | [Settings](../runs/surface/surface/depolarizing/0.1/manifest.json) | [Events](../runs/surface/surface/depolarizing/0.1/path_posteriors.jsonl.gz) |
| surface | x_bsc | 2.0% | [Cases](../runs/surface/surface/x_bsc/0.02/syndromes.csv.gz) | [Curve](../runs/surface/surface/x_bsc/0.02/thresholds.csv.gz) | [Settings](../runs/surface/surface/x_bsc/0.02/manifest.json) | [Events](../runs/surface/surface/x_bsc/0.02/path_posteriors.jsonl.gz) |
| surface | x_bsc | 6.0% | [Cases](../runs/surface/surface/x_bsc/0.06/syndromes.csv.gz) | [Curve](../runs/surface/surface/x_bsc/0.06/thresholds.csv.gz) | [Settings](../runs/surface/surface/x_bsc/0.06/manifest.json) | [Events](../runs/surface/surface/x_bsc/0.06/path_posteriors.jsonl.gz) |
| surface | x_bsc | 10.0% | [Cases](../runs/surface/surface/x_bsc/0.1/syndromes.csv.gz) | [Curve](../runs/surface/surface/x_bsc/0.1/thresholds.csv.gz) | [Settings](../runs/surface/surface/x_bsc/0.1/manifest.json) | [Events](../runs/surface/surface/x_bsc/0.1/path_posteriors.jsonl.gz) |

## Analysis files

- [Decoder rates, uncertainty and tuning choices](decoder-summary.csv)
- [Paired outcome comparisons](paired-summary.csv)
- [All realized cutoffs and confusion counts](cutoff-summary.csv)
- [Average precision and certification coverage](ranking-summary.csv)
- [Gap distributions](gap-distribution.csv)
- [Source and run identities](summary.json)
- [Exact logical posterior summaries](posterior-certainty.csv)
- [Paired outcome and path activation summaries](path-trial-summary.csv)
- [Decoder path posterior summaries](path-summary.csv)
- [Individual path-event probabilities](path-event-probabilities.csv.gz)

## Algorithm references

- Split beliefs and logical-class decoding. [Poulin and Chung](https://arxiv.org/abs/0801.1241)
- Symmetric stabilizer trapping sets. [Raveendran and Vasić](https://arxiv.org/abs/2012.15297)
- Beam-decoder architecture. [Ye et al.](https://arxiv.org/abs/2512.07057)
- Augmented check construction and virtual syndrome paths. [Wursthorn et al.](https://arxiv.org/abs/2605.06547)
- Transient prior perturbations. [PriorTilt](https://arxiv.org/abs/2611.13373)
