# Phase 1 — UI Review

**Audited:** 2026-10-15
**Baseline:** Abstract 6-pillar standards (no `UI-SPEC.md` exists)
**Screenshots:** Not captured (no dev server on ports 3000, 5173, or 8080); the exact Phase 01 campaign was regenerated and its four static PNG artifacts were inspected

This phase has no web frontend. The applicable user interface is the installed CLI plus the generated Matplotlib research figures. Web-only concerns such as responsive breakpoints, DOM accessibility, icon labels, and application-shell color distribution are out of scope; the scores below assess terminal copy, error recovery, information hierarchy, and plot readability without inventing frontend requirements.

---

## Pillar Scores

| Pillar | Score | Key Finding |
|--------|-------|-------------|
| 1. Copywriting | 3/4 | Scientific terminology is precise, but operand help and plot identity are incomplete. |
| 2. Visuals | 2/4 | Generated plots are readable, but coincident traces conceal series and detached figures do not identify their run or code. |
| 3. Color | 3/4 | Bar colors are distinguishable, but line colors rely on Matplotlib defaults and include a red/green pairing without an explicit accessibility contract. |
| 4. Typography | 3/4 | Titles and axes are legible, but the trace legend is forced to a small 7-point size and dense labels are not optimized for publication use. |
| 5. Spacing | 2/4 | Constrained layout prevents clipping, but legends are placed inside the data region and visibly cover the right-hand bars. |
| 6. Experience Design | 2/4 | Valid campaigns complete cleanly, but missing/invalid files produce raw tracebacks and `summarize` emits a dense 194-line document without a concise human mode. |

**Overall: 15/24**

---

## Top 3 Priority Fixes

1. **Replace raw tracebacks with actionable CLI errors** — missing or invalid inputs currently force researchers to parse implementation details — catch expected file, TOML, JSON, and Pydantic failures; print a one-line cause and recovery hint to stderr; retain a debug flag for tracebacks.
2. **Make coincident traces scientifically visible** — exact overlap can make four plotted series appear to be one — use small multiples or add explicit difference/residual panels and markers so equality is demonstrated rather than visually hidden.
3. **Make every saved figure self-identifying and unobstructed** — generic titles and in-axis legends weaken comparison and can cover data — include code/run/sector metadata in a subtitle, use an explicit colorblind-safe palette, and place legends outside the axes.

---

## Detailed Findings

### Pillar 1: Copywriting (3/4)

- The top-level subcommands have concise, task-oriented help, and the domain description is appropriately specific (`src/adversarial_errors/cli.py:14-30`).
- **WARNING:** `run --config`, `run --output`, `replay --manifest`, `replay --output`, and the positional `summarize manifest` have no operand descriptions or meaningful metavars (`src/adversarial_errors/cli.py:23-31`). The help output therefore says only `--config CONFIG`, `--output OUTPUT`, and `manifest`, without explaining accepted input, overwrite behavior, or produced files.
- **WARNING:** Both figures use generic titles—`Half-stabilizer marginal trace` and `Tail-window ambiguity`—without the code family, distance, sector, representative, or run name (`src/adversarial_errors/experiments.py:239`, `src/adversarial_errors/experiments.py:262`). When figures are copied out of their run directory, their scientific identity is lost.
- The README gives a clear command sequence and explicitly explains validation, replay, summary, and artifact purpose (`README.md:35-64`, `README.md:103-112`).

### Pillar 2: Visuals (2/4)

- The trace figure has a clear title, labeled axes, a zero reference line, and consistent solid/dashed support encoding (`src/adversarial_errors/experiments.py:227-240`).
- **WARNING:** In the regenerated surface-d3 figure, all four series coincide exactly; only the last-rendered strokes remain visible. The legend claims four series, but the chart cannot visually prove whether the hidden series are equal or merely occluded. The color-d3 figure has the same overlap for multiple segments. Plotting all series on one axis without markers, transparency, facets, or a residual view makes the central degeneracy result ambiguous (`src/adversarial_errors/experiments.py:228-235`).
- **WARNING:** Neither chart includes run identity or provenance in the figure itself, although the files are intended as durable diagnostic artifacts (`README.md:103-112`). Add a subtitle containing at least code name, sector, run ID, iteration count, and tail window.
- **WARNING:** The temporal-mean chart shows grouped bars correctly, but it lacks value labels or uncertainty/context annotations. Near-equal values—precisely the phenomenon under study—must be inferred from axis ticks rather than stated.

### Pillar 3: Color (3/4)

- **WARNING:** No explicit plot palette is defined; both line and bar colors inherit Matplotlib defaults (`src/adversarial_errors/experiments.py:234-235`, `src/adversarial_errors/experiments.py:258-259`). This makes category semantics implicit and couples visual output to plotting defaults rather than a documented research-figure contract.
- **WARNING:** The four-line trace uses blue, orange, green, and red. Solid/dashed styles help distinguish support membership, but representative identity still depends mainly on hue, and the orange/red dashed pair is weak under common color-vision deficiencies. Assign representative by a colorblind-safe palette and support by line style/marker, then test grayscale export.
- The black zero line provides useful neutral contrast (`src/adversarial_errors/experiments.py:236`), and the two-color bar chart remains distinguishable in the inspected artifacts.

### Pillar 4: Typography (3/4)

- Figure titles, tick labels, and axis labels are readable in the generated 150-DPI images, and scientific notation such as `mean |time-averaged LLR / contrast|` is accurate (`src/adversarial_errors/experiments.py:237-239`, `src/adversarial_errors/experiments.py:261-262`).
- **WARNING:** The trace legend is hard-coded to 7 points to fit four verbose labels (`src/adversarial_errors/experiments.py:240`). That is notably smaller than the surrounding text and will degrade when figures are reduced for notebooks, papers, or slide decks. Shorten labels and preserve a publication-readable minimum size.
- **WARNING:** Labels such as `binary/complement: complement` are structurally accurate but cognitively dense. A two-level legend or faceted headings would communicate decoder/representative/support relationships more efficiently.

### Pillar 5: Spacing (2/4)

- `constrained_layout=True` and fixed aspect-conscious figure sizes prevent title and axis-label clipping in the inspected files (`src/adversarial_errors/experiments.py:227`, `src/adversarial_errors/experiments.py:257`).
- **WARNING:** Both legends are placed inside the plotting axes (`src/adversarial_errors/experiments.py:240`, `src/adversarial_errors/experiments.py:263`). In the regenerated temporal-mean figures, the upper-right legend visibly overlaps the right-hand orange bar, obscuring its top and weakening exact comparison.
- **WARNING:** The trace legend consumes a wide band of the upper data region. It happens to avoid the six-iteration Phase 01 traces, but it is not robust to other values or longer experiments. Reserve external legend space or use figure-level legends.
- The grouped-bar offsets and widths are internally consistent (`src/adversarial_errors/experiments.py:256-259`).

### Pillar 6: Experience Design (2/4)

- The happy path is strong: the CLI has distinct validate/run/replay/summarize tasks, resolved output is deterministic JSON, and a valid Phase 01 campaign produced both runs and all documented artifacts (`src/adversarial_errors/cli.py:35-55`, `README.md:35-64`).
- **WARNING:** Expected input failures are not handled at the CLI boundary. A missing `--config` file raises a full `FileNotFoundError` traceback through `load_campaign_config` (`src/adversarial_errors/cli.py:38-40`), and a missing summary manifest raises another traceback from `Path.read_text` (`src/adversarial_errors/cli.py:53-54`). These are ordinary user errors and should produce concise messages with nonzero status, not implementation stacks.
- **WARNING:** Argparse correctly handles mutually exclusive validation targets with a concise usage error (`src/adversarial_errors/cli.py:17-20`), showing the intended recovery quality is achievable elsewhere in the same command.
- **WARNING:** `summarize` serializes the complete nested code, pair, and decoder records (`src/adversarial_errors/cli.py:53-54`). The inspected surface-d3 summary is 194 lines, so the nominal human inspection command lacks a focal result. Preserve JSON for automation, but add a compact human default or `--format human|json` with outcome, equality proof, iteration status, and top diagnostics first.
- **WARNING:** CLI tests cover successful validation and campaign execution only (`tests/test_cli.py:6-33`); they do not assert user-facing messages for missing files, malformed TOML/JSON, unwritable outputs, or schema validation failures.

---

## Files Audited

- `.planning/phases/01-binary-adversarial-trace-mvp/01-01-PLAN.md`
- `.planning/phases/01-binary-adversarial-trace-mvp/01-02-PLAN.md`
- `.planning/phases/01-binary-adversarial-trace-mvp/01-01-SUMMARY.md`
- `.planning/phases/01-binary-adversarial-trace-mvp/01-02-SUMMARY.md`
- `.planning/phases/01-binary-adversarial-trace-mvp/01-CONTEXT.md`
- `src/adversarial_errors/cli.py`
- `src/adversarial_errors/experiments.py`
- `examples/phase1_binary.toml`
- `README.md`
- `pyproject.toml`
- `tests/test_cli.py`
- `tests/test_phase1_acceptance.py`
- Regenerated Phase 01 artifacts under `/tmp/adversarial-errors-ui-audit.jfOIuO/` (both `marginal_trace.png` and `temporal_mean.png` for surface-d3-x and color-d3-x)

Registry audit skipped: `components.json` is absent, so shadcn and third-party registry checks do not apply.
