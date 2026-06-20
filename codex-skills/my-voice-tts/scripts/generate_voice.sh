#!/usr/bin/env bash
set -euo pipefail

TEXT="${1:-}"
VOICE="${2:-}"
OUTPUT="${3:-}"

if [[ -z "$TEXT" ]]; then
  echo "Usage: $0 <text> [voice] [output.wav]" >&2
  exit 2
fi

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
DEFAULT_PROJECT_DIR="$(cd "$SCRIPT_DIR/../../.." && pwd)"
PROJECT_DIR="${VOXCPM_PROJECT_DIR:-$DEFAULT_PROJECT_DIR}"

if [[ ! -f "$PROJECT_DIR/clone.py" ]]; then
  echo "Cannot find clone.py. Set VOXCPM_PROJECT_DIR=/path/to/voxcpm2-voice-cloner" >&2
  exit 3
fi

if [[ -z "$VOICE" ]]; then
  FIRST_VOICE_DIR="$(find "$PROJECT_DIR/voices" -mindepth 1 -maxdepth 1 -type d -print -quit 2>/dev/null || true)"
  if [[ -n "$FIRST_VOICE_DIR" ]]; then
    VOICE="$(basename "$FIRST_VOICE_DIR")"
  fi
fi

if [[ -z "$VOICE" ]]; then
  echo "No voice name provided and no voices found. Record a voice first." >&2
  exit 4
fi

if [[ -z "$OUTPUT" ]]; then
  mkdir -p "$PROJECT_DIR/output"
  STAMP="$(date +%Y%m%d-%H%M%S)"
  OUTPUT="$PROJECT_DIR/output/${VOICE}_${STAMP}.wav"
fi

PYTHON="$PROJECT_DIR/.venv/bin/python"
if [[ ! -x "$PYTHON" && -x "$PROJECT_DIR/.venv/Scripts/python.exe" ]]; then
  PYTHON="$PROJECT_DIR/.venv/Scripts/python.exe"
fi

if [[ ! -x "$PYTHON" ]]; then
  echo "Missing virtual environment Python. Install dependencies first." >&2
  exit 5
fi

mkdir -p "$(dirname "$OUTPUT")"
cd "$PROJECT_DIR"
exec "$PYTHON" clone.py "$TEXT" --voice "$VOICE" --output "$OUTPUT"
