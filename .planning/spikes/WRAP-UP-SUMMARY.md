# Spike Wrap-Up Summary

**Date:** 2026-10-14  
**Spikes processed:** 5  
**Feature areas:** transfer gating, structured challenge screening, paired IID confirmation  
**Skill output:** `./.codex/skills/spike-findings-adversarial_errors/`

## Processed Spikes

| # | Name | Type | Verdict | Feature Area |
|---|------|------|---------|--------------|
| 001 | Branch-opportunity transfer gate | standard | VALIDATED | Transfer gating |
| 002a | Balanced uniform selector screen | comparison | PARTIAL | Structured challenge screening |
| 002b | Archived failure replay | comparison | VALIDATED | Structured challenge screening |
| 003 | 4D-toric L=3 scale control | standard | INVALIDATED | Structured challenge screening |
| 004 | Paired rate-curve confirmation | standard | INVALIDATED | Paired IID confirmation |

## Key Findings

- Diagnostic localization quality is not a decoder-policy score. A candidate needs branch exposure, selector disagreement, and paired logical-outcome evidence before it merits an IID campaign.
- Balanced-by-weight support sampling and archived-failure replay are complementary. The first observes regressions broadly; the second exposes rare structured trapping supports but is failure-conditioned.
- Terminal-path disagreement alone is not useful transfer. Several codes changed every replayed path without rescuing an error.
- The 4D-toric L=2 message-sign result is real but not a family-invariant rule. L=3 pure halves were non-discriminating, and rewinding—not message sign—won the structured double-half challenge.
- Structured challenge winners can reverse on the target channel. BB-108 message sign and L=3 rewinding were significantly worse than signed LLR under paired IID suppression-regime curves.
- Selector deployment therefore requires a fresh paired IID rate curve with a common failure target, descending suppression-regime rates, rescue/regression accounting, and an exact paired test.
