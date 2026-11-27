---
name: video-viral
description: Monta vídeos verticais (9:16) cinematográficos para Reels/TikTok/anúncios a partir de vídeos de celular, com ffmpeg — escolha de tomadas, câmera lenta, color grading, textos, SFX e trilha. Use para criativos de clientes em clientes/<cliente>/.
---

# Vídeo viral (ffmpeg)

## Estrutura por cliente
```
clientes/<cliente>/
  brutos/     vídeos originais (não vão para o git)
  roteiros/   roteiro + decupagem (edl.json)
  audio/      narração, SFX, trilha (ElevenLabs)
  editados/   renders finais (não vão para o git)
```

## Passo a passo
1. **Decupar**: `skills/video-viral/scripts/contact_sheet.sh <brutos> <saida>` gera um JPG por clipe. Olhe os quadros (ou use `openai vision`) e anote os melhores trechos.
2. **Roteiro** (20s para tráfego pago): gancho 0–2s (imagem mais apetitosa), desenvolvimento 2–15s, CTA 15–20s.
3. **EDL**: escreva `clientes/<cliente>/roteiros/edl.json` com cortes (`src`, `start`, `dur`, `speed`, `zoom`).
4. **Trilha**: com chave → skill `elevenlabs` (`music`). Sem chave → `.venv/bin/python skills/video-viral/scripts/synth_music.py out.wav --seconds 20 --bpm 120 --cta 16` (pop chinês moderno sintetizado: pentatônica, guzheng, gongo, trap).
5. **Render**: `.venv/bin/python skills/video-viral/scripts/render.py clientes/<cliente>/roteiros/<nome>.edl.json` (`--overlay-only` reaproveita os cortes já renderizados e refaz só textos/fumaça/mix).

Exemplo completo: veja o formato abaixo.

## Formato do EDL
```json
{
  "src_dir": "moves",
  "out": "clientes/<cliente>/editados/video_20s.mp4",
  "width": 1080, "height": 1920, "fps": 30,
  "grade": "warm",
  "music": "clientes/<cliente>/audio/trilha.wav", "music_volume": 0.9,
  "cuts": [{"src": "IMG_4258.mov", "start": 1.2, "dur": 2.0, "speed": 0.5,
            "zoom_from": 1.05, "zoom": 1.25, "focus": [0.5, 0.4], "audio": 0.8}],
  "texts": [{"text": "CROCANTE", "start": 0.1, "end": 1.9, "y": 0.2, "size": 180, "color": "#FFD400", "anim": "pop"}],
  "steam": [{"start": 0, "end": 2, "x": 0.5, "y": 0.42, "w": 0.1, "strength": 0.6}],
  "flashes": [{"at": 2.0, "dur": 0.18}]
}
```
- Cortes: `speed` < 1 = câmera lenta com interpolação de movimento (`dur` é a duração final); `zoom_from`→`zoom` = push-in; `focus` = centro do zoom (0–1); `audio` = volume do som original (chiado da fritura etc.).
- Textos (`anim`): `pop` (entra com overshoot e girando, sai crescendo), `words` (palavra a palavra), `slide`/`slideR` (entra pela esquerda/direita, sai pelo lado oposto), `drop` (cai de cima). Opcionais: `x`, `box` (cor da caixa), `color`, `rot`, `tilt`, `stagger`.
- `steam`: fumaça procedural subindo de (`x`,`y`) — para comida quente sem vapor visível na gravação.
- `flashes`: flash branco no corte (drop/CTA).
- `grade`: `warm` (comida), `teal` (cinema), `none`. Qualidade: fonte 4K → lanczos, hqdn3d, unsharp, vinheta, x264 CRF 15.
- Mantenha textos entre y 0.15 e 0.72 (zona segura de Reels/TikTok/anúncios).

## Regras cinematográficas
- Cortes de 1–2,5s, ritmo acelerando até o clímax (quebrar o hot / molho).
- Câmera lenta em momentos de textura: vapor, queijo esticando, molho escorrendo.
- Vinheta + grão leve + contraste; sem rostos (enquadrar da cintura para baixo/mãos).
- Áudio: chiado/crocância realçados no corte; trilha com batida marcando as trocas.
