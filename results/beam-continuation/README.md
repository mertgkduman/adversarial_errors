# Beam continuation evidence

The collection keeps the released-implementation replay and the canonical-kernel runs together. The raw files preserve their original names, pairing keys, and manifests.

| Location | Evidence |
| --- | --- |
| [convergence/shards](convergence/shards/) | Canonical first-hit and continuation results, including 58,368 fresh primary IID draws, 10,752 annotated IID replays, 293 selected exact-tie stress cases, and paired trajectories. |
| [convergence/holdout](convergence/holdout/) | The independent BB72 and periodic-surface seed, with 49,152 shots. |
| [convergence](convergence/) | Exact small-code integration, exact case posteriors, work and gain summaries, and the intermediate-split traces. |
| [native-quota](native-quota/) | Replays of all 79 convergence shards through the released C++ Beam implementation, together with its source-differential audit counts, exact small-code integration, and root-skip sensitivity. |
| [degeneracy](degeneracy/) | Paired gap and depth tables, exact small-code and BB72 posteriors, and certified gap intervals on 4D toric and HGP225. |

Each shard is a paired replay. A shot identifier is scoped by dataset, code, rate, and cohort. When joining kernels, verify the syndrome and injected error as well as the shot identifier. IID observations support population estimates. The selected stress cases and normalized examples support case-level statements.

The canonical controller uses survey revision 0ab0db56a0f4ee3e310241a71ec5b259fe1027f1. The released comparison uses IonQ revision 5100dc0520672ed2c5b3801f02e62eeb88bd3613. Raw convergence files match the checksums emitted at the end of that run. The root checksum file authenticates the archived payloads as stored here. Run sha256sum --check SHA256SUMS from this directory to verify the relative paths.

- [Canonical continuation report](../posterior-scale/BEAM-CONVERGENCE.md)
- [Released quota comparison](../posterior-scale/BEAM-NATIVE-QUOTA.md)
- [Continuation and degeneracy study](DEGENERACY-STUDY.md)
- [Earlier degeneracy-channel catalogue](../degeneracy-resolution/README.md)

## Reproducing the resumed measurements

Use the pinned survey checkout's src directory and the project's src directory on PYTHONPATH. The runners default to this collection.

- Build the released shared libraries from the pinned IonQ checkout. The analysis runner takes that output directory through --libraries. [Build adapter](../../scripts/build_native_beam_comparison.py)
- Recompute paired archive tables and the exhaustive Steane and surface spectra. [Gap analysis runner](../../scripts/analyze_beam_degeneracy.py)
- Build the binary affine histogram library from the C++ source with a C++20 compiler and OpenMP. The BB72 runner takes it through --histogram and the released libraries through --libraries. [Histogram kernel](../../scripts/affine_weight_histogram.cpp) · [BB72 replay](../../scripts/run_bb72_continuation_posteriors.py)
- Reproduce the 4D toric and HGP225 gap bounds with the time limit recorded in the run manifest. Both case runners resume from a verified partial JSONL prefix. [Larger-code replay](../../scripts/certify_large_beam_gaps.py) · [Run manifest](degeneracy/manifest.json)
