# Phase 16 verification

- Rebuilt and checked all 36 code-rate data records against archived cells and rescue counts. Exercised every interactive code/rate selection and checked its invalid, wrong and rescue categories.
- Checked every local page resource and section anchor. Rendered the page in headless Chromium at desktop and mobile viewport sizes and checked the resulting layout. Chromium's rendered DOM contained the initial BB72 table and all selectors.
- Checked the LFS report object is available from GitHub media with cross-origin access, and provided both in-browser opening and file download. The existing Git LFS pointers match the published main branch.
- Published commit 3907286 to main. The live Pages root, JavaScript, CSS, original-report loader, both checked PDFs, and representative figures returned HTTP 200 with correct content types. Live headless Chromium rendered the BB72 interactive results.
