---
name: icloud-photo-export-local
description: Use when the user wants to export originals from Apple Photos or iCloud Photos on a local Mac, inspect albums, or plan local photo recovery with icloud-photo-export-local.
---

# iCloud Photo Export Local

Use this skill for local macOS photo export tasks only.

## Recommended flow

1. Run `icloud-photo-export-local doctor` before the first export.
2. Use `icloud-photo-export-local albums list` to discover album names.
3. Prefer `--dry-run` or a planning step before long exports.
4. For large libraries, recommend `--batch-size` and an external drive.
5. Warn that `Optimize Mac Storage` may cause Photos to fetch originals before export completes.

## Useful commands

- `icloud-photo-export-local`
- `icloud-photo-export-local doctor`
- `icloud-photo-export-local albums list --match 2025`
- `icloud-photo-export-local albums export --album "2025-01"`
- `icloud-photo-export-local library export --batch-size 250`

## Claude Code command pack

If the repo command pack is installed, these shortcuts are available:

- `/icloud-photo-export-local:doctor`
- `/icloud-photo-export-local:list-albums`
- `/icloud-photo-export-local:export-album`
- `/icloud-photo-export-local:library-snapshot`
