#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
command -v python3 >/dev/null
command -v ollama >/dev/null || { echo 'Install Ollama from https://ollama.com first.'; exit 1; }
ollama pull "${INTELLIGENCY_MODEL:-qwen3:8b}"
mkdir -p data
