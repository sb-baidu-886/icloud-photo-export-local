# MCP Server

`icloud-photo-export-local-mcp` exposes the local Apple Photos export workflow as a stdio MCP server for Codex and Claude Code.

## Why use the MCP server

Use MCP when you want an agent to:

- check whether the Mac is ready
- list albums
- plan album exports before writing files
- plan full-library exports
- start album or library exports directly

The server is local-first. It uses the same Python code and the same local `Photos` automation path as the CLI.

## Install

First install the local binaries:

```bash
sh scripts/install.sh
```

That gives you:

```bash
~/.local/bin/icloud-photo-export-local-mcp
```

## Manual Codex setup

```bash
codex mcp add icloud-photo-export-local -- ~/.local/bin/icloud-photo-export-local-mcp
```

## Manual Claude Code setup

```bash
claude mcp add --scope user icloud-photo-export-local -- ~/.local/bin/icloud-photo-export-local-mcp
```

## One-step setup scripts

- Codex: `sh scripts/setup-codex.sh`
- Claude Code: `sh scripts/setup-claude-code.sh`
- Both: `sh scripts/setup-all.sh`

These scripts install the local binaries and register the MCP server automatically when the corresponding CLI is present.

## Exposed tools

### `doctor`

Checks whether the current Mac is ready for Photos automation.

### `albums_list`

Lists album names from the current Photos library.

Arguments:

- `match`: optional substring filter
- `open_photos`: optional boolean, default `true`

### `plan_album_export`

Plans an album export without writing files.

Arguments:

- `album`: required album name
- `out`: optional output path
- `limit`: optional inspection limit
- `batch_size`: optional resumable batch size
- `open_photos`: optional boolean, default `true`

### `export_album`

Runs a real album export.

Arguments:

- `album`: required album name
- `out`: optional output path
- `timeout`: optional timeout in seconds
- `batch_size`: optional resumable batch size
- `limit`: optional inspection limit
- `force`: optional boolean
- `open_photos`: optional boolean, default `true`

### `plan_library_export`

Plans a full-library export without writing files.

Arguments:

- `out`: optional output path
- `limit`: optional inspection limit
- `batch_size`: optional resumable batch size
- `open_photos`: optional boolean, default `true`

### `export_library`

Runs a full-library export.

Arguments:

- `out`: optional output path
- `timeout`: optional timeout in seconds
- `limit`: optional inspection limit
- `batch_size`: optional resumable batch size
- `force`: optional boolean
- `open_photos`: optional boolean, default `true`

## Operational notes

- This is a local stdio server, not a remote hosted service.
- It depends on the current macOS session and the current Photos library.
- It does not bypass Automation prompts.
- If `Optimize Mac Storage` is enabled, export calls may take time while Photos downloads originals.

## Related docs

- [Root README](../../README.md)
- [Python CLI guide](../python-cli/README.md)
- [Integration guide](../integrations/README.md)
