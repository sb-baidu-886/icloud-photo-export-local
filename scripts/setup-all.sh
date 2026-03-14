#!/bin/sh
set -eu

PROJECT_ROOT="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"

sh "$PROJECT_ROOT/scripts/setup-codex.sh"
sh "$PROJECT_ROOT/scripts/setup-claude-code.sh"

printf 'All integrations are ready.\n'
