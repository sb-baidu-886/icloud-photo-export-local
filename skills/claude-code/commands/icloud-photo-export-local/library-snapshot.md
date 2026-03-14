---
description: Plan or run a resumable full-library snapshot export with icloud-photo-export-local.
---

# Library Snapshot

Run `icloud-photo-export-local doctor` first.

If the user did not explicitly ask to start a full export immediately, begin with:

```bash
icloud-photo-export-local library export --limit 100 --dry-run
```

For a safer real run on large libraries, prefer batches such as:

```bash
icloud-photo-export-local library export --batch-size 250
```

Recommend an external drive or `~/Pictures/iCloud Exports` for large exports. Mention that Photos may need time to download originals from iCloud first.
