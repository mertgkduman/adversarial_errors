# Short min-sum baseline and invalid-only rescue

This study uses perfect CSS syndromes and iid depolarizing physical errors. The baseline is a single deterministic, code-specific min-sum setting, selected using the independent train stream and held fixed across rates. Its cap depends on code size. Selection maximizes mean training logical success over the three rates, then minimizes actual mean summed sweeps, then breaks ties by fixed grid order. `design.json` specifies the panel, budgets, streams, grid and rescue seed. `frozen.json` records the chosen settings and matrix hashes; test decoding reads that file and checks its grid, hash and cap.

The five Phase 14 rescue methods are evaluated separately on the **same baseline-invalid test shots**. A single paired controller seed per shot is used (`controller_seed_index` 0); no seed is selected using the outcome. First-valid baseline results are terminal, including valid logical errors. Consequently, for each physical shot and each method, cascade correctness is at least baseline correctness: baseline-correct shots are unchanged and only baseline-invalid shots may be newly correct. This guarantee concerns correctness, not cost: additional decoder work occurs on invalid shots, and valid wrong results cannot be repaired by this cascade. Different methods' sweep counts sum actual iterations over sectors or aSCED paths; they are not normalized across graph sizes or binary versus quaternary operations.

The stored stress catalog selects physical errors E for which the frozen baseline fails, either by invalid syndrome or by a valid logical error. Under iid drawing, rejection sampling estimates the physical-error distribution conditioned on that event, P(E | baseline fails). The invalid catalog conditions on the narrower event of baseline syndrome failure and is the rescue cohort. Neither catalog samples syndromes uniformly: their syndrome frequencies are induced by the channel and conditioning. For a fixed syndrome s, a deterministic baseline's invalidity is determined by s, while logical failure may vary over physical errors with that syndrome. Thus the stress catalog's conditional distribution is P(E | s) truncated to errors that fail the baseline, renormalized when that event has positive probability. It does not give the full P(E | s) for valid baseline syndromes and does not include correctly decoded errors. The finite catalog is an empirical sample, not an exhaustive list of failing errors.

## Files

- `design.json`: planned code/rate grid, training/test sample counts, seed, budgets and method order.
- `train/<code>.json`: training counts, stream hash, settings, outcomes and timing by rate.
- `frozen.json`: separately frozen per-code local and leave-one-code-out indices and pooled index, with the parameter grid and matrix identities. Preserve an independent copy before retraining.
- `cells/<code>-p<percent>.json`: test metadata, stream hash, setting indices, catalog counts and hashes, and measured timings.
- `cells/<code>-p<percent>.npz`: per-shot `*_outcome` and `*_work` for local and control policies; `rescue_outcome` and `rescue_work` are matrices indexed by invalid shots in ascending physical address, then metadata `methods` order. Outcomes are 0 invalid, 1 valid logical wrong, 2 correct.
- `cells/<code>-p<percent>.stress.idx` and `.invalid.idx`: sorted absolute test-stream addresses, encoded as unsigned LEB128 gaps from an initial index of -1. The JSON stores SHA-256 and count; `list` verifies the hash.
- `confirmation-design.json`: post-primary confirmation code/rate counts, fresh start address and the required SHA-256 of the unchanged frozen settings.
- `confirmation/`: confirmation cell JSON, NPZ and index files with the same structure and outcome codes as `cells/`.
- `pilot.jsonl`: preliminary run, separate from the frozen test results.

## Reproduction and use

From the repository root, using the environment used for this study:

```bash
export PYTHONPATH=src:scripts:../survey_bp/src
export SHORT_MS_PYTHON=../survey_bp/.venv/bin/python
```

The examples below were checked against the current frozen color-code cell. Rates are integer percentages; `decode`, `replay` and `sample` accept 1 through 74, while archived primary test cells use 2, 6 and 10. `replay` uses an absolute test-stream address. `decode` accepts one digit per X-check row followed by one per Z-check row, and rejects unreachable syndromes. Its input contains no physical error, so it reports validity, not logical correctness. The optional rescue runs only if the baseline is invalid.

```bash
$SHORT_MS_PYTHON scripts/short_ms_study.py list color 6 --invalid-only
$SHORT_MS_PYTHON scripts/short_ms_study.py replay color 6 50000 --rescue BPGD
$SHORT_MS_PYTHON scripts/short_ms_study.py decode color 6 000000 --rescue BPGD
$SHORT_MS_PYTHON scripts/short_ms_study.py sample color 6 --start 50000 --count 1 --max-draws 100
```

`list` without `--invalid-only` lists all stress addresses; add `--confirmation` to read a confirmation catalog. `decode --controller-address` sets the address used for a stochastic rescue (default 0); to reproduce a replay rescue use the same absolute address. `sample` deterministically scans test-stream addresses for baseline failures, including valid logical errors, and prints the next address; it may return fewer than requested when the draw limit is reached. It does not require stored cell catalogs. `replay` regenerates the physical error and reports its logical outcome; a syndrome digest is an identifier, not a collision-proof replacement for the syndrome.

To reproduce the full frozen study, first preserve the existing freeze independently, run all training cells, freeze the new selection, compare the files, and only then regenerate test cells. These commands overwrite files in this results directory; keep a separate copy of any results needed for comparison. Runs can be computationally expensive, especially for the largest codes and aSCED splitter construction.

```bash
cp results/short-ms/frozen.json /tmp/short-ms-frozen-before.json
for code in color bb18 hgp3 bb72 bb90 bb108 gb126 bb144 gb154 gb254 bb288 hgp450; do
  $SHORT_MS_PYTHON scripts/short_ms_study.py train "$code"
done
$SHORT_MS_PYTHON scripts/short_ms_study.py freeze
cp results/short-ms/frozen.json /tmp/short-ms-frozen-reproduced.json
cmp /tmp/short-ms-frozen-before.json /tmp/short-ms-frozen-reproduced.json
for code in color bb18 hgp3 bb72 bb90 bb108 gb126 bb144 gb154 gb254 bb288 hgp450; do
  for rate in 2 6 10; do
    $SHORT_MS_PYTHON scripts/short_ms_study.py test "$code" "$rate"
  done
done
```

Train and test use separate named deterministic streams even though their start addresses match. Do not interpret the unpaired training sweep as a test estimate. aSCED uses a qualified two-splitter construction; a code for which the splitter search is exhausted raises an error rather than silently contributing a failure.

## Independent confirmation

After inspecting the primary analysis, three codes (bb72, bb144 and hgp450) were selected for a fresh confirmation at 6%, 8% and 10%. The 8% rate was not part of the 2%, 6%, 10% training grid; it probes interpolation with the frozen settings, without retuning. Code and rate selection is post hoc, so these results should be interpreted as confirmation of the selected follow-up, not as a preregistered claim across the full panel. The confirmation uses the test stream at fresh absolute addresses starting at 100000, disjoint from the primary test addresses, and the sample counts are fixed in `confirmation-design.json`. The command checks the frozen file's SHA-256 before running. The same single paired rescue seed rule applies.

Regenerate all nine confirmation cells only after restoring the exact freeze specified by the design; these commands overwrite the existing confirmation cells:

```bash
for code in bb72 bb144 hgp450; do
  for rate in 6 8 10; do
    $SHORT_MS_PYTHON scripts/short_ms_study.py confirm "$code" "$rate"
  done
done
$SHORT_MS_PYTHON scripts/short_ms_study.py list bb72 8 --confirmation --invalid-only
$SHORT_MS_PYTHON scripts/short_ms_study.py replay bb72 8 100000 --rescue BPGD
```

The confirmation catalogs select failures by the same rules as the primary catalogs. `replay` needs no confirmation flag because an absolute address and rate identify the test-stream draw.

## Reuse the deployed decoder

For a sequence of measured syndromes, construct one `FrozenDecoder` per code, rate and rescue method. It caches the native min-sum graph and constructs the rescue engine on the first invalid result. Supply the complete Hx-then-Hz measurement vector. A distinct public address selects a reproducible controller trial when the fallback is randomized.

```python
from short_ms_study import FrozenDecoder

decoder = FrozenDecoder('bb144', 6, rescue='aSCED')
for address, syndrome in enumerate(measured_syndromes):
    correction, work = decoder.decode(syndrome, address=address)
```

The [report](short-minsum-stress.pdf) and [examples](examples.json) use the recorded primary or confirmation addresses. The paired control table compares locked settings on the same shots. The cascade table gives newly correct, newly wrong, remaining invalid, and unconditional and conditional rates. Its Wilson intervals describe new correct outcomes among all IID draws for one fixed decoder and cohort. Pooled results weight shots as collected. The horizon table compares fixed settings on the entire original test panel.

```bash
"$SHORT_MS_PYTHON" scripts/short_ms_summary.py
"$SHORT_MS_PYTHON" scripts/short_ms_plot.py
"$SHORT_MS_PYTHON" scripts/short_ms_horizons.py
"$SHORT_MS_PYTHON" scripts/verify_short_ms.py
"$SHORT_MS_PYTHON" scripts/typeset_intervention_report.py --directory results/short-ms \
  --title 'A short min-sum baseline for depolarizing QLDPC stress tests' \
  --filename short-minsum-stress.pdf --date 2026-12-01 \
  --page-before 'Tuning across codes' --page-before 'Which failures can the cascade recover?' \
  --page-before 'What the last sweeps bought'
```

Rendering requires Pandoc on PATH and the Python Typst binding. [Source identities](provenance.json) and [artifact checksums](SHA256SUMS) describe the deposited version. Byte hashes of timing records may change on re-execution. Use the stream and catalog digests for draw identity.
