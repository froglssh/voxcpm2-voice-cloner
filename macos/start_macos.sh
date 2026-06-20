#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

if [[ ! -x ".venv/bin/python" ]]; then
  echo "Missing .venv. Run: bash macos/install_macos.sh"
  exit 1
fi

echo "Starting VoxCPM2 Voice Cloner at http://127.0.0.1:7860"
if command -v open >/dev/null 2>&1; then
  (sleep 2 && open "http://127.0.0.1:7860") >/dev/null 2>&1 &
fi

GRADIO_ANALYTICS_ENABLED=False .venv/bin/python app.py --port "${1:-7860}"
