## Fresh IID outcomes

| Policy | Second corrections | Lighter | Lighter in another class | Rescues/regressions | Gain (pp) | Extra edge work | Active p95 extra sweeps |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Same round | 2422 | 187 | 102 | 59/3 | +0.096 | 0.98% | 14.8 |
| Second on the frontier | 3329 | 372 | 259 | 121/13 | +0.185 | 2.06% | 31.8 |
| Frontier, depth ≥2 | 1774 | 293 | 206 | 93/12 | +0.139 | 1.35% | 32.3 |
| Frontier, cap 4 | 2096 | 157 | 89 | 53/2 | +0.087 | 0.58% | 4.0 |
| Frontier, cap 8 | 2573 | 215 | 129 | 68/4 | +0.110 | 1.00% | 8.0 |
| Frontier, cap 16 | 3031 | 349 | 242 | 118/12 | +0.182 | 1.53% | 15.9 |
| Frontier, cap 8, depth ≥2 | 1272 | 159 | 92 | 47/3 | +0.075 | 0.71% | 8.0 |
| Frontier, cap 16, depth ≥2 | 1600 | 272 | 190 | 91/11 | +0.137 | 1.06% | 15.9 |
| Sibling, cap 4 | 2185 | 146 | 73 | 45/2 | +0.074 | 0.59% | 4.0 |
| Sibling, cap 8 | 2519 | 184 | 96 | 51/5 | +0.079 | 1.00% | 8.0 |
| Sibling, cap 16 | 2862 | 237 | 136 | 73/8 | +0.111 | 1.67% | 15.9 |
| Branch, cap 4 | 677 | 64 | 42 | 24/3 | +0.036 | 0.46% | 4.0 |
| Branch, cap 8 | 923 | 87 | 54 | 29/4 | +0.043 | 0.84% | 8.0 |
| Branch, cap 16 | 1169 | 122 | 77 | 41/7 | +0.058 | 1.46% | 16.0 |
| Opposite root, cap 4 | 1185 | 45 | 25 | 17/0 | +0.029 | 0.68% | 4.0 |
| Opposite root, cap 8 | 1585 | 112 | 61 | 45/4 | +0.070 | 1.27% | 8.0 |
| Opposite root, cap 16 | 2023 | 217 | 119 | 76/6 | +0.120 | 2.24% | 16.0 |
| Opposite root, cap 8, depth ≥2 | 369 | 66 | 35 | 30/1 | +0.050 | 0.99% | 8.0 |
| Opposite root, cap 16, depth ≥2 | 701 | 152 | 79 | 52/3 | +0.084 | 1.78% | 16.0 |

## Code inventory and results

| Code | Shots | Split hits | Baseline LER | Frontier | Frontier 16, depth ≥2 | Root 16, depth ≥2 | Frontier 16 edge work | Root 16 edge work |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Steane color [[7,1,3]] | 6144 | 0 | 9.77% | 0/0 | 0/0 | 0/0 | 0.00% | 0.00% |
| Periodic surface [[18,2,3]] | 6144 | 831 | 10.79% | 25/8 | 25/8 | 0/0 | 3.72% | 5.50% |
| BB72 [[72,12,6]] | 6144 | 32 | 59.23% | 0/0 | 0/0 | 3/0 | 0.13% | 0.13% |
| 4D toric L=2 [[96,6,4]] | 6144 | 1353 | 60.27% | 61/3 | 40/3 | 42/2 | 3.88% | 5.80% |
| BB108 [[108,8,10]] | 6144 | 20 | 68.15% | 0/0 | 0/0 | 0/0 | 0.02% | 0.03% |
| Gross [[144,12,12]] | 6144 | 45 | 72.54% | 0/0 | 0/0 | 0/0 | 0.08% | 0.07% |
| A5 [[180,10]] | 6144 | 57 | 83.58% | 0/0 | 0/0 | 0/0 | 0.14% | 0.17% |
| HGP225 [[225,29]] | 6144 | 1529 | 92.06% | 31/2 | 22/0 | 3/0 | 2.08% | 5.51% |
| 4D toric L=3 [[486,6,9]] | 3072 | 501 | 50.62% | 4/0 | 4/0 | 4/1 | 2.24% | 3.52% |
| B1 [[882,24]] | 3072 | 388 | 82.52% | 0/0 | 0/0 | 0/0 | 1.94% | 2.54% |
| LP Tanner [[1054,140,20]] | 3072 | 12 | 99.41% | 0/0 | 0/0 | 0/0 | 0.08% | 0.08% |

## Where the first correction converged

| First-valid depth | Shots | Policy | Second corrections | Equal weight, different class | Lighter | Rescues/regressions | Extra edge work within depth |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Root split | 1905 | Sibling, cap 8 | 1216 | 348 | 46 | 15/3 | 36.55% |
| Root split | 1905 | Opposite root, cap 8 | 1216 | 348 | 46 | 15/3 | 36.55% |
| Root split | 1905 | Opposite root, cap 16 | 1322 | 363 | 65 | 24/3 | 60.18% |
| Root split | 1905 | Branch, cap 16 | 0 | 0 | 0 | 0/0 | 0.00% |
| Root split | 1905 | Same round | 1049 | 315 | 28 | 11/0 | 11.28% |
| Root split | 1905 | Frontier, cap 16 | 1431 | 391 | 77 | 27/1 | 60.57% |
| Root split | 1905 | Second on the frontier | 1555 | 410 | 79 | 28/1 | 92.96% |
| Branch split | 1490 | Sibling, cap 8 | 678 | 344 | 50 | 22/2 | 22.09% |
| Branch split | 1490 | Opposite root, cap 8 | 292 | 45 | 32 | 17/1 | 28.06% |
| Branch split | 1490 | Opposite root, cap 16 | 421 | 62 | 61 | 26/2 | 49.84% |
| Branch split | 1490 | Branch, cap 16 | 793 | 364 | 65 | 29/3 | 37.37% |
| Branch split | 1490 | Same round | 690 | 379 | 54 | 26/3 | 27.58% |
| Branch split | 1490 | Frontier, cap 16 | 917 | 417 | 167 | 69/11 | 38.50% |
| Branch split | 1490 | Second on the frontier | 1091 | 441 | 188 | 71/12 | 57.08% |
| Final supported split | 1373 | Sibling, cap 8 | 625 | 304 | 88 | 14/0 | 11.68% |
| Final supported split | 1373 | Opposite root, cap 8 | 77 | 10 | 34 | 13/0 | 17.00% |
| Final supported split | 1373 | Opposite root, cap 16 | 280 | 19 | 91 | 26/1 | 30.92% |
| Final supported split | 1373 | Branch, cap 16 | 376 | 47 | 57 | 12/4 | 27.08% |
| Final supported split | 1373 | Same round | 683 | 373 | 105 | 22/0 | 14.47% |
| Final supported split | 1373 | Frontier, cap 16 | 683 | 373 | 105 | 22/0 | 14.47% |
| Final supported split | 1373 | Second on the frontier | 683 | 373 | 105 | 22/0 | 14.47% |

## Exhaustive small-code experiment

| Code | Noise | Syndromes | Policy | Baseline LER | New LER | Gain (pp) | Extra edge work | Class improves/worsens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| color | 0.04 | 8 | Second on the frontier | 5.5446% | 5.5446% | +0.000 | 0.00% | 0/0 |
| color | 0.04 | 8 | Frontier, cap 16, depth ≥2 | 5.5446% | 5.5446% | +0.000 | 0.00% | 0/0 |
| color | 0.06 | 8 | Second on the frontier | 9.1065% | 9.1065% | +0.000 | 0.00% | 0/0 |
| color | 0.06 | 8 | Frontier, cap 16, depth ≥2 | 9.1065% | 9.1065% | +0.000 | 0.00% | 0/0 |
| color | 0.09 | 8 | Second on the frontier | 14.8795% | 14.8795% | +0.000 | 0.00% | 0/0 |
| color | 0.09 | 8 | Frontier, cap 16, depth ≥2 | 14.8795% | 14.8795% | +0.000 | 0.00% | 0/0 |
| surface | 0.04 | 256 | Second on the frontier | 3.9347% | 3.8685% | +0.066 | 10.06% | 12/1 |
| surface | 0.04 | 256 | Frontier, cap 16, depth ≥2 | 3.9347% | 3.8677% | +0.067 | 1.34% | 12/0 |
| surface | 0.06 | 256 | Second on the frontier | 8.9905% | 8.8476% | +0.143 | 14.70% | 12/1 |
| surface | 0.06 | 256 | Frontier, cap 16, depth ≥2 | 8.9905% | 8.8450% | +0.145 | 2.50% | 12/0 |
| surface | 0.09 | 256 | Second on the frontier | 19.1656% | 18.9302% | +0.235 | 19.02% | 12/1 |
| surface | 0.09 | 256 | Frontier, cap 16, depth ≥2 | 19.1656% | 18.9225% | +0.243 | 3.98% | 12/0 |

## Independent validation seed

| Code | Noise | Shots | Policy | Rescues/regressions | Gain (pp) | Extra edge work |
| --- | --- | --- | --- | --- | --- | --- |
| surface | 0.04 | 8192 | Frontier, cap 16, depth ≥2 | 8/3 | +0.061 | 1.32% |
| surface | 0.04 | 8192 | Opposite root, cap 8, depth ≥2 | 0/0 | +0.000 | 1.11% |
| surface | 0.04 | 8192 | Opposite root, cap 16, depth ≥2 | 0/0 | +0.000 | 2.22% |
| surface | 0.06 | 8192 | Frontier, cap 16, depth ≥2 | 22/8 | +0.171 | 2.82% |
| surface | 0.06 | 8192 | Opposite root, cap 8, depth ≥2 | 0/0 | +0.000 | 2.31% |
| surface | 0.06 | 8192 | Opposite root, cap 16, depth ≥2 | 0/0 | +0.000 | 4.61% |
| surface | 0.09 | 8192 | Frontier, cap 16, depth ≥2 | 31/19 | +0.146 | 3.94% |
| surface | 0.09 | 8192 | Opposite root, cap 8, depth ≥2 | 0/0 | +0.000 | 3.25% |
| surface | 0.09 | 8192 | Opposite root, cap 16, depth ≥2 | 0/0 | +0.000 | 6.50% |
| surface | all | 24576 | Frontier, cap 16, depth ≥2 | 61/30 | +0.126 | 3.02% |
| surface | all | 24576 | Opposite root, cap 8, depth ≥2 | 0/0 | +0.000 | 2.49% |
| surface | all | 24576 | Opposite root, cap 16, depth ≥2 | 0/0 | +0.000 | 4.98% |
| bb72 | 0.04 | 8192 | Frontier, cap 16, depth ≥2 | 2/0 | +0.024 | 0.37% |
| bb72 | 0.04 | 8192 | Opposite root, cap 8, depth ≥2 | 2/0 | +0.024 | 0.25% |
| bb72 | 0.04 | 8192 | Opposite root, cap 16, depth ≥2 | 5/0 | +0.061 | 0.48% |
| bb72 | 0.06 | 8192 | Frontier, cap 16, depth ≥2 | 0/0 | +0.000 | 0.12% |
| bb72 | 0.06 | 8192 | Opposite root, cap 8, depth ≥2 | 3/0 | +0.037 | 0.09% |
| bb72 | 0.06 | 8192 | Opposite root, cap 16, depth ≥2 | 3/0 | +0.037 | 0.17% |
| bb72 | 0.09 | 8192 | Frontier, cap 16, depth ≥2 | 0/0 | +0.000 | 0.08% |
| bb72 | 0.09 | 8192 | Opposite root, cap 8, depth ≥2 | 2/0 | +0.024 | 0.05% |
| bb72 | 0.09 | 8192 | Opposite root, cap 16, depth ≥2 | 2/0 | +0.024 | 0.10% |
| bb72 | all | 24576 | Frontier, cap 16, depth ≥2 | 2/0 | +0.008 | 0.14% |
| bb72 | all | 24576 | Opposite root, cap 8, depth ≥2 | 7/0 | +0.028 | 0.10% |
| bb72 | all | 24576 | Opposite root, cap 16, depth ≥2 | 10/0 | +0.041 | 0.19% |

## Degeneracy annotations and witnessed paths

| Cohort | Same-class gap | Shots | Split hits | Policy | Second corrections | Lighter | Rescues/regressions |
| --- | --- | --- | --- | --- | --- | --- | --- |
| archive | exact_tie | 277 | 153 | Frontier, cap 16, depth ≥2 | 9 | 6 | 2/0 |
| archive | exact_tie | 277 | 153 | Opposite root, cap 16, depth ≥2 | 0 | 0 | 0/0 |
| archive | exact_positive | 2054 | 7 | Frontier, cap 16, depth ≥2 | 0 | 0 | 0/0 |
| archive | exact_positive | 2054 | 7 | Opposite root, cap 16, depth ≥2 | 0 | 0 | 0/0 |
| archive | bounded_positive | 1017 | 48 | Frontier, cap 16, depth ≥2 | 24 | 3 | 3/0 |
| archive | bounded_positive | 1017 | 48 | Opposite root, cap 16, depth ≥2 | 20 | 2 | 1/0 |
| archive | unresolved | 7404 | 641 | Frontier, cap 16, depth ≥2 | 244 | 31 | 7/4 |
| archive | unresolved | 7404 | 641 | Opposite root, cap 16, depth ≥2 | 109 | 32 | 12/4 |
| tie | exact_tie | 293 | 146 | Frontier, cap 16, depth ≥2 | 64 | 1 | 0/1 |
| tie | exact_tie | 293 | 146 | Opposite root, cap 16, depth ≥2 | 58 | 0 | 0/0 |

First converged split on certified tied witnesses

| Cohort | Depth | Neither survives | One survives | Both survive | Median absolute factorized log odds, both survive |
| --- | --- | --- | --- | --- | --- |
| archive | 1 | 14 | 103 | 24 | 4.63 |
| archive | 2 | 8 | 1 | 1 | 71.1 |
| archive | 3 | 2 | 0 | 0 | — |
| tie | 1 | 1 | 50 | 7 | 5.5 |
| tie | 2 | 3 | 74 | 0 | — |
| tie | 3 | 1 | 10 | 0 | — |

## Exact normalized examples

| Case | Comparison | Correction | Weight | Branch mass | Physical given syndrome | Physical given branch | Class given syndrome | Class given branch |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| surface 6% #0 | equal weight cross class | first | 3 | 55.594% | 34.075% | 61.293% | 36.610% | 64.829% |
| surface 6% #0 | equal weight cross class | other | 3 | 44.406% | 34.075% | 76.736% | 36.610% | 78.642% |
| surface 6% #96 | rescue | first | 4 | 1.424% | 1.234% | 86.706% | 12.497% | 88.148% |
| surface 6% #96 | rescue | other | 3 | 24.803% | 19.340% | 77.977% | 39.961% | 78.944% |
| surface 6% #1109 | regression | first | 4 | 1.424% | 1.234% | 86.706% | 12.497% | 88.148% |
| surface 6% #1109 | regression | other | 3 | 24.709% | 19.340% | 78.273% | 39.961% | 78.924% |
| surface 9% #14 | equal weight cross class | first | 3 | 58.031% | 27.576% | 47.520% | 32.600% | 54.206% |
| surface 9% #14 | equal weight cross class | other | 3 | 41.969% | 27.576% | 65.707% | 32.600% | 69.710% |
| surface 9% #340 | rescue | first | 4 | 2.100% | 1.656% | 78.874% | 17.063% | 82.113% |
| surface 9% #340 | rescue | other | 3 | 24.323% | 16.747% | 68.854% | 36.217% | 70.268% |
| surface 9% #525 | regression | first | 4 | 2.100% | 1.656% | 78.874% | 17.063% | 82.113% |
| surface 9% #525 | regression | other | 3 | 24.323% | 16.747% | 68.854% | 36.217% | 70.268% |
| bb72 6% #104 | rescue | first | 5 | 0.407% | 0.199% | 48.789% | 0.199% | 48.798% |
| bb72 6% #104 | rescue | other | 3 | 99.387% | 48.760% | 49.060% | 48.767% | 49.068% |
| bb72 9% #532 | equal weight cross class | first | 5 | 35.660% | 27.916% | 78.284% | 29.043% | 80.645% |
| bb72 9% #532 | equal weight cross class | other | 5 | 64.340% | 27.916% | 43.388% | 28.233% | 43.873% |
