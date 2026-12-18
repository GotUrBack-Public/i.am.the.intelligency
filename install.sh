#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
command -v ollama >/dev/null || { echo "Bitte Ollama installieren und starten: https://ollama.com"; exit 1; }
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
bash start.sh --setup
