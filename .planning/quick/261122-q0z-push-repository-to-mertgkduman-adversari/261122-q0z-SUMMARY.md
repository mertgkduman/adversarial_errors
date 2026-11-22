---
quick_id: 261122-q0z
status: complete
date: 2026-11-22
description: Push repository to mertgkduman/adversarial_errors on GitHub
---

# GitHub publication complete

Published main to https://github.com/mertgkduman/adversarial_errors and established origin/main as its upstream. The initial remote and local main both resolved to c643c5e47a59b20693f38a7f34b0ed06ff287878 after the successful push. SSH uses the existing authenticated mertgkduman identity.

## Large-file handling

Three report paths contained historical blobs above GitHub's 100 MiB limit. Migrated only these paths to Git LFS, including all 22 historical versions (2.1 GB), and uploaded all LFS objects successfully:

- results/adversarial-errors-report.html
- results/html-report-snapshot.json
- results/general_beam_performance_suppression/general_runs.csv.gz

The migration preserves file contents, commit messages, authors, timestamps, and parent ordering. Commit IDs change because report blobs are now represented by LFS pointers. The original history remains available locally through codex/backup-before-github-lfs-20261122 at df887b0cc50075462bff7122ec9f6390a61e7886. The commit mapping is stored locally in .git/github-lfs-object-map.csv.

README retrieval instructions were added in 9c91329. The .gitattributes file records the three exact LFS paths.

## Verification

- Verified all 99 pre-completion commits preserve their metadata and parent sequence, and only the three report paths plus .gitattributes changed during migration.
- Computed SHA-256 hashes of all 22 original report versions and matched them to their LFS object identities and sizes.
- Verified the three materialized report files retain their original content hashes.
- Git LFS integrity checks passed; no ordinary blob reachable from main exceeds 100 MiB.
- Confirmed the initial successful push created main and configured its upstream.
- Restored and hash-checked all pre-existing local changes: .planning/state.json, .gsd/dispatch-isolation-sentinel.json, and .planning/milestone.lock. They remain local.
- Application source was unchanged; application tests were unnecessary for publication and documentation changes.

Local verification records are stored in .git/github-publication-before.json and .git/github-lfs-verification.json. The final workflow-record commit is pushed after this summary is committed, followed by another remote/local SHA comparison.
