# Reproducibility manifest

The scripts below execute perfect-measurement binary phase-error experiments with syndrome matrix HX and phase-stabilizer generator matrix HZ. All paths are relative to the root of adversarial_errors. Source code is the project checkout based on commit ec36b682ee0dae3c8aeea2e3a1af52f1faeeecdd, plus the phase scripts delivered with this manifest. The canonical decoder source is the sibling survey_bp checkout at commit 0221ba3afd7035e8e50ab041b9b4d7df30d02ce7. The survey checkout had an existing modification to .planning/config.json and the study did not require that file. Matrix hashes are recorded in metrics/config.json and structures/erasure.csv.

Recorded interpreter is CPython 3.12.2 with NumPy 2.2.6, SciPy 1.17.1, Numba 0.64.0, pandas 3.0.2 and Matplotlib 3.10.9. The CPU reference used one BLAS and one Numba thread per process. The pilot recorded two available logical CPUs, about 152 GiB of free disk and no GPU device from nvidia-smi. Wall-clock measurements vary across runs and include the overhead specified by the respective README. The raw random and hashed identity rules are embedded in the scripts and resolved configuration files.

Set the environment from the repository root:

```bash
export PYTHONPATH=src:scripts:../survey_bp/src
export OPENBLAS_NUM_THREADS=1
export NUMBA_NUM_THREADS=1
phase_python=../survey_bp/.venv/bin/python
```

The experiment pilot was completed first. It times four cube syndromes at p=.06 and records the observed resource state in natural/pilot.json. It also creates natural/pilot-cube.jsonl.gz. Subsequent caps are frozen in natural/config.json, metrics/config.json, interventions/config.json and structures/config.json.

```bash
"$phase_python" scripts/phase_natural.py cube --pilot
```

## Exact phase posteriors

The seed is 1213. The seven small codes are exhaustively evaluated at rates .02, .06 and .10. The n=18, 262,144-word ceiling is enforced by the metric runner. The sphere is the repository's cube stabilizer state, while bb18 is an exploratory 18-qubit bivariate-bicycle fixture. The detailed definitions, probability identities, bounds and syndrome counts are in metrics/README.md.

```bash
for code in bell cube toric toric-state color hgp3 bb18; do
  "$phase_python" scripts/phase_metric.py "$code"
done
"$phase_python" scripts/phase_metric_summary.py
```

Each metrics/CODE.jsonl.gz records every syndrome and rate with original BSC syndrome weight, logical class probabilities and lexicographic exact-tie selection, within-class and syndrome-only exact consistency, BP-belief consistency, entropy decomposition, total correlation, bounds, BP outcomes and selected traces. metrics/summary.csv gives confidence-gated aggregates, and metrics/acceptance-calibration.png gives the geometric-reference curves.

## Structural and balanced-module experiments

The primary structural seed is 131318. The independent exhaustive exit checks use 131319 and the local update dynamics use 419. A greedy packing contains no more than eight parent stabilizers with disjoint check neighborhoods. The code contains 60 additional random supports per matrix. Direct proposals have 100,000 draws per code and module count, while repeated fixed-syndrome survival uses 5,000 proposal sequences. The local bias experiment uses 128 streams and 24 updates, with identical patterns and independent stable module streams. See structures/README.md for separate assumptions and update schedules.

```bash
"$phase_python" scripts/phase_structures.py
"$phase_python" scripts/phase_structures_exit.py
"$phase_python" scripts/phase_structures_supplement.py
"$phase_python" scripts/phase_structures_dynamics.py
"$phase_python" scripts/phase_structures_plot.py
```

structures/erasure.csv identifies the support, rank, kernel, core and logical-uncertainty checks. erasure-exhaustive.csv lists supports of size at most ten for which all errors and syndromes were enumerated. modules.csv, graph-orbits.json and orbits.csv describe actual parent-code restricted graphs and their balanced-pattern automorphism classes. direct-proposals.csv and geometric-survival.csv give independent sampling counts and uncertainty. coupled.csv, levels.csv and survival.csv document activation and ideal product-law simulations. local-bp-survival.csv records the local reference controller, frozen completion, simultaneous validity, first simultaneous completion, loss of validity, product-CDF estimate and simulation error. traces.json, covariance-fields.json and production-convention-traces.json retain the bounded-field, exact covariance and update-schedule traces. update-ablations.csv distinguishes the ideal, clipped, damped, normalized, sequential reference and persistent layered forward/reverse variants. calibration.png visualizes sampled acceptance and local survival. coupled-histogram.csv gives full binomial histograms for 20,000 coupled masks per rate. module-field.csv, module-field-trajectories.json and prefix-verification.json record equal-energy module coverage comparisons, per-iteration LLRs and explicit prefix invariance.

## Actual decoder interventions and matched score swaps

The selected phase support uses parent HZ rows and restricted HX checks, with non-support sites removed except in the separately labeled full-code aSCED run. The balanced channel is the syndrome-conditioned p0=.1 BSC. The random seed is 813801, with four indexed draws for stochastic policies. The two-module mixed-support experiment uses one balanced and one clean module. It saves candidate-localization, utility and full branch trajectory records. The scoring, budgets and finite-clamp distinctions are described in interventions/README.md.

```bash
"$phase_python" scripts/phase_interventions.py
"$phase_python" scripts/phase_intervention_mixed.py
"$phase_python" scripts/phase_asced.py
"$phase_python" scripts/phase_lp_search.py
"$phase_python" scripts/phase_intervention_summary.py
"$phase_python" scripts/phase_pair_audit.py
"$phase_python" scripts/phase_work_audit.py
```

interventions/cases.jsonl.gz and mixed-cases.jsonl.gz contain single- and two-module results, including original native decoders and same-state, same-action score comparisons. asced-full.jsonl.gz contains the independently executed original full-graph four-state path runs, including their documented finite outside priors. lp-search.jsonl.gz stores the exhaustive one-coordinate search and lp-search-pairs.json its equal-score pairs. pair-audit.json records a selected pair and full warm-update traces. summary.csv and interventions.png report controller survival and the score-swap outcome. work-audit/traces.json and work-audit/README.md provide message-level work, branch stages and modified-coordinate details for a controlled diagnostic subset.

## Natural-noise experiments and analysis

The baseline physical seed is 130193, and stochastic policies use four indexed seeds per fixed problem. The design includes all exact syndromes for the seven small codes, 128 IID toric d=4 shots per rate and 256 IID shots per rate for each of BB72 and Gross144. Posterior selection is based on the syndrome and declared channel. Large BB uses a syndrome-only diagnostic, 2,048 independent product proposals where configured, and actual logical labels rather than an exact logical-confidence assertion. See natural/config.json for the complete work ceilings and selection gates.

```bash
for code in bell cube toric toric-state color hgp3 bb18 toric4 bb72 bb144; do
  "$phase_python" scripts/phase_natural.py "$code"
done
"$phase_python" scripts/phase_surface_metric.py
"$phase_python" scripts/phase_natural_analysis.py
```

natural/CODE.jsonl.gz holds the matched per-syndrome or IID-draw observations and decoder runs. Natural toric4-metrics.jsonl.gz is calculated by packed enumeration of all 2^17 phase errors per observed syndrome, with a 20-case cross-check against the small toric exact routine. evaluation/instances.csv.gz is the merged analysis input. evaluation/gates.csv.gz, strata.csv.gz, crossings.csv.gz and transfer.csv.gz contain logical-confidence selections, raw conditional outcomes, nonmonotone-bin checks and grouped held-out predictions. evaluation/online.csv.gz contains measured diagnostic overheads. Repeated syndrome observations must remain grouped when estimating uncertainty or splitting samples.

## Archived inputs and regenerated results

The phase metrics, support checks, sampled physical errors, decoder runs, score swaps, traces and analyses above are new executions. The scripts import the earlier repository constructors, GF(2) algebra and canonical decoder implementations. The parent study under results/degeneracy-cutoff and its archive supplies background and baseline implementation configuration. No phase likelihood should be substituted from that study without accounting for its X-sector convention. Natural and exact-metric phases generate their own phase-sector posterior data; their generated result files are used by phase_natural_analysis.py and phase_surface_metric.py. The README files within each subdirectory specify any further archive dependencies.

To validate a delivery, run the commands in dependency order and check the generated syndrome and event counts, seeds, check hashes and numerical identities. Runtime columns and compressed byte-level hashes can differ with system load and gzip headers. Phase reports and figures should be read together with their explicit eligibility and sampling denominators.

## Additional runs and verification

Run the following after the raw natural and structural runs, with the same environment. The Beam replay checks saved candidates and work before recording the canonical stopping reason. Current natural runs save that field directly. The numerical audit writes the edge-case and population checks before the timing comparison appends paired measurements.

~~~bash
"$phase_python" scripts/phase_native_packing.py
"$phase_python" scripts/phase_native_packing_asced.py
"$phase_python" scripts/phase_matched_sets.py
"$phase_python" scripts/phase_pair_numerics.py
"$phase_python" scripts/repair_phase_beam.py
"$phase_python" scripts/phase_numerical_audit.py
"$phase_python" scripts/phase_bounds_timing.py
"$phase_python" scripts/phase_natural_analysis.py
"$phase_python" scripts/phase_natural_figures.py
"$phase_python" scripts/phase_cost_uncertainty.py
"$phase_python" scripts/verify_phase_consistency.py
~~~

The native packing records distinguish the number of active modules and the automorphism orbit of each local balanced pattern. The matched-set table compares uniform choice on the eligibility set with uniform choice on Beam's equal-cardinality top-ranked set, using the same frozen history. Empty sets are retained. The independent pair replay checks precision, reduction order and colored graph isomorphism. For natural data, fitted model names distinguish exact syndrome and exact selected-class deficits. Stopped, five-sweep and sampled five-sweep BP-product diagnostics have separate columns. The original campaign bound timings precede the exceptional-value guard. The paired guard comparison is saved in metrics/numerical-audit.json.

This example computes Beam outcomes in an arbitrary class-conditioned interval using original BSC mass and normalizes within that interval.

~~~python
import numpy as np
import pandas as pd

df = pd.read_csv("results/phase-consistency/evaluation/instances.csv.gz", dtype={"s": str})
cell = df.query("code == 'toric-state' and p == 0.06 and method == 'Beam'")
selected = cell[cell.D_ind_class_exact.between(0.5, 1.0, inclusive="left") & (cell.pi_star >= 0.99)]
if len(selected):
    print("mass", selected.weight.sum())
    for outcome in ["invalid", "wrong", "correct", "rm_valid", "rm_correct"]:
        print(outcome, np.average(selected[outcome], weights=selected.weight))
~~~

Run the repository suite with python -m pytest in the provisioned project test environment. The archived repository-tests.log records the result. To build the PDF, install Pandoc and the Python Typst binding in the reporting environment and run the following from the repository root. The renderer accepts an optional --pandoc path.

~~~bash
python scripts/typeset_intervention_report.py --directory results/phase-consistency \
  --title 'When representative ambiguity makes phase decoding difficult' \
  --filename phase-consistency.pdf \
  --page-before 'What the deficit measures' \
  --page-before 'Flagged erasures and structural cost' \
  --page-before 'Balanced modules and finite BP updates' \
  --page-before 'Bias, coverage and native rescue' \
  --page-before 'Choosing a qubit and propagating the change' \
  --page-before 'Natural-noise cutoffs and logical risk' \
  --page-before 'Held-out prediction and transfer' \
  --page-before 'Published BB outcomes and decision'
~~~

SHA256SUMS covers the delivered result files, configs, traces, figures and report. From results/phase-consistency, sha256sum -c SHA256SUMS verifies the archived bytes. Re-executions can change timing fields and compression headers.
