# Skills de vídeos virais para o Claude Code

Skills em português para criar **vídeos verticais (Reels, TikTok, Shorts) e criativos de tráfego pago** com o [Claude Code](https://claude.com/claude-code): roteiro, narração, montagem, legendas e checagem de alinhamento.

## Instalação em 1 comando (Mac/Linux)
```bash
bash <(curl -fsSL https://raw.githubusercontent.com/dimmesheldon/skills-videos-virais/main/instalar-rapido.sh)
```
Precisa de git, python3 e Node 22+. Rode o mesmo comando de novo para atualizar tudo.

**Lista completa de skills e para que serve cada uma: [CATALOGO.md](CATALOGO.md)** (vídeo, Instagram, design, programação, documentação).

## Instalação manual
```bash
git clone https://github.com/dimmesheldon/skills-videos-virais.git
cd skills-videos-virais
./instalar.sh            # vale para todos os projetos
# ou: ./instalar.sh ~/meu-projeto   (só para um projeto)
```
O instalador:
- **baixa as skills de terceiros direto da fonte original** (lista em `skills-lock.json`: HyperFrames, Remotion, Instagram Agent, Matt Pocock, Impeccable, Hallmark, Ponytail, Context7 e outras; veja [CREDITOS.md](CREDITOS.md)), na versão mais nova. Se não houver internet, usa a cópia incluída aqui;
- liga todas as skills em `~/.claude/skills`;
- cria `~/.config/skills-videos/.env` para as suas chaves;
- instala a voz gratuita (Thalita);
- conecta o MCP **Context7** (documentação atualizada);
- confere `ffmpeg`, `yt-dlp`, `whisper-cli`, `python3` e Node 22+, e baixa o modelo do Whisper.

Para atualizar tudo: `git pull && ./instalar.sh` (as skills de terceiros também são atualizadas da fonte).

**Chaves** (opcionais): edite `~/.config/skills-videos/.env`. Também dá para pôr um `.env` na pasta do projeto.
```
ELEVENLABS_API_KEY=     # voz premium, efeitos e trilha (elevenlabs.io → Settings → API Keys)
ELEVENLABS_VOICE_ID=    # id da voz escolhida
OPENAI_API_KEY=         # roteiros, análise de quadros, imagens
```
Sem chave nenhuma, tudo funciona com a voz gratuita **Thalita** (pt-BR).

## As skills
| Skill | O que faz |
|---|---|
| `roteiro-viral` | Roteiro viral para qualquer assunto: briefing, 6 estruturas, 5 ganchos A/B, corpo, CTA e checklist |
| `video-curiosidades` | Estilo "recorte de reportagem + curiosidades + contagem" (vídeo de 45–90s), com **modelo HyperFrames pronto** em `template/` |
| `alinhamento-video` | Grade de layout 1080×1920 e **auditoria automática** que mede a posição real de cada texto e objeto |
| `elevenlabs` | Narração completa a partir de um arquivo de falas (`narracao.py`): ElevenLabs ou Thalita, com cortes, pausas, −15 LUFS e tempos. Também gera efeitos e trilha |
| `openai` | Textos e ganchos, análise de quadros (vision), transcrição e imagens |
| `video-viral` | Montagem 9:16 cinematográfica com ffmpeg a partir de vídeos de celular (EDL → MP4) |
| `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`, `figma`, `remotion-to-hyperframes`, `reverse-any-video`, `slideshow`, `style-sampling` | **De terceiros**: skills oficiais do [HyperFrames](https://github.com/heygen-com/hyperframes) (HTML → vídeo), da HeyGen, sob Apache-2.0. Baixe direto da fonte com `npx skills add heygen-com/hyperframes`. Links de cada uma em [CREDITOS.md](CREDITOS.md) |

## Fluxo recomendado
1. `/roteiro-viral`: roteiro e arquivo de falas (uma por linha).
2. `python3 ~/.claude/skills/elevenlabs/scripts/narracao.py falas.txt --out <projeto>/assets/voice`
3. `/video-curiosidades`: copie `template/`, troque a logo, as cores e os contatos, e gere legendas e cenas.
4. `/alinhamento-video`: `node ~/.claude/skills/alinhamento-video/scripts/align_audit.mjs <projeto> --at 1,5,10`
5. Mande uma prévia de ~10s para aprovação e depois renderize: `npx hyperframes render -q delivery`.

## Requisitos
- Claude Code
- ffmpeg
- Python 3.10+
- Node 22+ (para o HyperFrames)

## Créditos
As skills de outras pessoas estão listadas, com nome, autor e endereço para baixar, em **[CREDITOS.md](CREDITOS.md)**.

## Licença
- As skills próprias (`roteiro-viral`, `video-curiosidades`, `alinhamento-video`, `elevenlabs`, `openai`, `video-viral`) estão sob licença MIT (`LICENSE`).
- As skills do HyperFrames são © HeyGen, sob Apache-2.0 (`LICENSE-HYPERFRAMES`), e vêm sem modificações. Versões em `skills-lock.json`.
- A voz Thalita usa o serviço "Ler em voz alta" do Microsoft Edge, sem contrato comercial. Para campanhas grandes, use o ElevenLabs.
