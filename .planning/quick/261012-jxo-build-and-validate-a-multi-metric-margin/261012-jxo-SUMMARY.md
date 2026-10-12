---
quick_id: 261012-jxo
status: complete
completed: 2026-10-12
---

# Build and validate a multi-metric marginal-dynamics support vector

## Result

Built a six-component per-qubit vector from absolute time-mean LLR, mean absolute LLR, RMS deviation, period-two amplitude, sign-flip rate, and lag-two residual. Components use fixed physical directions and tie-aware within-trace percentile ranks. Three equally weighted semantic groups—ambiguity, oscillation, and periodicity—are fused without support labels or fitted weights.

Sign-flip rate retains the most information on the 720 Gross six-iteration configurations and strictly recovers all 720 supports by itself. Absolute time-mean retains the most information across the seven primary code examples, with mean orientation-independent AUROC 0.959.

The full six-iteration vector strictly recovers 720/720 Gross supports, compared with 72/720 for RMS alone. It succeeds on four of seven primary code examples: surface d=3, surface d=7, BB72, and Gross. Color d=7/d=11 have high vector AUROC but not strict recovery; color d=3 reverses the main ambiguity direction.

## Artifacts and verification

- Evaluation data: `results/diagnostic_vector/`
- Executed notebook: `notebooks/diagnostic_vector.ipynb`
- Rendered notebook: `notebooks/diagnostic_vector.html`
- Persisted raw, directed, grouped, and composite vectors for both windows.
- 14,540 evaluation rows reconcile; Gross window-6 composite has 720/720 strict successes.
- Artifact hashes and sizes validate against the manifest.
- Sampled vectors 0, 137, and 719 rebuild exactly from source traces.
- Notebook validates; all five code cells executed with no error outputs.
- Tests: 44 passed; Ruff checks passed.

## Commits

- `eea5f10` — reusable vector construction, evaluation, notebook builder, and tests.
- `fd81894` — evaluated vectors, metrics, executed notebook, and rendered HTML.
