# Catálogo de skills

Todas as skills instaladas neste projeto, para que servem e de onde vêm.
Para chamar uma skill no Claude Code, digite `/nome-da-skill` (ou só peça a tarefa: o Claude escolhe a skill certa sozinho).

> **Instalar tudo em outro computador** (Mac/Linux, precisa de git, python3 e Node 22+):
> ```bash
> bash <(curl -fsSL https://raw.githubusercontent.com/dimmesheldon/skills-videos-virais/main/instalar-rapido.sh)
> ```

---

## 1. Vídeo: skills próprias (Dimme Sheldon, MIT)
| Skill | Para que serve |
|---|---|
| `roteiro-viral` | Roteiro viral em PT-BR para qualquer assunto: gancho nos 2 primeiros segundos, loop de curiosidade, CTA, texto de tela e plano de cenas. |
| `pergaminho` * | Estilo padrão dos Shorts bíblicos: papel antigo, ilustrações em rascunho colorido, letra manuscrita, narração Thalita sem música. |
| `azulpadrao` * | Estilo "giz no quadro azul" dos primeiros Shorts do canal Bereia EBD. |
| `video-curiosidades` | Estilo "recorte de reportagem + curiosidades + contagem" (#1…#5), com modelo pronto. |
| `alinhamento-video` | Grade 1080×1920 e auditoria que mede a posição real de cada texto e objeto. |
| `elevenlabs` | Narração (ElevenLabs ou a voz grátis Thalita), efeitos sonoros e trilha. |
| `openai` | Textos, análise de quadros, transcrição e imagens pela API da OpenAI. |
| `video-viral` | Montagem 9:16 com ffmpeg a partir de vídeos de celular. |
| `nami` * | Estilo de anúncio do cliente Nami Sushi. |

\* Ficam só neste projeto (são estilos de clientes/apps próprios) e não vão para o repositório público.

## 2. Vídeo: HyperFrames (HeyGen, Apache-2.0)
| Skill | Para que serve |
|---|---|
| `hyperframes` | Vídeo feito em HTML: o motor de todos os nossos vídeos. Regras de render e fluxo de trabalho. |
| `hyperframes-cli` | Comandos do HyperFrames: criar, checar quadros, prévia, renderizar. |
| `hyperframes-registry` | ~450 blocos prontos: transições, títulos animados, legendas, gráficos, efeitos. |
| `media-use` | Pegar ou gerar mídia: música, SFX, imagens, voz, transcrição, recortes, correção de cor. |
| `figma` | Trazer designs do Figma para dentro do vídeo. |
| `remotion-to-hyperframes` | Converter projetos do Remotion (e outros) para HyperFrames. |
| `reverse-any-video` | Recriar um vídeo de referência como projeto editável. |
| `slideshow` | Apresentações ao vivo em HyperFrames. |
| `style-sampling` | Fazer um episódio novo num estilo de vídeo já testado. |

## 3. Vídeo: Remotion (remotion-dev/skills)
Remotion é o "React que vira vídeo". Uso grátis para pessoas físicas e empresas pequenas; empresas maiores precisam de licença (veja `/remotion-license` em remotion.dev).
| Skill | Para que serve |
|---|---|
| `remotion-best-practices` | Boas práticas oficiais para escrever vídeos em Remotion. |
| `remotion-create` | Criar um projeto Remotion novo. |
| `remotion-render` | Renderizar vídeos Remotion (local ou na nuvem). |
| `remotion-captions` | Legendas animadas a partir de transcrição. |

## 4. Instagram (Jake Schincariol, instagram-agent-skill, MIT)
| Skill | Para que serve |
|---|---|
| `ig-reel` | Transforma uma ideia num Reel: opções de gancho (26 fórmulas com nota), fala, texto de tela e roteiro cronometrado. |
| `ig-viral` | Pesquisa os Reels que estão bombando no seu nicho, mede quanto cada um superou a média da conta e monta um arquivo de referências. |
| `ig-audit` | Analisa o que você já postou: o que funcionou, por quê, e o que parar de fazer. |
| `ig-caption` | Escreve e revisa a legenda: a primeira linha antes do "mais", o corpo, o pedido e 3 hashtags. |
| `ig-repurpose` | Transforma um conteúdo longo (vídeo do YouTube, live, podcast, post) numa semana de Reels e carrosséis. |
| `ig-plan` | Planeja a semana: o que postar, formato, horário e com quem interagir. |
| `ig-dm` | Mensagens diretas que recebem resposta: entrega de palavra-chave, abordagem, parceria e follow-up. |
| `ig-human` | Tira a "cara de IA" de um texto (travessões, palavras-clichê, caracteres invisíveis) e dá uma nota. |

As skills `ig-*` foram escritas em inglês, mas funcionam em português: é só pedir a resposta em PT-BR.

## 5. Texto mais humano
| Skill | Origem | Para que serve |
|---|---|---|
| `unslop` | theclaymethod/unslop (MIT) | Revisa textos e aponta/remove padrões típicos de IA, mantendo a sua voz. Bom para roteiros, legendas e descrições. |

## 6. Design de páginas e telas
| Skill | Origem | Para que serve |
|---|---|---|
| `impeccable` | Paul Bakaus (pbakaus/impeccable, Apache-2.0) | Desenhar, criticar, auditar e polir interfaces: sites, landing pages, telas de app. |
| `hallmark` | Together AI (nutlope/hallmark, MIT) | Criar páginas novas que parecem feitas por designer, não "geradas por IA". Ideal para o site do Bereia EBD ou páginas de clientes. |

## 7. Programação e organização (para os apps Bereia EBD e Ministério PRO)
| Skill | Origem | Para que serve |
|---|---|---|
| `grill-me` | Matt Pocock (mattpocock/skills, MIT) | O Claude te faz perguntas difíceis sobre uma ideia/plano até tudo ficar claro. |
| `to-spec` | Matt Pocock | Transforma a conversa numa especificação (o que construir). |
| `tdd` | Matt Pocock | Programar com testes primeiro (vermelho → verde → refatorar). |
| `diagnosing-bugs` | Matt Pocock | Roteiro para achar bugs difíceis e lentidão. |
| `handoff` | Matt Pocock | Resume a sessão para continuar em outra conversa sem perder contexto. |
| `teach` | Matt Pocock | Modo professor: te ensina um assunto passo a passo. |
| `writing-for-agents` | Matt Pocock | Como escrever skills e arquivos CLAUDE.md bem feitos. |
| `ponytail` | DietrichGebert/ponytail (MIT) | Modo "dev sênior preguiçoso": a menor mudança que resolve, sem exagero. |
| `ponytail-review` | DietrichGebert/ponytail (MIT) | Revisão de código explicada em linguagem simples. |
| `egm-lite`, `egm-brainstorm`, `egm-draft`, `egm-review` | Google (google/elephant-goldfish-model) | "Projete com um elefante, revise com um peixinho": um agente com memória longa desenha, outro sem memória revisa com olhar fresco. |
| `graphify` | safishamsi/graphify (Apache-2.0/MIT) | Transforma uma pasta (código, docs, vídeos) num mapa de conhecimento navegável. Precisa de `pip install graphifyy`. |

## 8. Documentação e internet
| Skill | Origem | Para que serve |
|---|---|---|
| `context7-mcp`, `find-docs` | Upstash (upstash/context7, MIT) | Busca a documentação **atualizada** de qualquer biblioteca (evita código com API velha). O servidor MCP Context7 já está ligado em `.mcp.json`. |
| `agent-reach` | Panniantong/Agent-Reach (MIT) | Deixa o Claude ler YouTube (legendas), Reddit, X/Twitter, Instagram e outros. Só leitura. Para ativar tudo: `pip install agent-reach && agent-reach install --env=auto`. |
| `cloudflare` | Cloudflare (cloudflare/skills, Apache-2.0) | Escolher e usar produtos Cloudflare (sites, Workers, armazenamento, DNS, erros 52x). |
| `wrangler` | Cloudflare | Comandos do Wrangler para publicar/rodar projetos na Cloudflare. |

---

## Ferramentas conectadas
| Ferramenta | Para que serve | Como instalar |
|---|---|---|
| **FFmpeg** | Cortar, juntar, converter, mixar áudio e vídeo | `brew install ffmpeg` |
| **yt-dlp** | Baixar vídeos/áudios de referência (YouTube, Instagram etc.) para estudo | `brew install yt-dlp` |
| **Whisper** (whisper.cpp) | Transcrever áudio localmente, grátis, palavra por palavra | `brew install whisper-cpp` + modelo `ggml-small.bin` em `~/.cache/whisper/` |
| **Remotion** | Vídeo em React (alternativa ao HyperFrames) | `npx create-video@latest` (sem instalação global) |
| **Context7** | Documentação atualizada de bibliotecas | `claude mcp add context7 -- npx -y @upstash/context7-mcp` |

Use o yt-dlp só para estudar referências ou baixar conteúdo seu/com permissão; não republique vídeo de outras pessoas.

## Créditos
Todo o crédito das skills de terceiros é dos autores originais. Links e licenças em [CREDITOS.md](https://github.com/dimmesheldon/skills-videos-virais/blob/main/CREDITOS.md).
