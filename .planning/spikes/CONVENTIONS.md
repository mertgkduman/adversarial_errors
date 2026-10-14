# Spike Conventions

Patterns and stack choices established across spike sessions. New spikes follow these unless the question requires otherwise.

## Stack

- Use the project Python environment with `PYTHONPATH=.:src .venv/bin/python` so spike scripts exercise the owned decoder and code constructors directly.
- Use NumPy and the project's prepared Tanner graphs for experiments. Keep durable tabular runs in compressed CSV and structured metadata, summaries, and event logs in JSON.
- Build standalone HTML views with embedded data and no external runtime dependencies. Reports must remain usable from a static file or a local HTTP server.

## Structure

- Each spike lives in `.planning/spikes/NNN-descriptive-name/` with `README.md`, one or more runnable scripts, `verify.py`, `events.json`, machine-readable results, and `index.html`.
- Comparison variants share a number with letter suffixes and are interpreted head-to-head.
- Long rate campaigns checkpoint each completed rate independently so a resumed run skips verified completed work.

## Patterns

- Run selectors on identical paired physical errors. Signed LLR accumulation remains the path-pruning score; the branch-variable selector is the only controlled decoder change.
- Report the evidence chain separately: diagnostic localization, root branch opportunity, terminal-path disagreement, paired logical rescues/regressions, and IID logical-error rates.
- Use balanced-by-weight supports for broad discovery and deterministic archived-failure replay for rare structured failure manifolds. Neither is an IID performance estimate.
- Validate half/complement syndrome equivalence before interpreting adversarial results. For multi-stabilizer constructions, validate every degenerate variant.
- Confirmation curves descend through rates with logical/physical error ratio below one and stop only after both policies reach the common failure target.
- Record ISO-timestamped forensic events, deterministic seeds, code hashes, decoder configuration, progress, runtime, and exceptions.
- Treat path disagreement without a rescue/regression imbalance as a negative transfer result, not success.

## Tools & Libraries

- Prefer `adversarial_errors.beam.run_prepared_binary_beam_search_many` to share the root BP state across selector comparisons.
- Use `BeamSearchConfig.paper_beam8(rate)` unless decoder architecture is itself the spike variable.
- Use exact two-sided paired sign tests on rescue/regression counts; use Wilson intervals for per-policy logical-error rates.
- Avoid pandas in spike verification because it is not part of the locked runtime. Python's `csv`, `gzip`, and `json` modules are sufficient and keep verifiers portable.
