# icloud-photo-export-local

[![CI](https://img.shields.io/github/actions/workflow/status/sb-baidu-886/icloud-photo-export-local/ci.yml?branch=main&label=ci)](https://github.com/sb-baidu-886/icloud-photo-export-local/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/sb-baidu-886/icloud-photo-export-local?display_name=tag)](https://github.com/sb-baidu-886/icloud-photo-export-local/releases)
[![License](https://img.shields.io/github/license/sb-baidu-886/icloud-photo-export-local)](LICENSE)

Local-first tooling for exporting original files from Apple Photos and iCloud Photos on macOS.

[简体中文说明](README.zh-CN.md) | [Privacy](PRIVACY.md) | [Release Notes](https://github.com/sb-baidu-886/icloud-photo-export-local/releases) | [MIT License](LICENSE)

## Why this project exists

Apple gives users a strong GUI for browsing iCloud Photos, but there is no official first-party CLI for controlled, resumable, local export. This repo fills that gap without relying on:

- private iCloud APIs
- browser scraping
- headless web automation
- remote cloud sync services

Everything stays on the local Mac and goes through the current `Photos` library.

## What you get

- a Python CLI for album export, batch export, and full-library snapshot export
- a local stdio MCP server for Codex and Claude Code
- Codex and Claude Code skill assets for agent-friendly workflows
- bilingual documentation for CLI, MCP, and integrations

## Choose your mode

| Mode | Best for | Main entrypoint |
| --- | --- | --- |
| Python CLI | Direct terminal use, guided local export, resumable backups | `icloud-photo-export-local` |
| MCP server | Letting Codex or Claude Code inspect albums and trigger exports | `icloud-photo-export-local-mcp` |
| Skills / commands | Teaching agents the safe workflow and adding shortcuts | `skills/codex/` and `skills/claude-code/` |

## Quick install

### CLI only

```bash
sh scripts/install.sh
icloud-photo-export-local doctor
icloud-photo-export-local
```

### Codex integration

```bash
sh scripts/setup-codex.sh
```

### Claude Code integration

```bash
sh scripts/setup-claude-code.sh
```

### Install everything

```bash
sh scripts/setup-all.sh
```

## Typical workflows

### Check whether the Mac is ready

```bash
icloud-photo-export-local doctor
```

### Find albums

```bash
icloud-photo-export-local albums list
icloud-photo-export-local albums list --match 2025
```

### Export a single album

```bash
icloud-photo-export-local albums export --album "2025-01"
```

### Export in resumable batches

```bash
icloud-photo-export-local albums export --album "2025-01" --batch-size 100
icloud-photo-export-local library export --batch-size 250
```

## What makes it trustworthy

- local-first by design
- no direct iCloud login flow in the tool
- no built-in telemetry or analytics
- no photo or metadata upload to a remote service
- uses the local macOS `Photos` automation path instead of undocumented cloud APIs

See [PRIVACY.md](PRIVACY.md) for the full privacy model.

## Compatibility

- macOS only
- requires the local `Photos` app
- requires the target iCloud account to already be signed into `Photos`
- requires macOS Automation permission for the app or terminal that runs the command

If `Optimize Mac Storage` is enabled, `Photos` may need time to download originals before exports complete.

## Documentation map

### Start here

- [Python CLI guide](docs/python-cli/README.md)
- [Python CLI guide, Chinese](docs/python-cli/README.zh-CN.md)
- [MCP guide](docs/mcp/README.md)
- [MCP guide, Chinese](docs/mcp/README.zh-CN.md)
- [Integrations guide](docs/integrations/README.md)
- [Integrations guide, Chinese](docs/integrations/README.zh-CN.md)

### Repo assets

- [Codex skill](skills/codex/icloud-photo-export-local/SKILL.md)
- [Claude Code skill](skills/claude-code/skills/icloud-photo-export-local/SKILL.md)
- [Claude Code command pack](skills/claude-code/commands/icloud-photo-export-local)

## Agent integrations

The local MCP server exposes:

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

Claude Code command shortcuts include:

- `/icloud-photo-export-local:doctor`
- `/icloud-photo-export-local:list-albums`
- `/icloud-photo-export-local:export-album`
- `/icloud-photo-export-local:library-snapshot`

## Development

Run tests:

```bash
python3 -m unittest discover -s tests
```

Install from source with pip:

```bash
python3 -m pip install .
```
