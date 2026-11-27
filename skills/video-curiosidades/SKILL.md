---
name: video-curiosidades
description: Cria vídeos verticais (Reels/TikTok, 1080x1920, 45–90s) no estilo "recorte de reportagem + curiosidades + contagem" aprovado em campanha real de hortifrúti — gancho com loop aberto, benefícios numerados (#1…#5) com vídeo emoldurado sobre o próprio vídeo desfocado e card de notícia com fonte, legenda palavra a palavra com destaque verde, revelação final, CTA com fachada real e contatos, narração feminina natural (Thalita) sem música. Use quando pedirem "vídeo no estilo", "estilo curiosidades", "estilo recorte de reportagem" ou um vídeo de benefícios/curiosidades sobre qualquer produto.
---

# Vídeo de curiosidades (estilo recorte de reportagem)

Modelo pronto (vídeo de 68s sobre os benefícios do suco de laranja): `skills/video-curiosidades/template/`. Os vídeos e a narração não vêm no repositório: gere com `prep_clips.sh` e `narracao.py`.

## O estilo, em uma frase
O gancho esconde uma revelação ("você joga fora a parte mais poderosa…"). Depois vem uma contagem de benefícios em que cada um é uma "matéria": selo laranja `#N` + título, vídeo emoldurado com etiqueta, recorte de notícia com chapéu, manchete, dado e fonte. A revelação fecha o loop, e o CTA mostra a loja real com os contatos.

## Estrutura (tempos do exemplo de 68s)
| Bloco | Tempo | Visual | Arquivo do modelo |
|---|---|---|---|
| Gancho | 0–3,6 | Cena forte em tela cheia + câmera lenta, texto palavra a palavra, palavra-chave em caixa laranja | `hook.html` |
| Provocação | 3,6–4,9 | "?" verde gigante girando + flash branco | `tease.html` |
| Benefício (molde) | 6–9s cada | Selo `#N` + TÍTULO com sublinhado verde; vídeo emoldurado (borda branca) sobre o mesmo vídeo desfocado e escurecido; etiqueta ("espremido na hora"); depois o card de notícia sobe (pílula, manchete com trecho laranja, dado, fonte) | `b1.html` (barras), `gen_beneficio.py` → `b2/b3/b5` (equação ou checklist) |
| Benefício (número) | ~6s | Tela cheia + contador gigante (0→88%) + selo verde + fonte | `b4.html` |
| Revelação | ~6s | "A parte que você / JOGA FORA" → corte seco + flash → "A CASCA" em caixa laranja batendo + card | `casca.html` |
| Dica prática | ~7s | Pílula verde + card de passos numerados 1-2-3 sobre vídeo | `receita.html` |
| CTA | ~10s | Fotos reais do produto ("FRESQUINHA / TODO DIA") → fachada real emoldurada ("nossa loja") + card com endereço, WhatsApp e @ (ícones) | `cta.html` |
| Assinatura | ~5s | Logo grande + slogan em pílula verde + card de contatos fixo | `fim.html` |
| Legendas | todo o vídeo, menos gancho e CTA | Frase inteira em placa verde-escura; palavra-chave acende em verde no tempo da fala | `caps.html` (gerado por `gen_caps.py`) |
| Logo de canto | todo o vídeo, menos assinatura | Canto **superior direito**, 140px, 80% opacidade | `index.html` |

## Identidade (troque por cliente no `:root` e nos estilos das cenas)
- Cores: verde `#8bd400` (destaque), verde-escuro `#0f3d1c` (placas e fundo), laranja `#f26b1d` (selos), destaque de texto no card `#c4500f`, branco nos cards.
- Fontes: **Archivo Black** (títulos, selos, números), **Montserrat 800/900** (legendas, rótulos), **Inter 900** (manchete do card).
- Grade: skill `alinhamento-video` (eixo 540, coluna 120–960, legenda 180–900, texto entre y 288 e 1248).
- Ritmo: troca visual a cada 1–3s, flash branco só nos cortes-chave (gancho→provocação, provocação→#1, revelação, assinatura).
- Áudio: **só narração**, voz **Thalita** (Microsoft neural pt-BR, `+10%` de velocidade), sem música, normalizada em −15 LUFS (fica ≈ −12,5 LUFS no MP4). A voz Kokoro (`pm_alex`) foi **reprovada** por soar como estrangeiro falando português.

## Passo a passo
1. **Roteiro**: skill `roteiro-viral`, estrutura **Loop aberto + Contagem**. São 5 benefícios (o melhor fica na revelação), um dado com fonte por benefício, linguagem "ajuda" e nunca "cura". Salve em `clientes/<cliente>/roteiros/<tema>.md`.
2. **Projeto**: copie o modelo:
   `cp -R skills/video-curiosidades/template clientes/<cliente>/<tema>` → troque `assets/img/logo.png`, as cores e os contatos (`cta.html`, `fim.html`).
3. **Cenas**: gravações do cliente em `brutos/`. Se faltar, use Pexels pelo Chrome do usuário: busque, pegue os IDs na página e baixe com `curl -L https://www.pexels.com/download/video/<ID>/`. Faça uma folha de contato e anote tudo num `CATALOGO.md`. Recorte com `prep_clips.sh`: tudo em 1080x1920 a 30fps, `_blur` para os fundos dos benefícios e câmera lenta interpolada (`minterpolate`) nas cenas de textura.
4. **Narração**: escreva as falas em `clientes/<cliente>/roteiros/<tema>_falas.txt` (uma por linha, `|0.6` = pausa) e rode
   `python3 skills/elevenlabs/scripts/narracao.py <falas.txt> --out <projeto>/assets/voice`.
   Ele usa o ElevenLabs se houver chave e voz no `.env`; senão usa a Thalita. Gera `vo_full.wav` já normalizado e `falas.json` com os tempos de cada fala.
   Exemplo: `skills/video-curiosidades/exemplo_falas.txt`. Detalhes:
   - Voz padrão (aprovada): `.venv-tts/bin/edge-tts --voice pt-BR-ThalitaMultilingualNeural --rate=+10% --text "<fala>" --write-media tN.mp3`. Alternativas: `pt-BR-FranciscaNeural` (feminina clássica) e `pt-BR-AntonioNeural` (masculina). Ela entende "vitamina C" e "Avenida 20" como estão escritos.
   - Corte o silêncio das pontas de cada fala (`silenceremove` + `areverse`) antes de juntar.
   - Para trocar a voz de um vídeo pronto sem refazer as cenas, use `atempo` (0,9–1,15) para encaixar cada fala nova no espaço da antiga e depois ajuste só os gatilhos que mudarem mais de 0,3s.
   - Voz premium: skill `elevenlabs` (`tts`), com a chave no `.env`.
   - Atenção: a voz da Microsoft vem do serviço "Ler em voz alta" do Edge, sem contrato comercial. Para clientes grandes ou campanhas pagas de alto valor, prefira ElevenLabs.
   - Junte as falas com pausas de 0,35–0,7s (`adelay` + `amix` + `loudnorm=I=-15`) em `assets/voice/vo_full.wav`.
5. **Tempos**: `npx hyperframes transcribe assets/voice/vo_full.wav -e whisper -m small -l pt` gera `transcript.json`.
6. **Legendas**: edite `GROUPS` em `gen_caps.py` com o texto correto e a palavra-chave entre `[colchetes]`. Rode `python3 gen_caps.py transcript.json <início> <fim>`. O script corrige sozinho o que o Whisper errou.
7. **Benefícios**: edite `BENEFICIOS` em `gen_beneficio.py`: título, vídeo, manchete, `body` = `eq` (A + B = C) ou `checks` (lista ✓, com o último riscado ✗ se quiser) e os tempos locais tirados do transcript. Rode `python3 gen_beneficio.py`. Ajuste `b1.html` (barras comparando dois números) e as cenas especiais à mão.
8. **Montagem**: em `index.html`, cada cena começa ~0,15s antes da sua fala. A duração total é o fim da narração + 1,6s.
9. **Checagem**, nesta ordem:
   - `npx hyperframes check`: zero erros.
   - `node skills/alinhamento-video/scripts/align_audit.mjs <projeto> --at <instantes de repouso>`: zero problemas.
   - `npx hyperframes snapshot --at ...`: olhe os quadros procurando marca d'água de celular, placas de preço, texto duplicado ou espaços vazios.
10. **Prévia primeiro**: mande ~10s (gancho + benefício #1) para aprovação, depois o vídeo inteiro: `npx hyperframes render -q delivery -o ../editados/<nome>.mp4`.

## Armadilhas já resolvidas
- **Moldura com `data-start`** e vídeo dentro dela quebram a extração de quadros. A moldura não tem tempo próprio: só o `<video>` é timed, e a moldura entra via GSAP.
- **Destaque da legenda com `scale` > 1** cobre a palavra vizinha. Use `scale: 1`.
- **Grupo de legenda com 3 linhas** passa da zona segura. Máximo de ~5 palavras por grupo.
- **Card com texto longo** fica pouco tempo na tela. Conte 0,5s + 0,3s por palavra; encurte a manchete ou entre com o card antes.
- **Fotos de celular** têm marca d'água ("Galaxy A52") no rodapé e placas de preço no topo. Use `object-position` para cortar as duas.
- **Logo no canto superior esquerdo** fica escondida pelo perfil e pelo "Reels". Use sempre o direito.
- **Clipes com outra fruta** (toranja, limão) não entram no vídeo. Descarte e registre no catálogo.
