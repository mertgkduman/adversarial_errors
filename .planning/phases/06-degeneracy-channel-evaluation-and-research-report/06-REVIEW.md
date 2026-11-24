---
phase: 06-degeneracy-channel-evaluation-and-research-report
reviewed: 2026-11-24T00:00:00Z
depth: standard
files_reviewed: 9
files_reviewed_list:
  - src/adversarial_errors/degeneracy.py
  - src/adversarial_errors/degeneracy_paths.py
  - src/adversarial_errors/degeneracy_posterior_paths.py
  - scripts/run_degeneracy_channel.py
  - scripts/report_degeneracy_channel.py
  - scripts/verify_degeneracy_channel.py
  - scripts/audit_degeneracy_milp.py
  - scripts/catalogue_degeneracy_classes.py
  - scripts/exact_degeneracy_syndromes.py
findings:
  critical: 2
  warning: 1
  info: 0
  total: 3
status: issues_found
---

# Phase 06 Code Review

## Narrative Findings (AI reviewer)

### CR-01: The recorded survey checkout can differ from the imported kernel

**Classification:** BLOCKER

**File:** `scripts/run_degeneracy_channel.py:23`

**Issue:** The `bp_registry` modules are imported from the Python import path before `--survey` is parsed. The experiment records a revision by running Git against `args.survey` at line 387. A caller can point `--survey` at checkout A while `PYTHONPATH` or the installed package resolves `bp_registry` from checkout B, and the manifest will attribute B's results to A. A modified working tree also has the same logged Git revision. `scripts/verify_degeneracy_channel.py:135` compares the recorded revision strings across shards without establishing the loaded kernel's actual location or bytes. The observed production command supplied the pinned source directory on `PYTHONPATH`, so the reported defect does not itself establish corruption of the current data.

**Fix:** Verify the imported package resolves under the selected checkout, hash or otherwise authenticate the actual source tree before execution, and bind the verified identity into run and verification records. Explicitly report any qualification of existing runs produced before this binding was enforced.

### CR-02: Resume can relabel completed data with changed code matrices

**Classification:** BLOCKER

**File:** `scripts/run_degeneracy_channel.py:389`

**Issue:** The stored source hash covers the runner and `degeneracy*.py`, omitting code generators, the CSS validation model, and GF(2) algebra. On resume, lines 399–403 rebuild and overwrite `code.json` before lines 404–407 skip completed manifests. Changing `codes.py`, `models.py`, `algebra.py`, or a survey artifact can therefore attach newly computed code identities and matrices to historical samples without invalidating the run identity. There is no evidence that this occurred in the present campaign.

**Fix:** Bind all execution-relevant local sources and code artifact identities into the run identity. Compare a freshly computed code identity to the existing one before modifying any files or skipping results. Write code metadata only when the run has no prior code record.

### WR-01: The report generator silently omits incomplete strata

**Classification:** WARNING

**File:** `scripts/report_degeneracy_channel.py:211`

**Issue:** `resolve_strata` discovers only existing `manifest.json` files. It never checks the `codes`, `channels`, and `levels` declared in `run.json`. A partially completed run can therefore produce a report whose heading calls the observed subset complete, without identifying missing rates or channels. The production orchestration counted all 60 manifests and ran the independent verification command, so this does not imply omission from the current assembled report.

**Fix:** Enumerate the expected stratum paths from each run specification and require every requested manifest and companion file, or visibly report and quantify missing strata. An incomplete path-only supplement should have an explicitly scoped mode.

### Resolved during review

The path-event CSV previously read `controller_event.original_valid` even though both adapters save this field as `valid`. The orchestrator corrected `scripts/report_degeneracy_channel.py` during the review, before the final report generation. The original event data retained the validity flag throughout.

---

_Reviewer: gsd-code-reviewer_

## Re-review closure

- **CR-01 closed for new runs.** `survey_identity` now checks the imported compiled kernel's resolved path against the requested checkout and records both checkout revision and a digest of the Python package. Verification compares the identities present in each run manifest. The current campaign predates the source digest, so its source attribution retains that historical qualification. The verification receipt records the pinned checkout, package digest, and producer revision rather than asserting that the digest was present when the historical jobs started.
- **CR-02 closed for new runs.** The run identity now hashes all local `adversarial_errors` Python sources and the project configuration. Resume compares a fresh code identity to the saved `code.json` before skipping completed strata and checks the expected evidence files. Existing pre-hardening run identities require the historical producer to resume, as documented in the campaign README.
- **WR-01 closed.** Report discovery enumerates the requested code, channel, and rate product, and rejects both missing and unexpected manifests before aggregation.
- The reported smoke checks cover a normal resume, a changed `code.json`, a missing stratum, and the loaded-kernel checkout binding. The saved independent verification receipt records all 60 strata and 9,669 path events. The report's path validity export now uses the stored `valid` field.
