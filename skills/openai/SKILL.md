---
name: openai
description: Usa a API da OpenAI para criativos — roteiros, hooks e copies de anúncio (text), análise de quadros de vídeo para escolher tomadas (vision), transcrição/legendas SRT (transcribe) e geração de imagens/thumbs (image).
---

# OpenAI

Script: `skills/openai/scripts/openai_tools.py` (só biblioteca padrão).
Chave: `OPENAI_API_KEY` no `.env` da raiz de `create/`. Modelo de texto: `OPENAI_MODEL` (padrão `gpt-4.1`).

## Comandos

```bash
S=skills/openai/scripts/openai_tools.py

# Roteiro / copy / variações de hook
python3 $S text "3 hooks de 2s para anúncio de hot roll de um restaurante de sushi, público 18-35, delivery"

# Analisar quadros extraídos (ex.: folha de contato) para escolher as melhores tomadas
python3 $S vision "Quais quadros têm mais apelo de comida? Ignore os que mostram rosto." frame1.jpg frame2.jpg

# Legendas de um vídeo com fala
python3 $S transcribe clientes/<cliente>/brutos/video.mov --format srt > legenda.srt

# Thumb / capa
python3 $S image "foto editorial de hot roll crocante, fundo escuro, vapor" -o clientes/<cliente>/editados/thumb.png
```

## Fluxo sugerido
1. `text` → roteiro com gancho, corpo e CTA.
2. `vision` → escolher tomadas a partir da folha de contato (skill `video-viral`).
3. `elevenlabs` → narração/SFX/trilha.
4. `video-viral` → montagem final.
