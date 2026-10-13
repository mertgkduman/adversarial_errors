# Suppression-regime beam-policy campaign

This campaign replaces the retired high-noise general-decoding campaign. It evaluates ordinary independent binary X errors with perfect syndromes on 19 codes using the paper-style `beam8_230iters` min-sum configuration. All branch policies see identical paired errors.

## Rate selection and stopping

- Candidate physical rates were scanned from high to low on an excluded qualification stream.
- A candidate passed when the 95% Wilson upper bound for the lowest-failure operational decoder was below 0.8 times the physical error rate.
- Fresh evaluation errors were used at 0.8, 0.9, and 1.0 times the qualified maximum.
- Every code-rate stream continued until the lowest-failure operational decoder had at least 50 logical failures.
- The archive contains 57 code-rate points, 1,173,445 paired errors, and 9,387,560 reported policy outcomes.

## Suppression audit

- At the largest reported rate, the best decoder had logical error below physical error for 19/19 codes.
- The paper signed-LLR policy also had logical error below physical error for 19/19 largest-rate points.
- Across all three rates, 56/57 points showed observed suppression.
- The exception is color-code distance 3 at p=0.0005: 50/96,112 = 0.0005202 logical error, slightly above p. Its largest point p=0.0008 did suppress: 0.0006509 logical error.
- Exhaustive single-qubit evaluation explains that exception: every operational policy fails one single-qubit location under first-valid-return semantics, so strict suppression cannot be certified as p approaches zero.

## Policy result

The paper signed-LLR accumulation selector remains the best fixed selector:

- Paper signed-LLR macro logical error: 0.00717761.
- Per-code half-stabilizer-trained selector macro logical error: 0.00723068.
- Paired trained-policy rescues/regressions versus paper: 35/73 over 1,173,445 errors.
- Two-sided paired sign-test p-value: 0.00032584, favoring the paper selector.

The half-stabilizer diagnostic leader therefore does not improve general beam decoding in this suppression-regime campaign. It ties the paper selector on 14 codes, is better on 2, and worse on 3.

## Artifacts

- `manifest.json`: configuration, qualification traces, exhaustive single-error floor, and per-code rate records.
- `general_summary.json`: all 456 code × rate × reported-policy summaries.
- `general_runs.csv.gz`: every trial-level policy outcome.
- `shards/`: independently written per-code run and summary files.
- `_COMPLETE.json`: hashes and sizes of the merged artifacts.
