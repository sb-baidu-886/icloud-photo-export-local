---
description: Export originals from a named Apple Photos album with icloud-photo-export-local. Accepts the album name as the argument.
---

# Export Album

Treat `$ARGUMENTS` as the exact album name.

Before exporting:

1. Run `icloud-photo-export-local doctor`
2. If disk space looks tight, recommend a custom output path under an external drive or `~/Pictures/iCloud Exports`
3. If the album may be large, start with a dry-run:

```bash
icloud-photo-export-local albums export --album "$ARGUMENTS" --dry-run
```

If the user wants the real export, run:

```bash
icloud-photo-export-local albums export --album "$ARGUMENTS"
```

Summarize the chosen output path and the final result.
