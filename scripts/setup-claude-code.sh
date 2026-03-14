#!/bin/sh
set -eu

PROJECT_ROOT="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
PREFIX="${PREFIX:-$HOME/.local}"
PACK_NAME="icloud-photo-export-local"
CLAUDE_HOME="${CLAUDE_HOME:-$HOME/.claude}"
SKILL_SOURCE="$PROJECT_ROOT/skills/claude-code/skills/$PACK_NAME"
COMMAND_SOURCE="$PROJECT_ROOT/skills/claude-code/commands/$PACK_NAME"
SKILL_DEST="$CLAUDE_HOME/skills/$PACK_NAME"
COMMAND_DEST="$CLAUDE_HOME/commands/$PACK_NAME"
MCP_BIN="$PREFIX/bin/icloud-photo-export-local-mcp"

sh "$PROJECT_ROOT/scripts/install.sh"

mkdir -p "$(dirname -- "$SKILL_DEST")" "$(dirname -- "$COMMAND_DEST")"
rm -rf "$SKILL_DEST" "$COMMAND_DEST"
cp -R "$SKILL_SOURCE" "$SKILL_DEST"
cp -R "$COMMAND_SOURCE" "$COMMAND_DEST"

if command -v claude >/dev/null 2>&1; then
  claude mcp remove "$PACK_NAME" >/dev/null 2>&1 || true
  claude mcp add --scope user "$PACK_NAME" -- "$MCP_BIN"
  printf 'Registered Claude Code MCP server: %s\n' "$PACK_NAME"
else
  printf 'Claude CLI not found. Skipped MCP registration.\n' >&2
fi

printf 'Installed Claude skill to %s\n' "$SKILL_DEST"
printf 'Installed Claude commands to %s\n' "$COMMAND_DEST"
printf 'Claude Code setup complete.\n'
