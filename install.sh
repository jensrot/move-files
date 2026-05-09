#!/usr/bin/env bash
set -e

REPO="https://raw.githubusercontent.com/jensrot/move-files/main"
INSTALL_DIR="$HOME/.local/share/move-files"
VENV_DIR="$INSTALL_DIR/.venv"
BIN_DIR="$HOME/.local/bin"
LAUNCHER="$BIN_DIR/move-files"

echo "Installing move-files …"

mkdir -p "$INSTALL_DIR"
curl -fsSL "$REPO/move-files.py" -o "$INSTALL_DIR/move-files.py"

if [ ! -d "$VENV_DIR" ] || [ ! -x "$VENV_DIR/bin/python3" ]; then
    rm -rf "$VENV_DIR"
    python3 -m venv "$VENV_DIR"
fi
"$VENV_DIR/bin/pip" install --quiet --upgrade pip
"$VENV_DIR/bin/pip" install --quiet click

mkdir -p "$BIN_DIR"
cat > "$LAUNCHER" <<EOF
#!/usr/bin/env bash
"$VENV_DIR/bin/python3" "$INSTALL_DIR/move-files.py" "\$@"
EOF
chmod +x "$LAUNCHER"

if ! echo "$PATH" | tr ':' '\n' | grep -qx "$BIN_DIR"; then
    echo ""
    echo "NOTE: Add to ~/.zshrc and restart your terminal:"
    echo "  export PATH=\"\$HOME/.local/bin:\$PATH\""
fi

echo "Done. Try:  move-files --help"
