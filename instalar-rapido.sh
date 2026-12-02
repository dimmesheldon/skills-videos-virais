#!/usr/bin/env bash
# Instalação em 1 comando:
#   bash <(curl -fsSL https://raw.githubusercontent.com/dimmesheldon/skills-videos-virais/main/instalar-rapido.sh)
# Baixa (ou atualiza) o repositório em ~/skills-videos-virais e roda o instalar.sh.
set -e
DIR="${SKILLS_DIR:-$HOME/skills-videos-virais}"
command -v git >/dev/null || { echo "Instale o git primeiro (Mac: xcode-select --install)"; exit 1; }
if [ -d "$DIR/.git" ]; then git -C "$DIR" pull -q --ff-only; else git clone -q https://github.com/dimmesheldon/skills-videos-virais.git "$DIR"; fi
exec bash "$DIR/instalar.sh" "$@"
