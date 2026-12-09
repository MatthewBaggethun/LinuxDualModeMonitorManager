
#!/usr/bin/env bash
set -e

INSTALL_DIR="$HOME/.local/bin"
AUTOSTART_DIR="$HOME/.config/autostart"
SCRIPT_NAME="monitor-manager.py"
SOURCE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "Installing Linux Mint Monitor Manager..."

# Check dependencies
for cmd in python3 xrandr; do
    if ! command -v "$cmd" >/dev/null 2>&1; then
        echo "Error: $cmd is required."
        exit 1
    fi
done

# Check session type
if [ "${XDG_SESSION_TYPE:-}" = "wayland" ]; then
    echo "Error: This application requires an X11 session."
    exit 1
fi

# Check source file
if [ ! -f "$SOURCE_DIR/$SCRIPT_NAME" ]; then
    echo "Error: $SCRIPT_NAME not found."
    exit 1
fi

# Create directories
mkdir -p "$INSTALL_DIR" "$AUTOSTART_DIR"

# Stop existing instance, if running
pkill -f "$INSTALL_DIR/$SCRIPT_NAME" 2>/dev/null || true

# Install application
install -m 755 "$SOURCE_DIR/$SCRIPT_NAME" "$INSTALL_DIR/$SCRIPT_NAME"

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

# Start immediately if running in an X11 session
if [ "${XDG_SESSION_TYPE:-}" = "x11" ]; then
    nohup /usr/bin/python3 "$INSTALL_DIR/$SCRIPT_NAME" \
        >/dev/null 2>&1 &
    echo "Monitor Manager started."
else
    echo "Log out and back in to activate the application."
fi
