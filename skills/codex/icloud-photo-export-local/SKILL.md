---
name: icloud-photo-export-local
description: Use when the user wants to export originals from Apple Photos or iCloud Photos on a local Mac, inspect albums, plan exports, or recover media locally with the icloud-photo-export-local CLI or MCP server.
---

# iCloud Photo Export Local

Use this skill only for local macOS workflows that operate on the current Apple Photos library.

## Default workflow

1. Run `icloud-photo-export-local doctor` first.
2. If the user needs album discovery, run `icloud-photo-export-local albums list` or `albums list --match <keyword>`.
3. For large exports, prefer a dry-run or plan step before exporting.
4. Recommend external drives or `~/Pictures/iCloud Exports` for long library exports.
5. Remind the user that `Optimize Mac Storage` can delay exports because Photos may download originals first.
6. Prefer resumable batches when disk space is tight or the library is large.

## CLI examples

- Album export: `icloud-photo-export-local albums export --album "2025-01"`
- Album batch export: `icloud-photo-export-local albums export --album "2025-01" --batch-size 100`
- Full library batch export: `icloud-photo-export-local library export --batch-size 250`
- Wizard: `icloud-photo-export-local`

## MCP guidance

If the MCP server is configured, prefer these tools when they make the conversation cleaner:

- `doctor`
- `albums_list`
- `plan_album_export`
- `export_album`
- `plan_library_export`
- `export_library`

Use planning tools before long exports unless the user explicitly asks to start immediately.

## Extra reference

Read [references/workflows.md](references/workflows.md) for concrete album, batch, and full-library flows.
