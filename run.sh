#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
if ! command -v ffmpeg >/dev/null || ! command -v npm >/dev/null || ! python3 -c 'import venv,ensurepip' 2>/dev/null; then
  sudo apt-get update
  sudo apt-get install -y python3 python3-venv ffmpeg npm
fi
python3 -m venv .venv
source .venv/bin/activate
if ! command -v yt-dlp >/dev/null || [[ ${1:-} == --update ]]; then
  python -m pip install -U 'yt-dlp[default]'
fi
if [[ ! -x .runtime/node_modules/.bin/deno || ${1:-} == --update ]]; then
  npm install --prefix .runtime deno@latest
fi
export PATH="$PWD/.runtime/node_modules/.bin:$PATH"
deno --version
exec python server.py
