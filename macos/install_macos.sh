#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

echo "============================================"
echo "  VoxCPM2 Voice Cloner - macOS Installer"
echo "============================================"

if ! command -v python3 >/dev/null 2>&1; then
  echo "Python 3 is required. Install Python 3.10-3.12 first."
  exit 1
fi

if ! command -v uv >/dev/null 2>&1; then
  echo "Installing uv..."
  python3 -m pip install -U uv
fi

if [[ ! -x ".venv/bin/python" ]]; then
  uv venv --python 3.12 .venv
fi

uv pip install --python .venv/bin/python torch
uv pip install --python .venv/bin/python voxcpm sounddevice resampy gradio

printf "cpu" > .gpu_type

echo ""
echo "Install complete."
echo "Start with: bash macos/start_macos.sh"
