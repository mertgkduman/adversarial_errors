---
spike: 004
idea: diagnostic-beam-transfer
name: paired-rate-curve-confirmation
type: standard
validates: "Given selectors surviving structured challenge screens, when independent paired IID streams descend through the suppression regime, then winner consistency can be confirmed with adequate failures and discordant outcomes."
verdict: INVALIDATED
related: [001, 002a, 002b, 003]
tags: [iid, rates, confirmation, paired]
---

# Spike 004: Paired Rate-curve Confirmation

## What This Validates

Determine whether challenge-set selector improvements transfer to ordinary IID decoding performance. The selector is fixed before each confirmation stream, both policies see identical errors, and signed-LLR path pruning and the beam architecture remain unchanged.

## Research

| Cohort | Candidate | Evidence before confirmation | Role |
|---|---|---|---|
| 4D toric L=2 | Message sign changes | Strong prior IID and challenge evidence | Positive control |
| BB-108 | Message sign changes | +2 net on balanced supports; 2 archived-failure rescues | Independent archive confirmation |
| 4D toric L=3 | Rewinding score | +37 net on double-half errors, paired p=0.00108 | Fresh prospective IID confirmation |

The L=3 final rates are 3.0%, 2.8%, and 2.6%, selected from a disjoint 3,000-trial-per-rate pilot. The pilot showed error suppression at 3.0% and enough failures to make a 50-failure common stopping rule practical. Pilot errors are not reused.

## How to Run

```bash
PYTHONPATH=.:src .venv/bin/python .planning/spikes/004-paired-rate-curve-confirmation/run.py
PYTHONPATH=.:src .venv/bin/python .planning/spikes/004-paired-rate-curve-confirmation/verify.py
```

## What to Expect

The run writes one resumable compressed row file and checkpoint per L=3 rate, paired and policy summaries, a cross-cohort `summary.json`, and an interactive `index.html`.

## Observability

`events.json` records starts, 10,000-trial progress blocks, rate completion, cache statistics, runtime, and exceptions. Each completed rate has its own JSON checkpoint, so completed rates do not need to be repeated.

## Investigation Trail

- The BB-108 confirmation intentionally uses the prior IID suppression archive because that stream is independent of the new balanced-support and failure-replay screens.
- The L=2 positive control uses the completed 200-failure-per-policy consistency campaign rather than spending compute to duplicate it.
- L=3 is the only fresh curve because rewinding emerged only after the scale-control extension.
- Every final rate satisfies logical-error rate / physical-error rate < 1 for both policies. The negative results are therefore not a high-noise blind-guess artifact.

## Results

**Verdict: INVALIDATED.** Neither new challenge-set winner transfers to better IID logical performance. The positive control reproduces, so the confirmation design is sensitive to a real transfer when one exists.

### Cross-cohort verdict

| Cohort | Rates | Paired trials | Rescues | Regressions | Net | Pooled exact p | Direction by rate |
|---|---:|---:|---:|---:|---:|---:|---|
| 4D toric L=2 / message sign | 9 | 4,621,442 | 475 | 211 | +264 | 2.70×10⁻²⁴ | Positive 9/9 |
| BB-108 / message sign | 3 | 71,532 | 7 | 29 | -22 | 0.000313 | Negative 3/3 |
| 4D toric L=3 / rewinding | 3 | 121,208 | 38 | 72 | -34 | 0.00153 | Negative 3/3 |

### BB-108 independent archive confirmation

| Physical rate | Trials | Signed failures | Message-sign failures | Rescues | Regressions | Net | Exact p |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.800% | 16,680 | 50 | 56 | 2 | 8 | -6 | 0.1094 |
| 0.720% | 22,933 | 50 | 57 | 3 | 10 | -7 | 0.0923 |
| 0.640% | 31,919 | 50 | 59 | 2 | 11 | -9 | 0.0225 |

The balanced-support screen's +2 net and failure-replay's two rescues do not generalize to the IID channel. Their support distribution over-represents cases on which message sign helps and does not capture its regression rate.

### 4D toric L=3 fresh prospective confirmation

| Physical rate | Trials | Signed failures | Rewinding failures | Rescues | Regressions | Net | Exact p | Worst L/P |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 3.000% | 21,295 | 50 | 64 | 12 | 26 | -14 | 0.0336 | 0.1002 |
| 2.800% | 33,371 | 50 | 60 | 14 | 24 | -10 | 0.1433 | 0.0642 |
| 2.600% | 66,542 | 50 | 60 | 12 | 22 | -10 | 0.1214 | 0.0347 |

The double-half ensemble identifies a real structured advantage for rewinding, but IID errors contain a broader mix of geometries on which its branch choices regress more often. The reversal persists as the physical rate decreases and error suppression strengthens.

### Design conclusion

Diagnostic localization, adversarial challenge performance, and IID decoding performance are three separate endpoints. A selector should be promoted for deployment only after a paired IID confirmation curve. The reliable screening sequence is:

1. Diagnostic localization identifies a mechanism candidate.
2. Balanced and structured challenge sets test whether the candidate can alter useful beam paths.
3. A fresh paired IID curve measures rescues and regressions under the target channel.

The challenge stages remain valuable for mechanism discovery, but they cannot select the production beam policy by themselves.
