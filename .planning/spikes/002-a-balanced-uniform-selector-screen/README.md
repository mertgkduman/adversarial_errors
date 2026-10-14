---
spike: 002a
idea: diagnostic-beam-transfer
name: balanced-uniform-selector-screen
type: comparison
validates: "Given viable code–metric pairs, when all selectors decode identical errors stratified by weight and syndrome class, then outcome differences reveal which diagnostic transfers and why."
verdict: PARTIAL
related: [001, 002b]
tags: [beam, low-weight, comparison]
---

# Spike 002a: Balanced Uniform Selector Screen

## What This Validates

Given the seven codes whose half-stabilizer diagnostic leader differs from signed LLR accumulation, compare all six literature selectors on identical new errors spanning the physical weights where the suppression campaign actually failed.

## Research

This spike reuses the project's traced binary beam implementation; no external library decision is involved.

| Approach | Pros | Cons | Status |
|---|---|---|---|
| IID sampling at one rate | Channel-faithful | Rare weights and rare selector disagreements are easily missed | Rejected for discovery |
| Exhaustive support enumeration | Complete | Intractable for large codes and relevant weights | Used only for color d=3 weights 1–2 |
| Balanced uniform supports by weight | Exposes weight-specific reversals with bounded cost | Not an IID error-rate estimate | Chosen |

**Chosen approach:** enumerate the small color-code strata and draw deterministic uniform supports for every other code/weight. Run all six selectors through one shared 30-iteration root state, preserving signed-LLR path pruning and the paper beam architecture.

## How to Run

```bash
PYTHONPATH=.:src .venv/bin/python .planning/spikes/002-a-balanced-uniform-selector-screen/run.py
PYTHONPATH=.:src .venv/bin/python .planning/spikes/002-a-balanced-uniform-selector-screen/verify.py
```

## What to Expect

The screen emits full paired run rows, per-code/weight/selector summaries, exact terminal masked-variable paths, and an interactive comparison table. These are challenge-set results, not logical-error-rate estimates.

## Observability

`events.json` records code starts/completions, row counts, runtime, and exceptions. `runs.csv.gz` retains exact sampled supports, terminal paths, branch counts, and logical outcomes.

## Investigation Trail

- Failure-weight ranges were taken from the complete suppression-regime paper-policy archive: color d=3 uses weights 1–2; 4D toric uses 2–5; BB-108 and coprime BB-126 use 3–7; T1 uses 3–8; GB-254 uses 4–10; LP Tanner uses 4–14.
- Uniform support sampling reproduced selector differences for 4D toric and several bicycle codes, but found zero LP-Tanner failures across weights 4–14. Because the IID archive contains LP-Tanner failures at those weights, weight alone does not characterize its hard supports. This triggered comparison Spike 002b, which reconstructs and replays archived paper failures with full terminal-path capture.

## Results

**Verdict: PARTIAL.** The balanced screen successfully exposes broad, weight-specific selector effects, but it is not sufficient by itself because uniformly sampled supports can entirely miss a code's structured failure manifold.

| Code | Cases | Signed-LLR failures | Best alternative | Alternative failures | Rescues | Regressions | Net |
|---|---:|---:|---|---:|---:|---:|---:|
| BB-108 | 120 | 70 | Message sign changes | 68 | 4 | 2 | +2 |
| Color d=3 | 28 | 19 | Tie | 19 | 0 | 0 | 0 |
| Coprime BB-126 | 120 | 50 | Tie | 50 | 0 | 0 | 0 |
| GB-254 | 140 | 73 | Tie | 73 | 0 | 0 | 0 |
| LP Tanner-1054 | 132 | 0 | Tie | 0 | 0 | 0 | 0 |
| T1-126 | 144 | 71 | Signed LLR | 72 | 0 | 1 | -1 |
| 4D toric L=2 | 128 | 35 | Message sign changes | 24 | 15 | 4 | +11 |

The 4D-toric result repeats strongly: message sign changes improve 11 net outcomes, with rewinding second at +8. BB-108 gives a smaller independent signal for message sign changes. Conversely, coprime BB-126 and GB-254 change their terminal beam paths on every signed-policy failure without changing a single logical outcome. This separates **path sensitivity** from **useful transfer**.

The decisive limitation is LP Tanner-1054: 132 uniformly sampled supports across weights 4–14 produced no failures, although the IID archive contains failures at those same weights. Weight stratification is therefore necessary but not sufficient; the support's structure matters.

### Comparison decision

Keep this variant as the unbiased challenge-set screen, but pair it with Spike 002b for codes with rare structured trapping supports. Promote only candidates that either show a rescue/regression advantage here or survive hard-error replay without relying on path disagreement alone.
