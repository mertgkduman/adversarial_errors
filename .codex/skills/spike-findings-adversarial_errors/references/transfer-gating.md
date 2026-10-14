# Transfer Gating

## Requirements

- Compare every promising code-specific rule against signed LLR accumulation on identical paired errors.
- Keep branch-variable selection separate from signed-LLR path pruning so the selector remains the controlled variable.
- Distinguish diagnostic localization, branch opportunity, path disagreement, and logical-outcome improvement rather than treating them as one signal.
- Run confirmation rates in the error-suppression regime and descend from the largest qualified rate.
- Stratify selector outcomes by physical-error weight and syndrome class whenever stored evidence permits it.
- Test 4D toric L=3 as a scale control for the strong L=2 result.
- Treat adversarial and balanced challenge-set gains as mechanism evidence; promote a selector only after a fresh paired IID confirmation curve under the target channel.
- Use paired rescue/regression counts and an exact paired test as the primary selector-comparison endpoint.

## How to Build It

1. Load both diagnostic archives and the complete general-decoding campaign. Resolve diagnostics across every current source directory; fail verification if a non-signed leader lacks its diagnostic evidence.
2. Aggregate the general campaign by code and paired trial. For each alternative selector record:
   - diagnostic AUROC and strict-recovery margin over signed LLR;
   - number of root failures that activate beam search;
   - terminal-path differences when available, otherwise explicitly labeled branch-count and correction-weight proxies;
   - signed-policy failures, alternative failures, rescues, regressions, and net rescues.
3. Classify in an order that preserves operational meaning:
   - `root-limited` when no archived trial invokes branching;
   - signed-leader control when no alternative diagnostic won;
   - observed positive or negative transfer when paired logical outcomes differ;
   - latent path sensitivity when paths differ but logical outcomes tie;
   - no observed transfer when search activates but no retained path or outcome signal changes.
4. Use the gate to prioritize expensive challenge and IID experiments. Do not promote directly from the gate.
5. Emit a code-level CSV, JSON summary, standalone HTML table, and ISO-timestamped event log. Verification must reconcile all paired counts back to the raw campaign.

The core paired calculation is:

```python
paper_failed = not paper["logical_success"]
leader_failed = not leader["logical_success"]
rescues += paper_failed and not leader_failed
regressions += not paper_failed and leader_failed
net = rescues - regressions
```

Validated anchors from the wrapped evidence are useful regression checks: 4D toric L=2 and LP Tanner-1054 showed positive transfer; BB-108, coprime BB-126, and T1-126 showed negative transfer; X-cube L=3 was root-limited.

## What to Avoid

- Do not treat diagnostic AUROC or strict-recovery margin as a beam-policy score. BB-108 had a diagnostic advantage but no archived rescues and many regressions for its trained leader.
- Do not classify a signed-diagnostic leader as a control before checking branch exposure; that hid X-cube's more informative root-limited status.
- Do not present branch-count or correction-weight differences as full terminal-path evidence.
- Do not equate selector invocation with useful selector transfer.

## Constraints

- Older general-campaign rows may not retain terminal fixed-variable paths. Mark that evidence unavailable and use proxies only for triage.
- Branch selection must be the sole decoder variable. Keep signed-LLR path pruning, beam width, schedules, and stopping architecture fixed.
- The gate is retrospective and prioritizes experiments; only a paired IID curve can authorize deployment.

## Origin

Synthesized from spike 001.
Source files available in: `sources/001-branch-opportunity-transfer-gate/`.
