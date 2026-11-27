---
name: elevenlabs
description: Gera áudio para vídeos virais — narração completa em PT-BR a partir de um roteiro (ElevenLabs premium ou a voz Thalita gratuita, já aprovada), efeitos sonoros (sfx) e trilha (music). Use ao criar locução, sound design ou música para criativos de clientes.
---

# ElevenLabs + narração

Scripts (só biblioteca padrão do Python + ffmpeg):
- `skills/elevenlabs/scripts/narracao.py`: **narração completa de um vídeo** (use este para vídeos).
- `skills/elevenlabs/scripts/elevenlabs.py`: chamadas avulsas (uma fala, sfx, música, listar vozes).

## Configuração (uma vez)
1. Crie a conta em elevenlabs.io e copie a **API key** (Profile → API Keys).
2. No arquivo `.env` na pasta do seu projeto (ou em `~/.config/skills-videos/.env`, que vale para todos os projetos). Copie de `.env.example`:
   ```
   ELEVENLABS_API_KEY=sk_...
   ELEVENLABS_VOICE_ID=<id da voz escolhida>
   ELEVENLABS_MODEL=eleven_multilingual_v2
   ```
3. Escolha a voz: `python3 skills/elevenlabs/scripts/elevenlabs.py voices` lista as vozes da conta. Na Voice Library do site, filtre por **Portuguese → Brazilian**, adicione as candidatas à conta e teste com o trecho padrão abaixo. Prefira vozes femininas jovens e conversacionais (perfil da Thalita, que foi aprovada).
4. Faça um teste A/B contra a Thalita com o mesmo texto antes de trocar o padrão:
   ```bash
   printf 'Você toma o suco… e joga fora a parte mais poderosa da laranja.\nJá te conto qual é.\n' > /tmp/teste.txt
   python3 skills/elevenlabs/scripts/narracao.py /tmp/teste.txt --out /tmp/eleven --provider elevenlabs
   python3 skills/elevenlabs/scripts/narracao.py /tmp/teste.txt --out /tmp/thalita --provider edge
   ```

**Voz padrão hoje: Thalita** (`pt-BR-ThalitaMultilingualNeural`, `+10%`), aprovada em campanha real. A voz Kokoro `pm_alex` foi **reprovada** por soar como estrangeiro falando português; não use. Com chave e voz no `.env`, o modo `auto` passa a usar o ElevenLabs sozinho.

## Narração de um vídeo (`narracao.py`)
Arquivo de falas: **uma fala por linha**, na ordem do roteiro. Opcionalmente, `|0.6` no fim da linha define a pausa antes da próxima fala (o padrão é 0,45s).
```text
Você toma o suco… e joga fora a parte mais poderosa da laranja.
Já te conto qual é. |0.3
Benefício número um: imunidade. Um copo de suco natural tem toda a vitamina C que um adulto precisa no dia.
```
```bash
python3 skills/elevenlabs/scripts/narracao.py clientes/<cliente>/roteiros/<tema>_falas.txt \
  --out clientes/<cliente>/<projeto>/assets/voice [--provider auto|elevenlabs|edge]
```
Gera `fala01.wav…` (cortadas nas pontas), `vo_full.wav` (com as pausas, normalizado em −15 LUFS) e `falas.json` (início e fim de cada fala, para posicionar as cenas). Depois: `npx hyperframes transcribe vo_full.wav -e whisper -m small -l pt` para os tempos por palavra das legendas.

Ajustes do ElevenLabs:
- `--stability 0.35–0.5`: mais baixo dá mais emoção, mais alto dá mais constância.
- `--style 0.2–0.4`.
- `--speed 1.0–1.1`: ritmo de Reels.
- `--model`: `eleven_multilingual_v2` (estável, padrão) ou `eleven_v3` (mais expressivo).

Ajustes da Thalita: `--edge-voice pt-BR-FranciscaNeural` (feminina clássica) ou `pt-BR-AntonioNeural` (masculina); `--edge-rate +10%`.

Regras de texto:
- **Números:** escreva como quer que sejam lidos quando houver ambiguidade (o número de telefone fica só na tela).
- **Siglas e marcas:** teste uma vez ("WhatsApp" e "Instagram" funcionam nas duas vozes).
- **Não acelere** com `atempo` além de 1,15×. Para caber no tempo, corte palavras.
- **Trocar a voz de um vídeo pronto:** gere as falas novas e encaixe cada uma no início da fala antiga, com `atempo` entre 0,9 e 1,15. Depois ajuste só os gatilhos de animação que mudarem mais de 0,3s.

## Chamadas avulsas (`elevenlabs.py`)
```bash
S=skills/elevenlabs/scripts/elevenlabs.py
python3 $S tts "Crocante por fora. Cremoso por dentro." -o out.mp3 [--voice ID]   # uma fala
python3 $S sfx "close-up sizzling hot oil frying, crispy crackle" --seconds 4 -o fritura.mp3
python3 $S sfx "deep cinematic whoosh transition" --seconds 1.5 -o whoosh.mp3
python3 $S music "cinematic lo-fi, slow build, 90bpm, no vocals" --seconds 20 -o trilha.mp3
python3 $S voices                                                              # vozes da conta
```

## Boas práticas para tráfego pago
- Uma frase a cada 3–4s; gancho nos 2 primeiros segundos.
- SFX de textura (crocância, chiado, suco escorrendo) aumenta a retenção, mas só quando o cliente não pedir "apenas narração".
- Salve tudo em `clientes/<cliente>/<projeto>/assets/voice/` ou `clientes/<cliente>/audio/`.
- **Licença:** o ElevenLabs (plano pago) permite uso comercial. A Thalita vem do "Ler em voz alta" do Edge, sem contrato comercial, então para campanhas grandes prefira o ElevenLabs.
