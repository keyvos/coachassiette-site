#!/bin/sh
# Prépare une vidéo pour le site : 1280 x 720, H.264, son AAC, démarrage rapide, image d'aperçu.
# Usage : sh outils/prep_video.sh <fichier source.mp4> <nom> [seconde de l'image d'aperçu]
# <nom> : coach-assiette-sportifs (page d'accueil) ou coach-assiette-coachs (page coachs)
set -e
SRC="$1"; NAME="$2"; T="${3:-6}"
OUT="$(dirname "$0")/../src/assets/video"
mkdir -p "$OUT"
ffmpeg -v error -y -i "$SRC" -vf "scale=1280:-2,fps=30,format=yuv420p" -c:v libx264 -preset veryfast -crf 25 -profile:v high -c:a aac -b:a 128k -movflags +faststart "$OUT/$NAME.mp4"
ffmpeg -v error -y -ss "$T" -i "$OUT/$NAME.mp4" -frames:v 1 -q:v 4 "$OUT/$NAME.jpg"
ls -la "$OUT/$NAME.mp4" "$OUT/$NAME.jpg"
