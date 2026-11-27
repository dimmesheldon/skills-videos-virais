#!/usr/bin/env bash
# Uso: contact_sheet.sh <pasta_de_videos> <pasta_saida> [quadros_por_clipe]
# Gera um JPG por clipe com N quadros distribuídos pela duração (para escolher tomadas).
set -euo pipefail
IN="$1"; OUT="$2"; N="${3:-6}"
mkdir -p "$OUT"
shopt -s nullglob nocaseglob
for f in "$IN"/*.mov "$IN"/*.mp4; do
  n=$(basename "${f%.*}")
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")
  ffmpeg -loglevel error -y -skip_frame nokey -i "$f" \
    -vf "fps=$N/$d,scale=180:320:force_original_aspect_ratio=decrease,pad=180:320:(ow-iw)/2:(oh-ih)/2,tile=${N}x1" \
    -frames:v 1 "$OUT/$n.jpg"
  printf "%s\t%.1fs\n" "$n" "$d"
done
