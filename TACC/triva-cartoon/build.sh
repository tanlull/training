#!/bin/sh
set -eu
HERE=$(cd "$(dirname "$0")" && pwd)
LIB=/Users/tan/lemo-opuscar
export LIB
cd "$LIB"
mkdir -p "$HERE/out/voice"
VOICE_DIR="$HERE/assets/voice/premwadee"
for n in 1 2 3 4 5 6 7 8; do
  if [ ! -s "$VOICE_DIR/vo$n.mp3" ]; then VOICE_DIR="$HERE/assets/voice"; break; fi
done
for n in 1 2 3 4 5 6 7 8; do
  ffmpeg -y -loglevel error -i "$VOICE_DIR/vo$n.mp3" -ar 48000 -ac 1 -c:a pcm_s16le "$HERE/out/voice/vo$n.wav"
done
"$LIB/.venv/bin/python" "$HERE/mix.py"
"$LIB/.venv/bin/python" core/render/srt.py "$HERE/out/cues.json" "$HERE/subtitles_th.srt"
node core/render/readcheck.mjs "$HERE" --size 1080x1920 --cjk-cps 12 --step 0.1
node core/render/video.mjs "$HERE" --fps 24 --size 1080x1920 --workers 3 --out "$HERE/out/picture.mp4"
sh core/render/mux.sh "$HERE/out/picture.mp4" "$HERE/out/mix.wav" "$HERE/triva-cartoon.mp4" 24 4
node core/render/still.mjs "$HERE" 27 --size 1080x1920 --out "$HERE/out/poster-still"
cp "$HERE/out/poster-still/t_27.jpg" "$HERE/poster.jpg"
node core/render/still.mjs "$HERE" 0 --q 'mode=model' --size 1080x1920 --out "$HERE/out/model-sheet"
cp "$HERE/out/model-sheet/t_0.jpg" "$HERE/model-sheet.jpg"
node core/render/still.mjs "$HERE" 12 26 --size 1080x1920 --out "$HERE/out/styleframes"
