#!/bin/sh
# Rebuild the film from scratch: sh build.sh            (Thai voice: edge-tts Premwadee, online)
#                                VOICE=gemini sh build.sh (Gemini TTS, needs GEMINI_API_KEY)
#                                VOICE=kanya sh build.sh (Thai voice: macOS Kanya, offline fallback)
set -e
LIB=${LIB:-/Users/tan/lemo-opuscar}
export LIB
HERE=$(cd "$(dirname "$0")" && pwd)
[ -f "$LIB/core/render/video.mjs" ] || { echo "set LIB to the library folder"; exit 1; }
PY="$LIB/.venv/bin/python"
VOICE=${VOICE:-edge}
sh "$HERE/fonts.sh"
case "$VOICE" in kanya) SRC=out/kanya;; gemini) SRC=out/gemini;; *) SRC=out/raw;; esac
mkdir -p "$HERE/$SRC"
"$PY" "$HERE/tts_th.py" "$HERE/lines.json" "$HERE/$SRC" "$VOICE"      # 1. Thai voice lines
"$PY" "$HERE/voice.py" "$SRC"                                          # 2. voice EQ/compression + lip-sync envelopes → voices/
cd "$LIB"
node core/render/events.mjs "$HERE"                                    # 3. timeline → events.json
"$PY" "$HERE/score.py"                                                 # 4. synthesized score → out/score.wav
"$PY" "$HERE/mix.py"                                                   # 5. foley + voice + ducked score + ambience → out/mix.wav
"$PY" "$HERE/srt.py"                                                   # 6. subtitles → subtitles_th.srt
node core/render/video.mjs "$HERE" --fps 24 --workers 4 --out "$HERE/out/video.mp4"
sh core/render/mux.sh "$HERE/out/video.mp4" "$HERE/out/mix.wav" "$HERE/triva-portal-tea.mp4" 24 0
# 7. copy the finished film into the project's Output/ folder, named like the other TRIVA films
OUT="$HERE/../Output/PortalCartoon"; N=TRIVA_ThaiTea_PortalCartoon
case "$VOICE" in gemini) SUF=;; kanya) SUF=_KanyaVoice;; *) SUF=_PremwadeeVoice;; esac
mkdir -p "$OUT"
cp "$HERE/triva-portal-tea.mp4" "$OUT/${N}_16x9${SUF}.mp4"
cp "$HERE/subtitles_th.srt" "$OUT/${N}_th.srt"
cp "$HERE/poster.jpg" "$OUT/${N}_poster.jpg"
echo "→ Output/PortalCartoon/${N}_16x9${SUF}.mp4"
