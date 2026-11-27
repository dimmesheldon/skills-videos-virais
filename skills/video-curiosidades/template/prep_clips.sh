#!/bin/bash
# Prepara os cortes 1080x1920 das cenas (fontes: $PX = cenas de banco de imagens, $LOJA = fotos e vídeos da loja)
set -e
cd "$(dirname "$0")"
# Ajuste as pastas de origem das suas cenas:
PX="${PX:-../brutos/pexels}"; LOJA="${LOJA:-../brutos/loja}"; OUT=assets/video
V="scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,fps=30"
cut() { # src start dur out [extra]
  ffmpeg -v error -y -ss "$2" -t "$3" -i "$1" -an -vf "$V${5:+,$5}" -c:v libx264 -crf 18 -pix_fmt yuv420p "$OUT/$4.mp4"; }
blur() { ffmpeg -v error -y -i "$OUT/$1.mp4" -vf "scale=540:960,gblur=sigma=18,eq=brightness=-0.12:saturation=1.2,scale=1080:1920" -c:v libx264 -crf 22 -pix_fmt yuv420p "$OUT/$1_blur.mp4"; }
cut "$PX/8798400.mp4" 14 8.8 ferro & 
cut "$PX/6664150.mp4" 10 6.5 gomos &
cut "$PX/5538293.mp4" 0 6.0 copo_escuro &
cut "$PX/8676953.mp4" 0.4 7.95 copo_mao &
cut "$PX/7219300.mp4" 2 2.6 descascando &
cut "$PX/6663992.mp4" 10 4.0 casca_tiras &
cut "$PX/35767505.mp4" 7 3.4 casca_panela &
cut "$PX/29130832.mp4" 4 3.8 cha &
cut "$PX/7655851.mp4" 1 4.9 copo_mesa &
wait
# fachada real da loja (trecho de 3s) em câmera lenta 2,4x interpolada
ffmpeg -v error -y -ss 4.9 -t 3.0 -i "$LOJA/fachada.mp4" -an -vf "scale=1080:-2:flags=lanczos,minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:vsbmc=1,setpts=2.4*PTS,fps=30" -c:v libx264 -crf 18 -pix_fmt yuv420p $OUT/fachada.mp4
mkdir -p assets/img
cp "$LOJA/banca1.jpg" assets/img/banca1.jpg
cp "$LOJA/banca2.jpg" assets/img/banca2.jpg
blur ferro & blur gomos & blur copo_mao & wait
for f in $OUT/*.mp4; do echo "$f $(ffprobe -v error -show_entries format=duration -of csv=p=0 $f)"; done
