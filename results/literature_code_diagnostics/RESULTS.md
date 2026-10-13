# Exhaustive literature-code diagnostic campaign

This campaign evaluates every canonical non-complementary half of every eligible
X stabilizer for nine verified even-weight code constructions. SHYPS is excluded.
Each pair is decoded with binary BP and the BP4 X-sector projection for 20 fixed
parallel iterations at physical error rate 0.05, with clipping at 50 and early
stopping disabled.

## Population

| Code | Verified parameters | X-check weight | Eligible X checks | Canonical half pairs |
|---|---:|---:|---:|---:|
| BB90 | `[[90,8,10]]` | 6 | 45 | 450 |
| BB108 | `[[108,8,10]]` | 6 | 54 | 540 |
| BB288 | `[[288,12,18]]` | 6 | 144 | 1,440 |
| Cyclic HGP450 | `[[450,32,8]]` | 6 | 225 | 2,250 |
| T1 | `[[126,12,d<11]]` | 6 | 63 | 630 |
| LP Tanner1054 | rank-derived `[[1054,140,20]]` | 8 | 465 | 16,275 |
| Coprime BB126 | `[[126,12,10]]` | 6 | 63 | 630 |
| Coprime BB154 | `[[154,6,16]]` | 6 | 77 | 770 |
| GB254 | `[[254,28,d=14–20]]` | 10 | 127 | 16,002 |
| **Total** | **9 codes** |  | **1,263** | **38,987** |

The LP Tanner matrix is the explicitly constructed 3-by-5 symmetric lifted-product
instance. Its two sector ranks are both 457, so the supplied matrix has
`k = 1054 - 457 - 457 = 140`; the earlier `[[1054,124,20]]` label is not
consistent with this matrix and is not used here.

## Main result

Message sign changes retained the most support information across this new suite.
Its macro mean directed AUROC is 1.000000 for binary BP and 0.999998 for BP4;
its minimum code-level mean is 1.000000 and 0.999984 respectively. Hard-decision
flip count is nearly tied (0.999995 binary, 0.999993 BP4). Signed LLR accumulation
is next (0.998723 binary, 0.973289 BP4), while probability variation, rewinding,
and uncertainty-times-instability are less stable across families.

The only non-perfect leading context is GB254 under BP4. Message sign changes
still reaches mean directed AUROC 0.999984, mean precision at stabilizer weight
0.999206, and strict exact-support recovery 0.992063. Binary BP is perfect there.

Across the combined report population of 19 code instances and two decoder
factorizations, the tie-inclusive winner map selects message sign changes in 31
of 38 contexts, hard-decision flips in 27, and signed LLR accumulation in 25.
This remains a relative comparison: the color-code distance-3 case is the
important counterexample where even its best prescribed-direction score is weak.

## Retention and interpretation

All 38,987 pairs retain aggregate values for all six diagnostics and both
decoders (467,844 metric rows). Complete 20-iteration binary/BP4 marginal traces,
time-averaged marginals, and per-qubit diagnostic vectors are retained for a
deterministic representative pair from each code. The report exposes both the
population table and these complete representative traces.

The diagnostic vectors require only decoder dynamics at inference time. The
known injected stabilizer support is used solely to score AUROC, precision, and
strict recovery. Consequently, the campaign measures diagnostic ranking ability;
it does not by itself define an operational support-selection rule.
