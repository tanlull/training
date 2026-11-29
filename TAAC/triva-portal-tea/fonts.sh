#!/bin/sh
# Fonts (SIL Open Font License 1.1, Google Fonts) → fonts/. Kept files are reused; FORCE=1 fetches again.
set -e
D=$(cd "$(dirname "$0")" && pwd)/fonts; mkdir -p "$D"
GF=https://raw.githubusercontent.com/google/fonts/main/ofl
get() { [ -s "$D/$1" ] && [ -z "$FORCE" ] && return 0; curl -fsSL --retry 2 -o "$D/$1.part" "$2" && mv "$D/$1.part" "$D/$1" && echo "fonts/$1"; }
get Mitr-Bold.ttf "$GF/mitr/Mitr-Bold.ttf"
get Mitr-Medium.ttf "$GF/mitr/Mitr-Medium.ttf"
get ChakraPetch-Bold.ttf "$GF/chakrapetch/ChakraPetch-Bold.ttf"
get Chonburi-Regular.ttf "$GF/chonburi/Chonburi-Regular.ttf"
get Bungee-Regular.ttf "$GF/bungee/Bungee-Regular.ttf"
