#!/bin/sh
set -eu

PROJECT_ROOT="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
PREFIX="${PREFIX:-$HOME/.local}"
SKILL_NAME="icloud-photo-export-local"
CODEX_HOME="${CODEX_HOME:-$HOME/.codex}"
SKILL_SOURCE="$PROJECT_ROOT/skills/codex/$SKILL_NAME"
SKILL_DEST="$CODEX_HOME/skills/$SKILL_NAME"
MCP_BIN="$PREFIX/bin/icloud-photo-export-local-mcp"

sh "$PROJECT_ROOT/scripts/install.sh"

mkdir -p "$(dirname -- "$SKILL_DEST")"
rm -rf "$SKILL_DEST"
cp -R "$SKILL_SOURCE" "$SKILL_DEST"

if command -v codex >/dev/null 2>&1; then
  codex mcp remove "$SKILL_NAME" >/dev/null 2>&1 || true
  codex mcp add "$SKILL_NAME" -- "$MCP_BIN"
  printf 'Registered Codex MCP server: %s\n' "$SKILL_NAME"
else
  printf 'Codex CLI not found. Skipped MCP registration.\n' >&2
fi

printf 'Installed Codex skill to %s\n' "$SKILL_DEST"
printf 'Codex setup complete.\n'
