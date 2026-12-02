#!/usr/bin/env bash
# Instala as skills de vídeo viral no Claude Code (Mac/Linux).
#   ./instalar.sh                 -> todas as skills para TODOS os projetos (~/.claude/skills)
#   ./instalar.sh /caminho/proj   -> só para um projeto (/caminho/proj/.claude/skills)
# As skills são instaladas como atalhos (symlinks). As de terceiros são baixadas da fonte original
# (lista em skills-lock.json) para ./terceiros/. Rode de novo para atualizar tudo.
set -e
REPO="$(cd "$(dirname "$0")" && pwd)"
DEST="${1:+$1/.claude/skills}"; DEST="${DEST:-$HOME/.claude/skills}"
mkdir -p "$DEST"

liga() { # liga <pasta-da-skill> <nome>
  local alvo="$DEST/$2"
  if [ -L "$alvo" ]; then rm "$alvo"
  elif [ -e "$alvo" ]; then mv "$alvo" "$alvo.backup-$(date +%Y%m%d%H%M%S)"; echo "   (já existia $2: guardei um backup)"; fi
  ln -s "$1" "$alvo"
}

echo "==> Baixando skills de terceiros da fonte original (lista em skills-lock.json)"
TERC="$REPO/terceiros"; mkdir -p "$TERC"
BAIXADAS=""
for src in $(python3 -c "import json;print(' '.join(sorted({v['source'] for v in json.load(open('$REPO/skills-lock.json'))['skills'].values()})))"); do
  pasta="$TERC/${src//\//__}"
  if [ -d "$pasta/.git" ]; then git -C "$pasta" pull -q --ff-only && echo "   ↻ $src atualizado" || echo "   ! não consegui atualizar $src (usando o que já tinha)"
  elif git clone -q --depth 1 "https://github.com/$src.git" "$pasta" 2>/dev/null; then echo "   ↓ $src baixado"
  else echo "   ! sem acesso a github.com/$src: vou usar a cópia incluída neste repositório"; fi
done

echo "==> Skills em $DEST"
# skills de terceiros: prefere a versão baixada da fonte; se não houver, usa a cópia em skills/
while IFS='|' read -r n src path; do
  baixada="$TERC/${src//\//__}/$(dirname "$path")"
  if [ -f "$baixada/SKILL.md" ]; then liga "$baixada" "$n"; echo "   ✓ $n  (fonte: github.com/$src)"
  elif [ -d "$REPO/skills/$n" ]; then liga "$REPO/skills/$n" "$n"; echo "   ✓ $n  (cópia local)"
  else echo "   ✗ $n não encontrada"; fi
  BAIXADAS="$BAIXADAS $n "
done < <(python3 -c "
import json
for n,v in sorted(json.load(open('$REPO/skills-lock.json'))['skills'].items()): print(f\"{n}|{v['source']}|{v['skillPath']}\")")
# skills próprias
for s in "$REPO"/skills/*/; do
  n=$(basename "$s"); case "$BAIXADAS" in *" $n "*) continue;; esac
  liga "${s%/}" "$n"; echo "   ✓ $n"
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
ok yt-dlp "brew install yt-dlp   (baixar vídeos de referência)"
ok whisper-cli "brew install whisper-cpp   (transcrição grátis; modelo: ~/.cache/whisper/ggml-small.bin)"
if [ ! -f "$HOME/.cache/whisper/ggml-small.bin" ] && command -v whisper-cli >/dev/null 2>&1; then
  mkdir -p "$HOME/.cache/whisper" && curl -fsSL -o "$HOME/.cache/whisper/ggml-small.bin" https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-small.bin && echo "   ✓ modelo do Whisper baixado"
fi

echo "==> Context7 (documentação atualizada de bibliotecas, MCP)"
if command -v claude >/dev/null 2>&1; then
  claude mcp list 2>/dev/null | grep -q '^context7' && echo "   context7 já conectado" || { claude mcp add --scope user context7 -- npx -y @upstash/context7-mcp >/dev/null && echo "   ✓ context7 conectado"; }
else echo "   ! Claude Code não encontrado: depois rode  claude mcp add --scope user context7 -- npx -y @upstash/context7-mcp"; fi
if command -v node >/dev/null 2>&1; then
  v=$(node -v | sed 's/v//;s/\..*//'); [ "$v" -ge 22 ] && echo "   ✓ node $(node -v)" || echo "   ✗ node $(node -v): o HyperFrames precisa de Node 22+ (nvm install 22)"
else echo "   ✗ node não encontrado: instale o Node 22+ (https://nodejs.org ou nvm)"; fi

echo
echo "Pronto! Abra o Claude Code e peça, por exemplo: \"/roteiro-viral para uma padaria\" ou \"/ig-reel sobre meu produto\". Lista de todas as skills: CATALOGO.md"
