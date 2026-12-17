#!/usr/bin/env bash
set -euo pipefail

echo "[*] Installing I Was Watching On You (HAS WATCHING)..."

if ! command -v python3 >/dev/null 2>&1; then
    echo "[-] python3 is required. Install it with: sudo apt update && sudo apt install -y python3 python3-venv python3-pip"
    exit 1
fi

if ! python3 -m venv --help >/dev/null 2>&1; then
    echo "[!] python3-venv not found. Attempting installation..."
    sudo apt-get update && sudo apt-get install -y python3-venv
fi

VENV_DIR=".venv"
if [ ! -d "$VENV_DIR" ]; then
    echo "[*] Creating virtual environment in $VENV_DIR..."
    python3 -m venv "$VENV_DIR"
fi

echo "[*] Activating virtual environment and installing dependencies..."
# shellcheck disable=SC1091
source "$VENV_DIR/bin/activate"
pip install --upgrade pip
pip install -r requirements.txt

mkdir -p data templates static tests

if [ ! -f data/locations.json ]; then
    echo "[]" > data/locations.json
fi
if [ ! -f data/sessions.json ]; then
    echo "{}" > data/sessions.json
fi

chmod 700 data
chmod 600 data/*.json

echo "[+] Installation complete."
echo "[*] Run the tool with:"
echo "    source .venv/bin/activate"
echo "    python3 main.py"
