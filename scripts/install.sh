#!/bin/sh
set -eu

PROJECT_ROOT="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
PREFIX="${PREFIX:-$HOME/.local}"
BIN_DIR="$PREFIX/bin"
LIB_DIR="$PREFIX/lib/icloud-photo-export-local"

mkdir -p "$BIN_DIR" "$LIB_DIR"
cp "$PROJECT_ROOT/icloud_photo_export.py" "$LIB_DIR/icloud_photo_export.py"
chmod +x "$LIB_DIR/icloud_photo_export.py"

cat > "$BIN_DIR/icloud-photo-export-local" <<EOF
#!/bin/sh
exec python3 "$LIB_DIR/icloud_photo_export.py" "\$@"
EOF
chmod +x "$BIN_DIR/icloud-photo-export-local"

printf 'Installed icloud-photo-export-local to %s\n' "$BIN_DIR/icloud-photo-export-local"
