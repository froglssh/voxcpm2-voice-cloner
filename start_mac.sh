#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"
GRADIO_ANALYTICS_ENABLED=False .venv/bin/python app.py --port "${1:-7860}"
