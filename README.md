# icloud-photo-export-local

Local-first macOS CLI for exporting original files from Apple Photos albums or from the full iCloud Photos library.

[简体中文说明](README.zh-CN.md) | [Privacy](PRIVACY.md) | [MIT License](LICENSE)

## Overview

`icloud-photo-export-local` is built for a specific pain point: getting original photos and videos back out of iCloud Photos in a controlled, resumable way.

Instead of using private iCloud APIs or browser automation, it drives the local macOS `Photos` app through the official scripting interface that Apple exposes to automation tools. That keeps the tool simple, inspectable, and easy for other people to trust.

## Key Features

- Interactive wizard by default
- Local environment checks with `doctor`
- Album discovery with `albums list`
- Single-album export and batch album export
- Full-library snapshot export
- Resume support with a local manifest
- Recommended output paths, including external drives when available
- No built-in telemetry, analytics, sync service, or cloud upload

## How It Works

The tool runs entirely on the local Mac:

1. It talks to the local `Photos` app through AppleScript/JXA.
2. It reads album names or media item metadata from the currently signed-in Photos library.
3. It exports original files to a directory you choose.
4. For resumable exports, it stores a local manifest in the export directory.

It does not log in to iCloud directly, scrape the web app, or send media metadata to a remote server.

## Compatibility

- macOS only
- Requires the local `Photos` app
- Requires the target iCloud account to already be signed into `Photos`
- Requires macOS Automation approval for the terminal or app that runs the command
- Works best when you run `icloud-photo-export-local doctor` before the first export

## Install

### Recommended: dependency-free install

```bash
sh scripts/install.sh
```

This installs the command to:

```bash
~/.local/bin/icloud-photo-export-local
```

### Custom prefix

```bash
PREFIX=/tmp/icloud-photo-export-demo sh scripts/install.sh
```

### Optional: pip install

If your Python environment already has `setuptools`, you can also install with:

```bash
python3 -m pip install .
```

## Quick Start

### 1. Run the wizard

```bash
icloud-photo-export-local
```

The default wizard guides you through:

- environment checks
- album vs full-library selection
- full export vs batched export
- recommended output path selection
- dry-run or real export

### 2. Check readiness manually

```bash
icloud-photo-export-local doctor
```

### 3. List albums

```bash
icloud-photo-export-local albums list
icloud-photo-export-local albums list --match 2025
```

## Common Workflows

### Export a single album

```bash
icloud-photo-export-local albums export --album "2025-01"
```

### Export a single album to a custom directory

```bash
icloud-photo-export-local albums export \
  --album "2025-01" \
  --out ~/Downloads/exports/2025-01
```

### Export a single album in resumable batches

```bash
icloud-photo-export-local albums export \
  --album "2025-01" \
  --batch-size 100
```

### Dry-run a single album export

```bash
icloud-photo-export-local "2025-01" --dry-run
```

### Export a full-library snapshot

```bash
icloud-photo-export-local library export
```

### Export a full-library snapshot in batches

```bash
icloud-photo-export-local library export --batch-size 250
```

### Dry-run only the first N library items

```bash
icloud-photo-export-local library export --limit 20 --dry-run
```

## Command Reference

### `wizard`

```bash
icloud-photo-export-local wizard
```

Starts the interactive guided flow. This is also the default when no arguments are provided.

### `doctor`

```bash
icloud-photo-export-local doctor
```

Checks:

- platform
- macOS version
- presence of the `Photos` app
- presence of the Photos scripting dictionary
- `osascript` availability
- free disk space under the current home directory
- reminder about Automation approval

### `albums list`

```bash
icloud-photo-export-local albums list
icloud-photo-export-local albums list --match travel
```

Lists album names available in the current Photos library.

### `albums export`

```bash
icloud-photo-export-local albums export --album "2025-01"
```

Useful options:

- `--out <path>`: choose a target directory
- `--batch-size <n>`: export only N new items this run
- `--limit <n>`: only inspect the first N media items
- `--dry-run`: show the plan without exporting
- `--force`: allow export into an existing directory
- `--no-open`: do not auto-open `Photos`

### `library export`

```bash
icloud-photo-export-local library export
```

Useful options:

- `--out <path>`: choose a target directory
- `--batch-size <n>`: export only N new items this run
- `--limit <n>`: only inspect the first N items
- `--dry-run`: show the plan without exporting
- `--force`: allow export into an existing directory without an existing manifest
- `--json`: print a machine-readable summary
- `--no-open`: do not auto-open `Photos`

## Resume Behavior

Resumable exports store progress in:

```bash
.icloud-photo-export-local-manifest.json
```

The manifest stays in the export directory and records:

- export mode
- completed media item IDs
- completed year/month buckets

On the next run, the tool uses that manifest to skip items that were already exported.

## Output Layout

Full-library exports are organized by year and month when a media date is available:

```text
Library Snapshot 2026-03-14/
  2024/
    12/
  2025/
    01/
  unknown-date/
```

Batch album exports also use year/month buckets to reduce filename collisions.

## Safety Notes

- This tool exports files from the currently open Photos library on the current Mac.
- If `Optimize Mac Storage` is enabled, Photos may need time to download originals from iCloud.
- Full-library exports can require a large amount of disk space.
- The wizard will recommend output paths, but you should still confirm them before a long export.
- Do not commit exported media or local manifests into your Git repository.

## Privacy

This project is local-first and intentionally minimal. See [PRIVACY.md](PRIVACY.md) for the exact privacy model.

Short version:

- no built-in network requests
- no telemetry
- no analytics
- no remote upload

## Troubleshooting

### The tool cannot control Photos

Check:

- `System Settings > Privacy & Security > Automation`
- whether your terminal app is allowed to control `Photos`

### `doctor` warns about disk space

Use a larger destination, ideally an external drive, before starting a full-library export.

### The export seems slow

If `Optimize Mac Storage` is enabled, `Photos` may be downloading originals from iCloud in the background before export completes.

### A previous run was interrupted

Re-run the same command with the same output directory. If the manifest is present, the tool will resume.

## Development

Run tests:

```bash
python3 -m unittest discover -s tests
```

## License

MIT. See [LICENSE](LICENSE).
