---
quick_id: 261013-upf
title: Add code-by-metric full-support and top-one recovery grids
status: complete
---

## Goal

Add code-column / metric-row percentage grids to the existing HTML report for exhaustive half-stabilizer experiments, covering both strict full-support recovery and deterministic leading-qubit recovery under binary BP and BP4.

## Tasks

- [x] Join the six literature-diagnostic full-support aggregates to the top-one campaign at matching code, decoder, and metric grain.
- [x] Add reviewed report rows with complete provenance to the HTML snapshot generator.
- [x] Add a dedicated literature subtab with four horizontally scrollable grids and exactly three percentage decimals per populated cell.
- [x] Rebuild the snapshot and report, verify representative values and rendered tab behavior, export the standalone HTML, and open the refreshed localhost preview.
- [x] Run relevant tests and commit the implementation and GSD bookkeeping.

## Scope note

The like-for-like grids use the six literature diagnostics and the 19 X-sector codes common to both exhaustive campaigns. This avoids mixing the smaller Z-sector candidate set or marginal-vector metrics whose full-support aggregates were not produced for the complete 19-code population.
