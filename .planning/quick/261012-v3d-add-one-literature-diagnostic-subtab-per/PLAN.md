# Quick Task Plan: Literature Diagnostic Metric Tabs

## Goal

Add one nested report tab for each of the six literature-derived diagnostics. Every metric tab must present the binary BP and BP4 results together, define the score, explain its intended use, identify whether our implementation is exact or adapted, and summarize the source paper's tuning and evaluated codes.

## Tasks

1. Verify every formula, tuning choice, and paper code family against the primary paper.
2. Add six metric-centric tabs to the Literature diagnostics chapter without removing the existing summary or per-code tabs.
3. For each metric, show cross-code binary BP and BP4 aggregates, headline results, formula, description, source, paper settings, and paper code context.
4. Rebuild the source-backed app and portable report, verify the new tabs at normal and narrow widths, and record completion in planning state.

## Verification

- Six distinct metric tabs are present and navigable.
- Each metric tab contains exactly 20 aggregate rows: 10 codes x 2 decoders.
- Both binary BP and BP4 headline results are visible on every metric tab.
- All five paper links point to primary arXiv sources, and adaptations are explicitly labeled.
- The data-app build and offline export succeed, and the updated local preview renders without console errors.
