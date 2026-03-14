# icloud-photo-export-local

A macOS CLI for exporting original files from Photos albums or from the full iCloud Photos library.

The tool is local-first: it drives the macOS `Photos` app on the current machine and does not ship with any network or telemetry behavior.

## What v2 adds

- default interactive wizard with environment checks and path recommendations
- `doctor` to check local readiness
- `albums list` to discover album names
- `albums export` for explicit album exports
- `library export` for full-library snapshot exports
- resumable re-runs using a local manifest
- generic docs and examples suitable for sharing

## Compatibility

- macOS only
- Requires the local `Photos` app
- Requires the target iCloud account to be signed into `Photos`
- Requires macOS Automation approval for the host terminal/app
- Run `icloud-photo-export-local doctor` on each Mac before first use

## Install

Recommended, dependency-free install:

```bash
sh scripts/install.sh
```

Or install into a custom prefix:

```bash
PREFIX=/tmp/icloud-photo-export-demo sh scripts/install.sh
```

Optional packaging route for Python environments that already have `setuptools`:

```bash
python3 -m pip install .
```

## Privacy

See [PRIVACY.md](PRIVACY.md).

## Usage

Start the interactive wizard:

```bash
icloud-photo-export-local
icloud-photo-export-local wizard
```

The wizard walks through:

- local environment checks
- album vs full-library source selection
- full export vs batch export
- recommended output paths, including external volumes when available
- final dry-run or real export confirmation

Check readiness:

```bash
icloud-photo-export-local doctor
```

List albums:

```bash
icloud-photo-export-local albums list
icloud-photo-export-local albums list --match 2025
```

Export a single album:

```bash
icloud-photo-export-local albums export --album "2025-01"
icloud-photo-export-local albums export --album "2025-01" --out ~/Downloads/exports/2025-01
icloud-photo-export-local albums export --album "2025-01" --batch-size 100
icloud-photo-export-local "2025-01" --dry-run
```

Export a resumable full-library snapshot:

```bash
icloud-photo-export-local library export
icloud-photo-export-local library export --batch-size 250
icloud-photo-export-local library export --out ~/Downloads/iCloud-archive
icloud-photo-export-local library export --limit 20 --dry-run
```

## Notes

- Album exports stop on non-empty directories unless `--force` is provided.
- Batch exports for albums and full-library snapshots save progress in a local manifest and resume on re-run.
- Full-library exports store progress in `.icloud-photo-export-local-manifest.json`.
- Library snapshot exports organize files into `YYYY/MM` directories when a media date is available.
- Album batch exports also organize originals into `YYYY/MM` directories to reduce filename collisions.
- If `Optimize Mac Storage` is enabled, Photos may need time to download originals from iCloud.
- The project is intended to be shared as source code; exported media and manifests should stay out of your repository.
