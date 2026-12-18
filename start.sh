#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
command -v ollama >/dev/null || { echo 'Bitte zuerst Ollama installieren: https://ollama.com'; exit 1; }
if [[ ! -x .venv/bin/python ]]; then
  python3 -m venv .venv
fi
py=.venv/bin/python
if ! cmp -s requirements.txt .venv/installed.txt || ! "$py" -c 'import faster_whisper, ddgs, piper' 2>/dev/null; then
  "$py" -m pip install -r requirements.txt
  cp requirements.txt .venv/installed.txt
fi
exec "$py" -m core.app "$@"
