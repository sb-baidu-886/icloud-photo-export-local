# Integrations and Skills

This repo ships integration assets for both Codex and Claude Code.

## What is included

### Codex

- a local MCP server setup path
- a Codex skill pack

Source files:

- `skills/codex/icloud-photo-export-local/SKILL.md`
- `skills/codex/icloud-photo-export-local/agents/openai.yaml`

### Claude Code

- a local MCP server setup path
- a Claude skill
- a Claude command pack

Source files:

- `skills/claude-code/skills/icloud-photo-export-local/SKILL.md`
- `skills/claude-code/commands/icloud-photo-export-local/*.md`

## Quick setup

### Codex

```bash
sh scripts/setup-codex.sh
```

This script:

- installs the CLI and MCP binaries under `~/.local`
- copies the Codex skill into `~/.codex/skills/icloud-photo-export-local`
- registers the local MCP server with `codex mcp add`

### Claude Code

```bash
sh scripts/setup-claude-code.sh
```

This script:

- installs the CLI and MCP binaries under `~/.local`
- copies the Claude skill into `~/.claude/skills/icloud-photo-export-local`
- copies the Claude commands into `~/.claude/commands/icloud-photo-export-local`
- registers the local MCP server with `claude mcp add --scope user`

### Both

```bash
sh scripts/setup-all.sh
```

## Claude command pack

The Claude command pack exposes task shortcuts such as:

- `/icloud-photo-export-local:doctor`
- `/icloud-photo-export-local:list-albums`
- `/icloud-photo-export-local:export-album`
- `/icloud-photo-export-local:library-snapshot`

These commands are thin wrappers around the local CLI workflow.

## Skill intent

The skill packages are meant to teach the agent how to use this project safely:

- run `doctor` first
- list albums before assuming names
- prefer dry-runs or planning before large exports
- prefer batches when space is limited
- warn about `Optimize Mac Storage`

## Manual setup

If you do not want to use the setup scripts, copy the skill folders manually and register the MCP server yourself:

- Codex: `codex mcp add icloud-photo-export-local -- ~/.local/bin/icloud-photo-export-local-mcp`
- Claude Code: `claude mcp add --scope user icloud-photo-export-local -- ~/.local/bin/icloud-photo-export-local-mcp`

## Related docs

- [Root README](../../README.md)
- [Python CLI guide](../python-cli/README.md)
- [MCP guide](../mcp/README.md)
