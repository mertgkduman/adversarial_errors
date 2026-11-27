# Native Beam solution quotas and branch-gated search

We replayed 107,520 X-only code-capacity IID shots on 11 code instances at 4%, 6%, and 9%, including the 49,152-shot BB72 and periodic-surface holdout. We also replayed 10,752 IID observations with posterior-gap annotations and 293 certified stress cases. The authors’ released C++ used our width-two, three-depth geometry, ten initial sweeps, and five per newly visited branch. The paper's circuit-level comparison uses a wider and deeper tree. At physical rate 0.001 on gross BB, it reports about 17× lower logical error rate than BP-OSD for quota 32 and 7× for the matching quota-one width-64 configuration. [Paper and reported simulations](https://arxiv.org/html/2512.07057v2)

## How the policies work

| Decision | Native solution quota | Branch-gated search |
| --- | --- | --- |
| When to continue | The target stays active after every first hit, including an unmasked BP hit, which counts toward the target. | The first hit's depth triggers a stop or more work. Depth zero is unmasked BP, depth one is the first masked split, and higher depths are branch or leaf splits. |
| Which path to explore | Continue along the score-ranked frontier. Successful paths stay eligible. The release tries to skip the child whose pin agrees with a known correction. | The matched gate uses that same frontier whenever the depth qualifies. The earlier directed variants can warm-resume the immediate sibling or the opposite root, including a saved state the frontier may no longer contain. |
| When to stop | Stop at the quota or the round limit. | The bounded gate also checks an extra edge-update budget before each sweep after the first hit. |
| Which correction to return | Keep the lowest prior-weight result found. | Compare the first hit to any alternative found. Under homogeneous X-only priors, the weight rule is the same for both policies, and a tie retains the first correction. |

The paper treats collected corrections as a set. The released C++ increments a counter on each reported convergence. After unmasked BP succeeds, the release reads the bit used to skip a child from a zeroed scratch vector. The unmasked correction lives in another vector. If the selected bit in the unmasked correction is one, the implementation can skip the wrong child and count the same vector again. Our native runs also reproduce the zero-syndrome shortcut from the public Python adapter. [Released C++](https://github.com/ionq-publications/beamsearchdecoder/blob/5100dc0520672ed2c5b3801f02e62eeb88bd3613/decoder/src_cpp/beam_search.hpp#L216-L268) · [Released Python adapter](https://github.com/ionq-publications/beamsearchdecoder/blob/5100dc0520672ed2c5b3801f02e62eeb88bd3613/decoder/beam_search_decoder/_beam_search_decoder.pyx#L411-L444)

A principled stopping rule spends extra work where the expected rescues minus regressions justify the cost. The tested cutoff uses first-hit depth as a coarse signal. Within an eligible depth, a frontier gate preserves the tree's search order. The choice to revisit a particular ancestor instead can produce a different correction because BP resumes with fewer or different pins.

## Matched results using the released kernel

The nine larger instances contribute 46,080 fresh draws. The two smallest codes are reported separately because the released pin selection can reuse a coordinate when it runs out of eligible variables. The common baseline below is the released decoder with quota one. Each output was independently checked against the original syndrome before scoring logical success.

| Policy | Rescues | Regressions | Logical error-rate reduction | Extra edge updates |
| --- | ---: | ---: | ---: | ---: |
| Released quota 2 | 117 | 5 | 0.243 pp | 4.82% |
| Released quota 4 | 151 | 5 | 0.317 pp | 7.82% |
| Quota 2 with a cap of 16 extra sweep equivalents | 99 | 5 | 0.204 pp | 2.77% |
| Quota 2 after the first masked split or deeper | 103 | 4 | 0.215 pp | 1.27% |
| Quota 2 after a hit at depth two or deeper | 55 | 2 | 0.115 pp | 0.60% |
| Quota 2 from depth two with a cap of 16 | 44 | 2 | 0.091 pp | 0.48% |

The first-split gate retained 99 of the quota-two arm's 112 net rescues and used 26.3% of its extra updates. Compared shot by shot with quota two, the gate gained one success and lost 14. A quota of 32 exceeds the maximum number of visits in this three-level tree, so that setting measures tree exhaustion here.

| Native first hit | Shots | Quota-2 rescues/regressions | Share of quota-2 extra work |
| --- | ---: | ---: | ---: |
| Unmasked BP | 10,038 | 14/1 | 73.68% |
| First masked split | 1,014 | 48/2 | 13.81% |
| Depth-two split | 1,027 | 47/2 | 8.79% |
| Last split | 911 | 8/0 | 3.73% |
| No hit | 33,090 | 0/0 | 0% |

Released quota two recorded a second convergence on 6,983 of the 46,080 draws, with 3,556 attaining two different physical vectors. The root-bit mismatch accounted for all 3,427 duplicates. Changing only the root skip bit removed those duplicates and produced 129 net rescues instead of 112, with extra work rising from 4.82% to 6.97%. The masked-first-hit gate is unaffected by the source change. Its 99 net rescues therefore represent about 77% of the corrected release's gain for about 18% of its extra work. [Root-skip sensitivity data](/work/mg551/adversarial_errors/beam-native-261126/results/root-skip-sensitivity.csv)

## Code-specific mechanisms

**BB72 holdout.** Released quota two gained 11 logical successes with zero regressions at 21.61% extra work. All 11 came after unmasked BP matched the syndrome. The same-kernel depth-two gate gained zero. In the earlier canonical kernel, the targeted opposite-root continuation gained 10 with zero regressions at 0.19% extra work. The two interventions rescued disjoint sets of injections. The native and canonical one-result baselines were 62.219% and 59.652% LER. The kernels share the matrix and prior but differ in message saturation, exact-zero decisions, and pin selection.

For independent BB72 shot 66 at 4%, canonical Beam first found weight five at depth two. Continuing the saved opposite root for five more sweeps found weight three and rescued the injection. The released decoder first matched at the unmasked stage with weight 11 and returned weight 11 under quota two. For shot 857, released quota two rescued the injection by changing weight eight to weight four. Canonical Beam had no first hit within its tree.

**4D toric and HGP225.** On the 96-qubit toric code, released quota two gave a 0.911 pp reduction for 15.86% extra work. The native depth-two gate with cap 16 gave 0.407 pp for 3.21%. On HGP225 the corresponding results were 0.814 pp for 4.39% extra work and 0.277 pp for 2.05%. On the 486-qubit toric code those two policies gave no logical changes in 3,072 shots.

**Exact small codes.** On Steane at 6%, released quota two lowered exact LER from 9.1065% to 5.6965%. The first-split gate retained the full gain and cut added work from 67.21% to 28.85%. On the periodic surface code every column has degree two. Some released paths reuse a pin and report convergence with a correction that fails the original syndrome. At 6%, exact LER went from 15.3361% to 15.5733% under quota two. The earlier 8.9905% to 8.8450% surface gain was a comparison within the canonical decoder. [Exhaustive released-kernel table](/work/mg551/adversarial_errors/beam-native-261126/results/exact-small.csv) · [Canonical Beam report](BEAM-CONVERGENCE.md)

## Evidence and reproducibility

The instrumented decoder matched the unmodified C++ in 3,676 differential comparisons. The pinned upstream revision is 5100dc0520672ed2c5b3801f02e62eeb88bd3613. Work is measured in check-to-variable updates. The new shot records preserve syndromes, known gap certificates, first-hit depths, distinct physical-vector counts, and logical outcomes. Selected disagreements keep per-sweep branch records and root and terminal LLRs so the depth effect can be separated from posterior ambiguity.

- [Paired code, rate, and first-hit depth results](/work/mg551/adversarial_errors/beam-native-261126/results/comparison.csv)
- [Experiment runner](../../scripts/compare_native_beam.py)
- [Released-source build adapter](../../scripts/build_native_beam_comparison.py)
