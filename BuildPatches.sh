
#!/usr/bin/env bash

# ==========================================================
# Atmosphere Cheats to kaiHEN IPS Converter
# Linux / macOS launcher
# ==========================================================

set -u

# Always run from the directory containing this script.
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR" || exit 1

echo "======================================================="
echo "     Atmosphere Cheats to kaiHEN IPS Converter"
echo "======================================================="
echo

# Find Python 3.
if command -v python3 >/dev/null 2>&1; then
    PYTHON="python3"
elif command -v python >/dev/null 2>&1; then
    PYTHON="python"
else
    echo "ERROR: Python 3 was not found."
    echo
    echo "Install Python 3 and try again."
    echo
    echo "Ubuntu / Debian:"
    echo "  sudo apt install python3"
    echo
    echo "Fedora:"
    echo "  sudo dnf install python3"
    echo
    echo "macOS (Homebrew):"
    echo "  brew install python"
    echo
    exit 1
fi

# Verify Python version.
"$PYTHON" -c '
import sys
if sys.version_info < (3, 8):
    print("ERROR: Python 3.8 or newer is required.")
    sys.exit(1)
' || exit 1

echo "Using Python:"
"$PYTHON" --version
echo

# Check required files.
if [[ ! -f "build_patches.py" ]]; then
    echo "ERROR: build_patches.py not found."
    exit 1
fi

if [[ ! -f "input/main" ]]; then
    echo "ERROR: input/main not found."
    echo "Copy the game's main NSO into the input folder."
    exit 1
fi

if [[ ! -f "input/cheats.txt" ]]; then
    echo "ERROR: input/cheats.txt not found."
    echo "Copy your Atmosphere cheats.txt into the input folder."
    exit 1
fi

echo "Starting patch generation..."
echo

"$PYTHON" build_patches.py
RESULT=$?

echo
if [[ $RESULT -eq 0 ]]; then
    echo "======================================================="
    echo "Patch generation completed."
    echo "======================================================="
    echo
    echo "Output:"
    echo "  output/kaihen/"
    echo
    echo "Copy the kaihen folder to the root of your SD card."
else
    echo "======================================================="
    echo "Patch generation failed."
    echo "Check the error messages above."
    echo "======================================================="
fi

echo

# Wait only when launched interactively.
if [[ -t 0 ]]; then
    read -r -p "Press Enter to close..."
fi

exit "$RESULT"
