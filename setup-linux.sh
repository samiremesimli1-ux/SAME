#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
command -v ffmpeg >/dev/null
command -v ffprobe >/dev/null
command -v ollama >/dev/null
python3 -m venv .venv
.venv/bin/python -m pip install -U pip
.venv/bin/python -m pip install -r backend/requirements.txt
ollama pull qwen3:4b
ollama pull qwen2.5vl:3b
echo 'Run ./start-linux.sh'
