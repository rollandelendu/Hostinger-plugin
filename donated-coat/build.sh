#!/bin/sh
# One command: paper pieces → sound events → picture → mix → master → poster. Needs the Lemo-Opuscar library and ffmpeg 7+.
set -e
HERE=$(cd "$(dirname "$0")" && pwd); LIB=${LIB:-$HOME/lemo-opuscar}; export LIB; PY="$LIB/.venv/bin/python"
[ -d /opt/ffmpeg-new/bin ] && PATH=/opt/ffmpeg-new/bin:$PATH
[ -f "$HERE/parts/manifest.json" ] && [ -z "$PARTS" ] || "$PY" "$HERE/src/bake.py"
cd "$LIB"
node core/render/events.mjs "$HERE" --size 1080x1920
node core/render/readcheck.mjs "$HERE" --size 1080x1920
node core/render/video.mjs "$HERE" --size 1080x1920 --fps 24 --workers 3 --out "$HERE/out/video.mp4"
"$PY" "$HERE/mix.py"
LEMO_COLOR=bt709 sh core/render/mux.sh "$HERE/out/video.mp4" "$HERE/out/mix.wav" "$HERE/donated-coat.mp4" 24 1
ffmpeg -v error -y -ss 13.5 -i "$HERE/donated-coat.mp4" -frames:v 1 -q:v 2 "$HERE/poster.jpg"
