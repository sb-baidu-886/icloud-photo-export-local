# Workflows

## Album export

1. Run `icloud-photo-export-local doctor`
2. Run `icloud-photo-export-local albums list --match <keyword>` if the exact album name is unknown
3. Run `icloud-photo-export-local albums export --album "<name>" --dry-run` when the export may be large
4. Run the real export with `--out <path>` if the default output path is not appropriate

## Full library export

1. Run `icloud-photo-export-local doctor`
2. Check free space and prefer an external drive if the library is large
3. Start with `icloud-photo-export-local library export --limit 100 --dry-run`
4. For long jobs, prefer `--batch-size 250` or similar so the export can be resumed safely

## Safety reminders

- This tool only works on macOS with the local `Photos` app
- It operates on the iCloud account already signed into the current Photos library
- It does not use private iCloud APIs or browser scraping
