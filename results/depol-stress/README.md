# Depolarizing stress-set archive

This archive studies perfect-syndrome IID depolarizing noise. A draw is in the **hard set** when every declared homogeneous BP4 and CSS-sector baseline returns an invalid syndrome. See [REPORT.md](REPORT.md) for the results and limitations, [config.json](config.json) for the fixed design, and [symmetric-settings.json](symmetric-settings.json) for the baseline settings. A hard-set fraction is not a logical error rate. Four randomized rescue runs on one draw are correlated.

## Environment

Run commands from the repository root. The recorded run used Python 3.12.2 and the adjacent `survey_bp` checkout and environment; [provenance.json](provenance.json) records source hashes, matrix hashes, package versions and checkout identities. The following paths reflect that environment; substitute an equivalent environment only after checking its source identities.

```bash
export OPENBLAS_NUM_THREADS=1 NUMBA_NUM_THREADS=1
export PYTHONPATH=src:scripts:../survey_bp/src
export DEPOL_PYTHON=../survey_bp/.venv/bin/python
```

Paulis are encoded as `I=0, X=1, Z=2, Y=3` (X is the low bit, Z the high bit); full syndromes list `Hx` checks followed by `Hz` checks. CSS rescue methods use independent X/Z components at probability `2p/3`; aSCED uses the joint depolarizing prior. Configured BP parameters, sweep budgets, stopping rules and work units are recorded in the implementation and report. Sector work sums both sectors; aSCED work sums its paths, so sweep counts are not equal operation counts across graph types.

## Replay and sample

Each draw address comprises format and root seed, code matrix hash, integer rate percent, stream and zero-based index. The SHAKE256 counter stream regenerates the Pauli and syndrome without storing them. Inspect an archived expanded hard draw and independently run the entire baseline screen:

```bash
$DEPOL_PYTHON scripts/depol_stress.py replay bb72 6 fresh 1968
$DEPOL_PYTHON scripts/depol_stress.py replay bb72 6 fresh 1968 --verify-hard
$DEPOL_PYTHON scripts/depol_stress.py list bb72 6 test
$DEPOL_PYTHON scripts/depol_stress.py list bb72 6 fresh
```

`replay` prints the reconstructed error, full syndrome and syndrome digest; `--verify-hard` additionally runs all baseline settings and prints the failing settings and hard status. It does **not** run the rescue methods or verify the logical class. `list` checks the catalog hash and matrix identity and prints accepted indices; `fresh` lists the expanded catalog when one exists. Examples for all cells are in [example-seeds.csv](example-seeds.csv).

To replay both baseline and rescue outputs and recompute their outcome classifications for that address:

```bash
$DEPOL_PYTHON - <<'PY'
from depol_stress import get_code, draw, shot_key, classify
from depol_stress_bp import Baselines
from depol_stress_rescue import Rescuers
from run_degeneracy_channel import syndromes
code = get_code('bb72')
e = draw(code, 6, 'fresh', 1968)
s = syndromes(code, e[None, :])[0]
bp = Baselines(code, .06, 50).run(s)
rescue = Rescuers(code, .06).run(s, shot_key('fresh', 1968))
print('baseline:', {k: classify(code, e, s, v) for k, v in bp.items()})
print('rescue:', {k: [classify(code, e, s, v) for v in runs] for k, runs in rescue.items()})
PY
```

To screen a reachable full syndrome directly and verify its obstruction certificate, the following is the syndrome of BB72 fresh address 2078. `screen` rejects unreachable perfect-measurement syndromes before running the portfolio:

```bash
$DEPOL_PYTHON scripts/depol_stress.py screen bb72 6 000000000000000000000000000000000000000000110000110000001000000000000000 --certify
```

The same archived address is a one-draw reproducibility example for certificate-filtered sampling. `--require-certificate` requires both a finite baseline failure and the quaternary and sector symmetry obstructions:

```bash
$DEPOL_PYTHON scripts/depol_stress.py sample bb72 6 --start 2078 --max-draws 1 --count 1 --require-certificate
```

`screen`, `sample` and `replay` also accept the path to an NPZ containing binary `hx` and `hz` arrays instead of a built-in code, and accept integer total depolarizing rates from 1 through 74 percent. `run` and `list` are restricted to configured archive cells.

For additional bounded fresh-stream sampling, choose a start beyond already-used addresses. This command searches at most 1,000 addresses beginning at 16,384, prints up to two hard draws and a final status/next-start record:

```bash
$DEPOL_PYTHON scripts/depol_stress.py sample bb72 6 --start 16384 --max-draws 1000 --count 2
```

The sampler may return fewer than requested. Reusing addresses repeats draws, not independent evidence. The expanded BB cohorts already use `fresh` indices 0–16383 at 6% and 0–4095 at 10% for each code and rate.

## Reproduce cells and derived artifacts

The following commands write or replace artifacts under this archive. They may be computationally expensive; `run` evaluates the requested configured cell, and `mine` evaluates the entire configured fresh cohort.

```bash
# A primary cell: train, test, pilot, or plant as defined in config.json.
$DEPOL_PYTHON scripts/depol_stress.py run bb72 6 test
# Fixed-size fresh IID search and short-circuit screen; 6 or 10%, bb72 or bb144.
$DEPOL_PYTHON scripts/depol_stress_mine.py bb72 6
# Summaries and figures from the completed primary and expanded cells.
$DEPOL_PYTHON scripts/depol_stress_analysis.py
$DEPOL_PYTHON scripts/depol_stress_figures.py
# Reconstruct all stream addresses and perform the archived output checks.
$DEPOL_PYTHON scripts/verify_depol_stress.py
```

The verifier checks recorded primary baseline validity masks and sweep counts for consistency across repeated syndromes, and checks the SPA and MS50 rescue records against their baseline counterparts. It reconstructs primary and expanded addresses and stream hashes. It reruns baseline and rescue outputs on selected primary and expanded probes and independently checks original-space syndrome and GF(2) row-space classification there. It does not rerun decoders on every archived draw. [verification.json](verification.json) records the counts and method of the completed verification. Matching a draw address alone does not establish decoder or logical-outcome reproducibility.

To reproduce the configured primary campaign, expanded cohorts, derived summaries, certificates, bounded leaders, and small/exact panels, the complete loop is:

```bash
for code in bell3 bell cube toric-state color toric toric4 bb18 hgp3 bb72 bb144; do
  for p in 2 6 10; do
    for stream in train test; do
      "$DEPOL_PYTHON" scripts/depol_stress.py run "$code" "$p" "$stream"
    done
    if [ "$p" = 6 ]; then
      "$DEPOL_PYTHON" scripts/depol_stress.py run "$code" "$p" plant
    fi
  done
done
for code in bb72 bb144; do
  for p in 6 10; do
    "$DEPOL_PYTHON" scripts/depol_stress_mine.py "$code" "$p"
  done
done
for code in bell3 bell cube toric-state color toric toric4 bb18 hgp3 bb72 bb144; do
  for p in 2 6 10; do
    if [ "$p" = 6 ]; then
      "$DEPOL_PYTHON" scripts/depol_stress_leaders.py "$code" "$p" --streams test plant
    else
      "$DEPOL_PYTHON" scripts/depol_stress_leaders.py "$code" "$p" --streams test
    fi
  done
done
for code in bb72 bb144; do
  for p in 6 10; do
    "$DEPOL_PYTHON" scripts/depol_stress_leaders.py "$code" "$p" --expanded
  done
done
for code in bell3 color; do
  for p in 2 6 10; do
    if [ "$p" = 6 ]; then
      "$DEPOL_PYTHON" scripts/depol_stress_leaders.py "$code" "$p" --streams test plant --verify-exhaustive --exact-screen
    else
      "$DEPOL_PYTHON" scripts/depol_stress_leaders.py "$code" "$p" --streams test --verify-exhaustive --exact-screen
    fi
  done
done
"$DEPOL_PYTHON" scripts/depol_stress_symmetry.py
"$DEPOL_PYTHON" scripts/depol_stress_certify_rows.py
"$DEPOL_PYTHON" scripts/depol_stress_certify_rows.py --expanded
"$DEPOL_PYTHON" scripts/depol_stress_analysis.py
"$DEPOL_PYTHON" scripts/depol_stress_figures.py
"$DEPOL_PYTHON" scripts/verify_depol_stress.py
```

This loop overwrites generated files and can take substantial time. The symmetry command writes the physical witness panel and the exact small-code panel to `symmetry/`; the leader commands create the independent bounded searches and exact screens in `leaders/`. The loop excludes the optional preliminary pilot cells.

To optionally render the existing report as a PDF, install Pandoc and the Python `typst` package in the selected environment, then run:

```bash
"$DEPOL_PYTHON" scripts/typeset_intervention_report.py --directory results/depol-stress --title 'A replayable stress channel for depolarizing BP decoding' --date 2026-12-01 --filename depolarizing-stress.pdf \
  --page-before 'How often the channel occurs' --page-before 'Rescue inside and outside the channel' \
  --page-before 'Which failures have a symmetry proof?' --page-before 'Using and storing the channel'
```

Leader analysis enumerates Pauli words through weight three; it is a bounded physical-weight search, not a full posterior calculation. The `--expanded` variant also checks existence of weight-four words where none was found at weight three. The exact screen is restricted to codes of at most nine qubits.

```bash
$DEPOL_PYTHON scripts/depol_stress_leaders.py bb72 6 --streams test plant
$DEPOL_PYTHON scripts/depol_stress_leaders.py bb72 6 --expanded
$DEPOL_PYTHON scripts/depol_stress_leaders.py bell3 6 --streams test plant --verify-exhaustive --exact-screen
```

Certificates are sufficient obstructions under symmetry-preserving arithmetic, not necessary conditions. The primary audit independently checks certificates for every hard test/plant row and the first 16 non-hard controls per cell; it records and replays native finite-precision disagreements. The expanded audit covers every cataloged fresh hard row. Incomplete primary cells are skipped.

```bash
$DEPOL_PYTHON scripts/depol_stress_certify_rows.py
$DEPOL_PYTHON scripts/depol_stress_certify_rows.py --streams pilot
$DEPOL_PYTHON scripts/depol_stress_certify_rows.py --expanded
```

The theorem, fixtures, and finite-precision caveat are explained in [symmetry/README.md](symmetry/README.md). Certificates do not assert that a finite-precision implementation preserves exact color equality.

## Archive key

- `config.json`: code/rate grid, stream sizes, root seed, and sampling budgets. `provenance.json`: actual recorded source/package and matrix identities. `verification.json` and `repository-tests.log`: completed validation evidence.
- `metadata/{code}-p{percent}-{stream}.json`: primary draw counts, accepted count, matrix identity, stream digest and catalog digest. `rows/` contains compressed JSONL in draw order. Each row has index `i`, syndrome digest `sid`, `hard`, `bp`, and, outside train, `rescue`.
- `bp` entries are `[outcome, sweeps]`; each `rescue` entry is a list of those pairs. Outcomes are `0` invalid syndrome, `1` valid but wrong logical class, `2` valid and correct logical class. PriorTilt and Relay have four indexed seed trials; other methods have one. `sid` identifies a syndrome, not a unique physical error.
- `catalog/*.idx`: increasing accepted draw indices encoded as unsigned LEB128 gaps from the previous index, initially `-1`. Digests are in the matching metadata. They are address catalogs rather than stored syndromes or errors.
- `expanded/{code}-p{percent}.{json,jsonl.gz,idx}`: fixed-size fresh BB cohorts. JSON contains total draws, hard counts, identities and aggregated method outcomes; JSONL contains accepted draws only, with index, syndrome digest and rescue outcomes. The index is encoded identically to the primary catalogs.
- `certificates/`: compressed JSON containing regenerated syndromes, equitable partitions, witnesses and flags. Primary control discrepancies include native candidate, outcome and work. `leaders/`: bounded-search rows and summaries, plus exact-screen results where run. `symmetry/`: theorem and fixture evidence.
- `mass.csv`, `outcomes.csv`, `tuning.csv`, `rescue-cascade.csv`, `expanded-summary.csv`, `storage.csv`, and the PNGs are derived summaries. Group `inside` denotes the hard set and `outside` its complement; outcome tables distinguish validity from logical correctness.

The [checksum manifest](SHA256SUMS) fingerprints the deposited artifact bytes. To check this copy, run `(cd results/depol-stress && sha256sum --quiet -c SHA256SUMS)` from the repository root. Regenerated elapsed times and compressed-file timestamps can differ. Stream and catalog digests check the underlying replayable samples.
