#!/bin/bash
set -eu
cd "$(dirname "$0")"
old="$HOME/.gemini/antigravity/scratch/WhatIf_SuperSpeed"
python="${PYTHON:-python3}"
if [ -z "${PYTHON:-}" ] && [ -x "$old/.venv_audio/bin/python" ]; then
  python="$old/.venv_audio/bin/python"
fi
if [ -z "${PYTHON:-}" ] && [ -x .venv/bin/python ]; then python=.venv/bin/python; fi
case "${1:-doctor}" in
  install-audio)
    command -v uv >/dev/null
    if [ ! -x .venv/bin/python ]; then uv venv --python 3.11 .venv; fi
    uv pip install --python .venv/bin/python 'kokoro-onnx==0.7.0'
    ;;
  doctor)
    for tool in ffmpeg ffprobe uvx; do command -v "$tool" || echo "Missing $tool"; done
    "$python" - <<'PY'
import studio,sys,importlib.util,socket
print('Python',sys.executable)
print('Blender',studio.BLENDER,studio.Path(studio.BLENDER).is_file())
print('Kokoro installed',bool(importlib.util.find_spec('kokoro_onnx')))
for model in ('kokoro-v1.0.onnx','voices-v1.0.bin'):
    try: print(studio.model_path(model))
    except FileNotFoundError as e: print(e)
print('Existing benchmark files',list(studio.OLD.glob('benchmark_v3_1/*.blend')))
with socket.socket() as s:
    s.settimeout(1)
    print('Local port 9876 listening (MCP handshake still required)',s.connect_ex(('127.0.0.1',9876))==0)
PY
    ;;
  preview) shift; exec "$python" studio.py stories/pier.json --open --build-only "$@" ;;
  render) shift; exec "$python" studio.py "$@" ;;
  test) exec "$python" -m unittest -v ;;
  *) echo 'Choose doctor, preview, render, test or install-audio'; exit 1 ;;
esac
