# Structured Challenge Screening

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

1. Prepare the Tanner graph once per code and run all selectors through `run_prepared_binary_beam_search_many`. This shares the 30-iteration root state and keeps the comparison paired.
2. Use two complementary screens:
   - **Balanced uniform supports:** sample a fixed count per physical weight with hash-derived deterministic seeds. Exhaustively enumerate only tractable strata. This observes both rescues and regressions without claiming an IID rate.
   - **Archived-failure replay:** reconstruct exact signed-LLR failures from stored rate and RNG seed, then rerun all selectors with full terminal-path capture. This exposes rare structured trapping supports, but cannot estimate regressions because selection is conditioned on signed-policy failure.
3. Record support, syndrome weight, selector, terminal fixed-variable sequence, branch count, correction weight, syndrome success, and logical success for every paired run.
4. Validate half/complement syndrome equivalence before decoding. For a union of halves from multiple disjoint stabilizers, validate every half/complement combination and equal channel weight.
5. When pure halves are non-discriminating, deepen the same controlled symmetry instead of switching noise models. The proven extension is a union of canonical halves from two disjoint stabilizers, producing four equal-weight, equal-syndrome variants.
6. Separate per-weight and per-syndrome summaries from overall results. Report rescues, regressions, net rescues, active searches, path differences, and mean branches.

A canonical half iterator should remove complementary duplicates:

```python
for chosen in itertools.combinations(support, len(support) // 2):
    complement = tuple(sorted(set(support).difference(chosen)))
    if chosen < complement:
        yield chosen, complement
```

The L=3 scale control must remain available as a regression suite: 6,480 pure halves across both CSS sectors all decoded successfully, while 2,048 double-half challenges distinguished policies. Rewinding won that structured set, whereas message sign did not retain the L=2 advantage.

## What to Avoid

- Do not infer that a code has no hard supports because uniform sampling at its failure weights found none. LP Tanner-1054 was the counterexample.
- Do not use failure-conditioned replay to compare logical error rates or regressions.
- Do not promote a selector because it changed every terminal path. Coprime BB-126, GB-254, and LP Tanner changed all replay paths yet rescued none.
- Do not call pure half-stabilizer success a selector win when all policies succeed after one branch.
- Do not assume a selector winner is invariant within a code family or across lattice size.

## Constraints

- Balanced challenge sets are mechanism-discovery distributions, not channel distributions.
- Replayed failures require stable trial seeds and exact error reconstruction logic.
- Full path capture increases output size; retain compressed CSV plus compact summaries.
- Every result must state whether regressions were observable under its sampling design.

## Origin

Synthesized from spikes 002a, 002b, and 003.
Source files available in: `sources/002-a-balanced-uniform-selector-screen/`, `sources/002-b-archived-failure-replay/`, and `sources/003-4d-toric-l3-scale-control/`.
