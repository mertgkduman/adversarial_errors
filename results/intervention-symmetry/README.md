# Decoder interventions and physical ambiguity

[Read the report](REPORT.md) · [Printable PDF](intervention-study.pdf) · [Study figure](localization-and-horizon.png)

The archive contains 1,880 code-capacity syndrome/rate or challenge records and 324 memory-circuit challenges. The five small-code population experiments integrate the full Bernoulli error law at each rate. BB72 and the memory-circuit runs use designed challenges. Aggregate values are fractions unless the metric is a count, norm, projected log odds or edge-update cost. The report displays percentages.

## Results

| File | Interpretation |
|---|---|
| [Population](population.csv), [rankings](scores.csv) | Population prevalence, native gate precision/recall, rank-tie sensitivity, pair-cut probability and qubit ROC AUC. Common-root comparisons require both kernels to stall |
| [Actual interventions](native.csv), [timing](timing.csv) | Among tied drawn classes, activation includes all eligible draws. First/ever separation conditions on a consumed intervention. Timing at index j conditions on reaching that index. The index is a branch, assignment, virtual path or sweep according to method |
| [Decoder outcomes](outcomes.csv), [exact physical recovery and marginals](physical.csv) | Syndrome-valid, correct class and returned within-class leader. Physical identification integrates the original probability of the exact returned word. The marginal ranking baseline resolves numerical ties uniformly |
| [Held-field response](horizons.csv), [label-blind response](blind.csv) | Paired clones from the end of the canonical PriorTilt root. The hard decision used for success is the first matching one up to the horizon. Belief statistics describe the sweep at the stated horizon including forced continuation |
| [Hard-pin controls](pin-horizons.csv), [each child](pin-branches.csv.gz) | Both masked canonical children of each distinct tested first pin. Work counts actual child C2V updates, excluding the common root. Selection uses original weight and branch order at equal weight |
| [Feedback controls](relay-feedback.csv), [geometric exchange census](geometric.csv) | Per-sweep dynamic memory, frozen entry and exchange-averaged strengths. The exchange-only cohort for each arm refers to the same pairs. Within the full corpus a group action can map different logical classes, so each witness must send the actual first leader to its within-class rival |
| [Bell first round](bell-round-one.csv), [Bell relabeling](bell-relabel.csv) | Exact check-by-check success condition for realized seed streams and a 64-permutation test for each of the 63 nonzero syndromes |
| [Circuit trials](circuit.csv) | Source-configured activation, carrier localization, field separation, syndrome and observable success, six-sweep ablations. Blanks indicate that the controller stopped at its root |
| [Verification receipt](verification.json), [SHA-256 manifest](SHA256SUMS) | Package versions, canonical module identities, circuit case counts, matched toric replays and archived file integrity |

Each aggregate's denominator_mass is the sum of weights eligible for that metric. On the small codes it is probability under the IID physical law, including the relevant logical-class probability and seed weights. For BB72 it is a fraction of the challenge bank. Timing and conditional activation metrics can have different denominators in adjacent rows. A missing row means the cohort is empty.

## Raw records

Each code/rate has a compressed JSON-lines file and a small manifest with its checks, ranks, logical basis, matrix identity and controller configuration. For example, [cube at 6%](cube-0.06.jsonl.gz) and [BB72 at 6%](bb72-0.06.jsonl.gz) give complete paths. Hex strings pack bits least-significant-bit first within each byte. The syndrome key contains only the original Z-check parities for X faults. Class labels contain the logical Z test results. Leaders are ordered by enumeration, and pair-specific soft probes select the first two. All-pair ranking and controller summaries average uniformly inside each leader set.

The six circuit JSON files store the sorted mechanism pairs, background fault indices, detector signature, observable label, root iteration counts, root pin, Beam child trace, PriorTilt gate and finite-horizon diagnostic fields. For example, [BB144 clean](circuit-BB144.json) and [BB144 with background](circuit-BB144-background.json) use different physical rates. A clean witness search favors locally colliding candidate pairs. The background is independently sampled outside the distinguished four-site support.

## Reproduce

From the repository root, with the sibling survey_bp checkout at the revision in the verification receipt, run the following. To check the stored files without running decoders, use `(cd results/intervention-symmetry && sha256sum --quiet -c SHA256SUMS)`.

~~~bash
export PYTHONPATH="src:scripts:../survey_bp/src"
export OPENBLAS_NUM_THREADS=1 NUMBA_NUM_THREADS=1
py=../survey_bp/.venv/bin/python
for p in .02 .06 .10; do
  for code in bell cube toric-state toric color; do
    "$py" scripts/study_intervention_symmetry.py "$code" --p "$p" || exit 1
  done
done
"$py" scripts/study_intervention_symmetry.py bb72 --p .06
for code in BB144 BB70 GB102; do
  "$py" scripts/circuit_intervention_symmetry.py "$code" || exit 1
  "$py" scripts/circuit_intervention_symmetry.py "$code" --background || exit 1
done
"$py" scripts/report_intervention_symmetry.py
"$py" scripts/audit_intervention_symmetry.py
"$py" scripts/intervention_exact_marginals.py
"$py" scripts/intervention_pin_horizon.py
"$py" scripts/intervention_relay_feedback.py
"$py" scripts/intervention_bell_relabel.py
"$py" scripts/verify_intervention_archive.py
"$py" scripts/plot_intervention_symmetry.py
~~~

The PDF renders the Markdown report. With Pandoc and the Python Typst binding installed, run `python scripts/typeset_intervention_report.py`. Binary kernels and source circuits are loaded from the sibling project. Raw gzip headers may carry a new compression timestamp on regeneration.

The code checks instrumented PriorTilt candidates, exact terminal beliefs, stop decisions and iterations against its canonical decoder. BPGD uses the graph's own prior conversion, compares terminal outcomes with the canonical public entry point and records whether each fixation is consumed. Relay records actual canonical sweep inputs. Its ablation replays the first leg and checks the frozen and dynamic first sweep. Separate checks reconstruct circuit signatures and leading odds from the archived Stim instructions, independently re-enumerate all weight-two competitors, verify the cutoff for higher weights, and reconstruct every planted-background detector and observable signature. The toric comparison checks identical binary controller traces, seeds and outcomes across 768 matched syndrome/rate combinations.
