
#!/usr/bin/env bash
set -e

INSTALL_DIR="$HOME/.local/bin"
AUTOSTART_DIR="$HOME/.config/autostart"
SCRIPT_NAME="monitor-manager.py"

echo "Installing Linux Mint Monitor Manager..."

# Check dependencies
command -v python3 >/dev/null || {
    echo "Error: Python 3 is required."
    exit 1
}

command -v xrandr >/dev/null || {
    echo "Error: xrandr is required."
    exit 1
}

if [ "${XDG_SESSION_TYPE:-}" = "wayland" ]; then
    echo "Warning: This application requires an X11 session."
fi

# Create directories
mkdir -p "$INSTALL_DIR"
mkdir -p "$AUTOSTART_DIR"

# Install application
cp "$(dirname "$0")/$SCRIPT_NAME" "$INSTALL_DIR/$SCRIPT_NAME"
chmod +x "$INSTALL_DIR/$SCRIPT_NAME"

# Configure Cinnamon autostart
cat > "$AUTOSTART_DIR/monitor-manager.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Automatic Monitor Manager
Comment=Automatically restore monitor configurations
Exec=/usr/bin/python3 $INSTALL_DIR/$SCRIPT_NAME
Terminal=false
X-GNOME-Autostart-enabled=true
EOF

echo ""
echo "Installation completed successfully."
echo "Application: $INSTALL_DIR/$SCRIPT_NAME"
echo "Autostart: $AUTOSTART_DIR/monitor-manager.desktop"
echo ""
echo "Log out and back in to activate the application."
