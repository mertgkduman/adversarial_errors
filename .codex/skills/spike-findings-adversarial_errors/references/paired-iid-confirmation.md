# Paired IID Confirmation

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

1. Fix the code-specific candidate, decoder architecture, rates, seed, and stopping rule before generating the confirmation stream. Pilot errors used to choose rates must not appear in the final stream.
2. Choose three or more descending rates whose largest point already satisfies logical-error rate / physical-error rate below one. Confirm that both policies remain in suppression at every completed point.
3. Generate one IID physical error per trial and send the identical syndrome to signed LLR and the candidate selector. Keep signed-LLR path pruning fixed for both.
4. Stop each rate at the first common trial where both policies reach the predeclared failure target. Fifty failures per policy is the minimum used by the spike; larger confirmation campaigns should use 200 where practical.
5. At each rate report:
   - trials and failures per policy;
   - logical-error rates with Wilson intervals and logical/physical ratios;
   - paired rescues, regressions, net rescues, discordant count, and exact two-sided sign-test p-value;
   - active searches, terminal-path differences, branch counts, and runtime.
6. Pool rescues and regressions only after presenting the rate-specific directions. A deployment candidate should have a stable direction across rates, not merely a favorable pooled total.
7. Checkpoint each completed rate independently, write progress every fixed trial block, and resume without repeating completed rates.
8. Retain a known positive control. The wrapped L=2 message-sign campaign is the reference: positive at all nine rates, +264 net rescues, paired p=2.70e-24.

Use the exact paired test on discordant outcomes:

```python
def exact_two_sided(rescues: int, regressions: int) -> float:
    n = rescues + regressions
    if n == 0:
        return 1.0
    m = min(rescues, regressions)
    tail = sum(math.comb(n, k) for k in range(m + 1)) / 2**n
    return min(1.0, 2.0 * tail)
```

## What to Avoid

- Do not reuse pilot errors in the confirmation stream.
- Do not stop when only the better-looking policy reaches the failure target.
- Do not use high physical rates where decoding is effectively a blind guess.
- Do not skip low-weight IID trials unless exhaustive validation proved every skipped support succeeds for every compared policy.
- Do not replace paired rescue/regression analysis with overlapping unpaired confidence intervals.
- Do not treat a structured challenge-set advantage as a deployment result. BB-108 message sign reversed to -22 net under IID; L=3 rewinding reversed to -34 net.

## Constraints

- Store deterministic per-trial seeds so every physical error can be reconstructed exactly.
- Syndrome-result caching is valid only for deterministic decoders; logical success must still be reevaluated for each physical error.
- Report zero cache hits truthfully and mark the hit before inserting a new cache entry.
- The confirmation curve measures the declared channel and decoder architecture only. A schedule, beam-width, or pruning change requires a new confirmation.

## Origin

Synthesized from spike 004, with spike 003 providing the structured candidate and scale-control rationale.
Source files available in: `sources/004-paired-rate-curve-confirmation/` and `sources/003-4d-toric-l3-scale-control/`.
