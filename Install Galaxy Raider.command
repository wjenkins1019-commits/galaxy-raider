#!/bin/bash
# Galaxy Raider installer for Mac.
# Double-click this file. If macOS says it can't be opened, right-click it, choose Open, then Open again.
cd "$(dirname "$0")" || exit 1
echo
echo " ===== GALAXY RAIDER INSTALLER (Mac) ====="
echo

# --- find Python 3 ---
PY=""
for p in python3 /usr/local/bin/python3 /opt/homebrew/bin/python3 /Library/Frameworks/Python.framework/Versions/Current/bin/python3; do
    if command -v "$p" >/dev/null 2>&1 && "$p" -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)" >/dev/null 2>&1; then
        PY="$p"; break
    fi
done
if [ -z "$PY" ]; then
    echo " Python 3 is not installed yet."
    echo " Opening the Python download page: install it, then double-click this file again."
    open "https://www.python.org/downloads/macos/"
    read -r -p " Press Return to close..." _
    exit 1
fi
echo " Using: $PY ($("$PY" --version 2>&1))"

HOME_DIR="$HOME/Library/Application Support/Galaxy Raider"
VENV="$HOME_DIR/build-env"
mkdir -p "$HOME_DIR"

echo
echo " Step 1 of 3: getting pygame and the app builder (needs internet once)..."
"$PY" -m venv "$VENV" || { echo " Could not set up Python tools."; read -r -p " Press Return to close..." _; exit 1; }
VPY="$VENV/bin/python"
"$VPY" -m pip install --upgrade --quiet pip
if ! "$VPY" -m pip install --upgrade --quiet pygame numpy pyinstaller; then
    # newest Pythons sometimes need the community build of pygame
    "$VPY" -m pip install --upgrade --quiet pygame-ce numpy pyinstaller || {
        echo " Could not download pygame. Check the internet connection and try again."
        read -r -p " Press Return to close..." _; exit 1; }
fi

echo " Step 2 of 3: building Galaxy Raider.app (takes a minute)..."
BUILD="$(mktemp -d)"
cp galaxy_raider.py "$BUILD/"
( cd "$BUILD" && "$VPY" -m PyInstaller --noconfirm --windowed --name "Galaxy Raider" galaxy_raider.py >build_log.txt 2>&1 )
if [ ! -d "$BUILD/dist/Galaxy Raider.app" ]; then
    cp "$BUILD/build_log.txt" ./build_log.txt 2>/dev/null
    echo " The build failed. Details are in build_log.txt next to this installer."
    read -r -p " Press Return to close..." _
    exit 1
fi

echo " Step 3 of 3: installing into Applications and adding a Desktop shortcut..."
APPS="$HOME/Applications"
mkdir -p "$APPS"
rm -rf "$APPS/Galaxy Raider.app"
cp -R "$BUILD/dist/Galaxy Raider.app" "$APPS/"
xattr -dr com.apple.quarantine "$APPS/Galaxy Raider.app" 2>/dev/null
ln -sfn "$APPS/Galaxy Raider.app" "$HOME/Desktop/Galaxy Raider"
rm -rf "$BUILD"

echo
echo " Done! Double-click \"Galaxy Raider\" on your Desktop (or find it in Launchpad) to play."
echo " It now works offline."
echo
read -r -p " Press Return to close..." _
open "$APPS/Galaxy Raider.app"
