#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
if ! command -v ffmpeg >/dev/null || ! python3 -c 'import venv,ensurepip' 2>/dev/null; then
  sudo apt-get update
  sudo apt-get install -y python3 python3-venv ffmpeg
fi
python3 -m venv .venv
source .venv/bin/activate
if [[ ! -x .venv/bin/yt-dlp ]] || [[ ${1:-} == --update ]]; then
  python -m pip install -U 'yt-dlp[default]'
fi
if ! node -e 'process.exit(parseInt(process.versions.node) >= 22 ? 0 : 1)' 2>/dev/null; then
  python -m pip install 'nodejs-wheel>=22,<25'
fi
node --version
exec python server.py
