# icloud-photo-export-local

Local-first tooling for exporting original files from Apple Photos and iCloud Photos on macOS.

[简体中文说明](README.zh-CN.md) | [Privacy](PRIVACY.md) | [MIT License](LICENSE)

## What this repo includes

This project is now more than a single script. It ships three usable surfaces:

1. A Python CLI for local album export, batch export, and full-library snapshot export
2. A local stdio MCP server for Codex and Claude Code
3. Skill and command-pack assets for Codex and Claude Code

All three are local-first and use the same underlying automation path: the current macOS `Photos` app on the current Mac.

## Why this exists

Apple gives users a good GUI for browsing iCloud Photos, but there is no official first-party CLI for controlled, resumable local export. This repo fills that gap by staying on the local Mac instead of relying on:

- private iCloud APIs
- browser scraping
- headless web automation
- remote cloud sync services

That makes the project easier to inspect, safer to share, and more realistic for personal backup or migration workflows.

## Compatibility

- macOS only
- requires the local `Photos` app
- requires the target iCloud account to already be signed into `Photos`
- requires macOS Automation permission for the app or terminal that runs the command

If `Optimize Mac Storage` is enabled, `Photos` may need to download originals before exports complete.

## Quick start

### Python CLI only

```bash
sh scripts/install.sh
icloud-photo-export-local doctor
icloud-photo-export-local
```

### Codex integration

```bash
sh scripts/setup-codex.sh
```

This installs:

- the CLI
- the local MCP server
- the Codex skill
- the Codex MCP registration

### Claude Code integration

```bash
sh scripts/setup-claude-code.sh
```

This installs:

- the CLI
- the local MCP server
- the Claude skill
- the Claude command pack
- the Claude MCP registration

### Set up both Codex and Claude Code

```bash
sh scripts/setup-all.sh
```

## Python CLI highlights

- interactive wizard by default
- `doctor` environment checks
- album listing and filtering
- single-album export
- resumable batch album export
- resumable full-library snapshot export
- recommended output paths, including external drives when available

Example commands:

```bash
icloud-photo-export-local doctor
icloud-photo-export-local albums list --match 2025
icloud-photo-export-local albums export --album "2025-01"
icloud-photo-export-local albums export --album "2025-01" --batch-size 100
icloud-photo-export-local library export --batch-size 250
```

Full CLI guide:

- [docs/python-cli/README.md](docs/python-cli/README.md)
- [docs/python-cli/README.zh-CN.md](docs/python-cli/README.zh-CN.md)

## MCP server highlights

The local MCP server command is:

```bash
icloud-photo-export-local-mcp
```

It exposes these tools:

- `doctor`
- `albums_list`
- `plan_album_export`
- `export_album`
- `plan_library_export`
- `export_library`

Manual registration:

```bash
codex mcp add icloud-photo-export-local -- ~/.local/bin/icloud-photo-export-local-mcp
claude mcp add --scope user icloud-photo-export-local -- ~/.local/bin/icloud-photo-export-local-mcp
```

Full MCP guide:

- [docs/mcp/README.md](docs/mcp/README.md)
- [docs/mcp/README.zh-CN.md](docs/mcp/README.zh-CN.md)

## Skills and integrations

This repo includes:

- a Codex skill pack under `skills/codex/`
- a Claude Code skill under `skills/claude-code/skills/`
- a Claude Code command pack under `skills/claude-code/commands/`

The Claude command pack provides shortcuts such as:

- `/icloud-photo-export-local:doctor`
- `/icloud-photo-export-local:list-albums`
- `/icloud-photo-export-local:export-album`
- `/icloud-photo-export-local:library-snapshot`

Full integration guide:

- [docs/integrations/README.md](docs/integrations/README.md)
- [docs/integrations/README.zh-CN.md](docs/integrations/README.zh-CN.md)

## Safety and privacy

- this tool operates on the currently open Photos library on the current Mac
- it does not log in to iCloud directly
- it does not ship built-in telemetry or analytics
- it does not upload photos or media metadata to a remote service

See [PRIVACY.md](PRIVACY.md) for the full privacy model.

## Development

Run tests:

```bash
python3 -m unittest discover -s tests
```

Install from source with pip:

```bash
python3 -m pip install .
```
