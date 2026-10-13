# General random-error beam-decoding campaign

## Question

Does the branch diagnostic that best localizes half-stabilizer degeneracy for each code also outperform the Beam Search Decoder's signed-LLR branching rule on ordinary random errors?

## Design

- 19 codes, matching the prior even-weight suite and excluding SHYPS.
- Binary X-sector code-capacity noise: independent data-qubit X errors and perfect syndrome information.
- Three pilot-selected physical error rates per code (57 code-rate points total).
- Pilot samples are excluded from evaluation.
- Every policy receives the same deterministic error and syndrome on every trial.
- A code-rate stream stops at the first common trial for which the minimum logical-failure count across BP30 and all six operational beam policies reaches 50.
- The reported `trained_leader` is a virtual policy row that reuses the result of the selector chosen from the earlier half-stabilizer campaign; it is excluded from the stopping calculation.

The paper baseline uses the exact `beam8_230iters` configuration: min-sum BP, 30 initial iterations, 20 iterations per round, beam width 8, up to 10 rounds, one result, posterior-LLR hard decisions with zero mapped to 1, warm starts, masked-value syndrome updates, signed-LLR branch selection, and signed-LLR path pruning. Alternative policies change only the branch-variable selector.

## Audit

- Codes: **19**
- Code-rate points: **57**
- Unique paired errors: **4,186**
- Reported policy rows: **33,488**
- Minimum best-decoder failure count at any point: **50**
- Maximum trials at a point: **182**
- Duplicate `(code, rate, trial, policy)` keys: **0**
- Points failing the requested 50-error floor: **0**
- Saturated points (best logical-error rate at least 98%): **11**

## Main result

The half-stabilizer-trained selector does not improve general decoding in a practically or statistically supported way.

- Paired trained-policy rescues versus signed LLR: **33**
- Paired trained-policy regressions versus signed LLR: **30**
- Identical outcomes: **4,123**
- Net paired improvement: **3 / 4,186 errors**
- Exact two-sided paired sign-test p-value: **0.801**
- Signed-LLR macro logical-error rate: **78.300%**
- Trained-policy macro logical-error rate: **78.263%**
- Macro difference: **0.037 percentage points** in the trained policy's favor

The trained policy differs from signed LLR on only five codes because signed LLR itself was the half-stabilizer leader for 12 of 19 codes. Across those five:

- 4D toric L=2 favors the trained policy by 9 pooled failures.
- Coprime BB-126, LP Tanner-1054, and T1-126 favor signed LLR by 2, 3, and 1 failures respectively.
- BB-108 ties in pooled failures, with 5 paired rescues and 5 paired regressions.

Among fixed branch selectors, signed LLR has the lowest macro logical-error rate (**78.300%**). The per-code trained policy is numerically lower only because its 4D-toric gain narrowly exceeds losses elsewhere; the paired evidence is consistent with no difference.

## Interpretation

Half-stabilizer support localization and random-error beam branching are not the same objective. A code-specific diagnostic can identify a degenerate stabilizer support without producing a generally superior branching order once masked min-sum BP, path pruning, and logical-coset selection interact.

The high pilot targets (65%, 82%, and 95% paper-policy logical error) make the requested 50-failure floor tractable. They also create saturated points, which are retained and marked in the report rather than used as strong policy-discrimination evidence. This campaign is paper-faithful in beam mechanics and configuration, but it is not a reproduction of the paper's circuit-level decoding curves.

## Artifacts

- `manifest.json`: complete configuration, code validation records, selected rates, stopping counts, and provenance.
- `general_summary.json`: 456 code-rate-policy summaries with Wilson intervals and paired rescue counts.
- `general_runs.csv.gz`: all 33,488 reported policy rows.
- `shards/`: independently written per-code run and summary files.
- `_COMPLETE.json`: artifact sizes and SHA-256 hashes.
