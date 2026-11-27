#!/usr/bin/env bash
# Instala as skills de vídeo viral no Claude Code (Mac/Linux).
#   ./instalar.sh                 -> todas as skills para TODOS os projetos (~/.claude/skills)
#   ./instalar.sh /caminho/proj   -> só para um projeto (/caminho/proj/.claude/skills)
# As skills são instaladas como atalhos (symlinks) para esta pasta: um "git pull" aqui atualiza tudo.
set -e
REPO="$(cd "$(dirname "$0")" && pwd)"
DEST="${1:+$1/.claude/skills}"; DEST="${DEST:-$HOME/.claude/skills}"
mkdir -p "$DEST"

echo "==> Skills em $DEST"
for s in "$REPO"/skills/*/; do
  n=$(basename "$s"); alvo="$DEST/$n"
  if [ -L "$alvo" ]; then rm "$alvo"
  elif [ -e "$alvo" ]; then mv "$alvo" "$alvo.backup-$(date +%Y%m%d%H%M%S)"; echo "   (já existia $n: guardei um backup)"; fi
  ln -s "${s%/}" "$alvo"; echo "   ✓ $n"
done

echo "==> Configuração (.env)"
CFG="$HOME/.config/skills-videos"; mkdir -p "$CFG"
if [ ! -f "$CFG/.env" ]; then cp "$REPO/.env.example" "$CFG/.env"; echo "   criei $CFG/.env: coloque suas chaves lá (nunca no git)"; else echo "   $CFG/.env já existe"; fi

echo "==> Voz gratuita (Thalita, edge-tts)"
PY=$(command -v python3.14 || command -v python3.13 || command -v python3.12 || command -v python3)
if [ ! -x "$REPO/.venv-tts/bin/edge-tts" ]; then
  "$PY" -m venv "$REPO/.venv-tts" && "$REPO/.venv-tts/bin/pip" install -q edge-tts && echo "   ✓ edge-tts instalado"
else echo "   edge-tts já instalado"; fi

echo "==> Programas necessários"
ok() { command -v "$1" >/dev/null 2>&1 && echo "   ✓ $1" || echo "   ✗ $1 não encontrado: $2"; }
ok ffmpeg "brew install ffmpeg"
ok ffprobe "vem junto com o ffmpeg"
ok python3 "brew install python"
if command -v node >/dev/null 2>&1; then
  v=$(node -v | sed 's/v//;s/\..*//'); [ "$v" -ge 22 ] && echo "   ✓ node $(node -v)" || echo "   ✗ node $(node -v): o HyperFrames precisa de Node 22+ (nvm install 22)"
else echo "   ✗ node não encontrado: instale o Node 22+ (https://nodejs.org ou nvm)"; fi

echo
echo "Pronto! Abra o Claude Code e peça, por exemplo: \"/roteiro-viral para uma padaria\" ou \"vídeo no estilo curiosidades sobre o abacate\"."
