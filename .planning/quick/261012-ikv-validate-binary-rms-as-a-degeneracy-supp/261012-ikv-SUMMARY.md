---
quick_id: 261012-ikv
status: complete
completed: 2026-10-12
---

# Validate binary RMS as a degeneracy-support diagnostic

## Result

Ran binary BP on all 72 X-sector weight-6 Gross generators and all 10 non-complementary half-splits per generator. With the predeclared six-iteration tail, RMS strictly recovers the full stabilizer support in 72 of 720 configurations (10%). All successes are translations of canonical split 0; the other nine split classes fail at every generator location. RMS is therefore not code-invariant and is not split-invariant within Gross.

Across the seven existing primary-code examples, strict RMS recovery succeeds only for surface d=7 and the original Gross split. Surface d=3 is partial; color d=3/d=7/d=11 and BB72 fail. Gross period-two amplitude reaches 70% strict recovery with a 20-iteration window, showing that both the dynamical feature and observation window matter.

## Artifacts and verification

- Exhaustive data: `results/gross_rms_sweep/`
- Executed notebook: `notebooks/gross_rms_diagnostic.ipynb`
- Rendered notebook: `notebooks/gross_rms_diagnostic.html`
- 720 unique pair hashes and 720 unique syndromes reconcile to `72 × 10`.
- Direct BP reruns for instances 0, 137, and 719 match retained traces exactly.
- Artifact SHA-256 hashes and sizes validate against the manifest.
- Notebook validates, all eight code cells executed, and no cell has an error output.
- Test suite: 42 passed; Ruff checks passed.

## Commits

- `7f25d53` — support-ranking diagnostics, exhaustive runner, notebook builder, tests, and notebook dependencies.
- `23a9403` — Gross sweep artifacts and executed/rendered notebook.
