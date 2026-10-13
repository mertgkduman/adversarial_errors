# Quick Task Plan: Literature Diagnostic Winner Map

## Goal

Add a dedicated `Best-by-code map` subtab under **Diagnostics from the literature**. The page must derive all tied best diagnostics from the reviewed mean directed-AUROC rows, separate binary BP from BP4, preserve weak-winner caveats, and remain synchronized with the exhaustive campaign data.

## Tasks

1. Add a source-backed diagnostic-to-code winner map using the existing literature summary rows and stable report component IDs.
2. Insert the new page immediately after the Literature summary without changing the six metric pages or per-code pages.
3. Rebuild the split-data report, export the portable HTML, copy it to the existing delivery path, and verify navigation, values, responsive layout, and report status.
4. Record completion in the quick-task summary and project state, then commit the focused change atomically.

## Verification

- The Literature diagnostics subtab bar contains `Best-by-code map` immediately after `Summary`.
- The map contains all ten codes and both decoder modes, including every tied maximum rather than an arbitrary single winner.
- Color d=3 is explicitly labeled as a weak or reversed-direction winner.
- The data-app build and offline export succeed.
- Browser inspection confirms the new tab is navigable and its map is readable at desktop and narrow widths.
