# Python CLI

`icloud-photo-export-local` is a local-first macOS CLI for exporting original files from Apple Photos albums or from the full iCloud Photos library.

## What it is for

Use the CLI when you want:

- a direct terminal workflow
- a guided wizard on the local Mac
- resumable album exports
- resumable full-library snapshot exports
- a tool that avoids private iCloud APIs and browser scraping

## Requirements

- macOS
- the local `Photos` app
- the target iCloud account already signed into `Photos`
- permission for the terminal app to control `Photos`

## Install

### Dependency-free

```bash
sh scripts/install.sh
```

This installs:

- `~/.local/bin/icloud-photo-export-local`
- `~/.local/bin/icloud-photo-export-local-mcp`

### Custom prefix

```bash
PREFIX="$HOME/.local" sh scripts/install.sh
```

### pip install

```bash
python3 -m pip install .
```

## Default workflow

### 1. Check the environment

```bash
icloud-photo-export-local doctor
```

### 2. List albums

```bash
icloud-photo-export-local albums list
icloud-photo-export-local albums list --match 2025
```

### 3. Start the wizard

```bash
icloud-photo-export-local
```

The wizard helps with:

- readiness checks
- album vs full-library selection
- batch export vs full export
- recommended output paths
- dry-run vs real export

## Common commands

### Export one album

```bash
icloud-photo-export-local albums export --album "2025-01"
```

### Export one album to a custom path

```bash
icloud-photo-export-local albums export \
  --album "2025-01" \
  --out ~/Pictures/iCloud\ Exports/Albums/2025-01
```

### Batch export an album

```bash
icloud-photo-export-local albums export \
  --album "2025-01" \
  --batch-size 100
```

### Dry-run an album export

```bash
icloud-photo-export-local albums export \
  --album "2025-01" \
  --batch-size 100 \
  --dry-run
```

### Export the full library

```bash
icloud-photo-export-local library export
```

### Batch export the full library

```bash
icloud-photo-export-local library export --batch-size 250
```

### Dry-run the first N library items

```bash
icloud-photo-export-local library export --limit 100 --dry-run
```

## Resume model

Resumable modes write a local manifest in the output directory:

```text
.icloud-photo-export-local-manifest.json
```

The manifest records:

- export mode
- completed media item IDs
- completed year/month buckets

If the process stops, rerun the same command against the same output directory. The CLI skips items already recorded in the manifest.

## Output layout

Full-library exports are grouped by year and month:

```text
Library Snapshot 2026-03-14/
  2024/
    12/
  2025/
    01/
  unknown-date/
```

Batch album exports use the same year/month bucket layout.

## Safety notes

- If `Optimize Mac Storage` is enabled, Photos may download originals before export finishes.
- Full-library exports can require a large amount of disk space.
- External drives are often a better target than the internal SSD.
- The tool does not delete files from iCloud or from the Photos library.

## Related docs

- [Root README](../../README.md)
- [MCP guide](../mcp/README.md)
- [Integration guide](../integrations/README.md)
