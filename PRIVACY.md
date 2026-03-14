# Privacy

`icloud-photo-export-local` is designed to run locally on your Mac.

## What it does

- reads the local macOS `Photos` scripting interface
- exports originals from the currently signed-in Photos library
- writes exported files to a directory you choose
- writes a local resume manifest named `.icloud-photo-export-local-manifest.json`

## What it does not do

- no built-in network requests
- no telemetry
- no analytics
- no remote sync
- no cloud upload

## Local metadata

For resumable exports, the tool stores a local manifest in the export directory. It records:

- export mode
- completed media item IDs
- completed year/month buckets

This manifest stays on your machine unless you choose to share it.

## Permissions

The tool requires:

- macOS
- the local `Photos` app
- the target iCloud account to be signed into `Photos`
- macOS Automation approval for the host terminal or app

## Safety note

Always review the suggested output path before exporting, especially for full-library exports or when using external drives.
