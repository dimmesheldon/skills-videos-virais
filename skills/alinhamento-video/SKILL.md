---
name: alinhamento-video
description: Alinha textos e objetos em vídeos verticais (Reels/TikTok/Shorts, 1080x1920) feitos com HyperFrames — um eixo central único, coluna de conteúdo, grade de espaçamento de 8px e auditoria automática que mede a posição REAL de cada texto/objeto em cada instante e aponta o que está fora do eixo ou desalinhado por poucos pixels. Use sempre antes de renderizar um vídeo, quando algo "parece torto" ou quando o cliente reclamar de desalinhamento.
---

# Alinhamento de vídeo vertical

Desalinhamento quase nunca é "um elemento torto". O problema real é que **cada bloco foi centralizado numa caixa diferente**. Por exemplo, um título numa coluna de 120–888 (centro 504), a legenda em 120–780 (centro 450) e o vídeo em 0–1080 (centro 540). Cada um parece centralizado sozinho, mas juntos parecem tortos.

## 1. A grade (1080×1920)

| Token | Valor | Uso |
|---|---|---|
| `--eixo` | **x = 540** | Único eixo central. Tudo o que é centralizado usa ele. |
| `--col-l` / `--col-r` | 120 / 960 (largura 840) | Coluna de conteúdo: títulos, cards, molduras de vídeo. |
| `--leg-w` | 720 (180–900) | Largura máxima da legenda, centralizada no eixo. |
| `--topo` | y ≥ 288 | Nada de texto acima (barra do app). Logo/marca d'água podem ficar em 120–280. |
| `--base` | y ≤ 1248 | Nada de texto abaixo (legenda do post, botões). |
| `--pad` | 32 | Padding interno de cards. |
| espaçamento | múltiplos de 8 (16, 24, 32, 48, 64) | Distância entre blocos empilhados. |
| cantos | 1 raio por tipo (cards 26, pílulas 999, selos 50%) | |

Regras:
1. **Um eixo só.** Blocos centralizados usam `left: 120px; width: 840px; text-align: center` (ou `left: 50%; transform` via GSAP `xPercent: -50`). Nunca centralize numa largura assimétrica.
2. **Legenda** = `left: 180px; width: 720px` (centro 540). Placa da legenda com `box-decoration-break: clone` e o texto *dentro* da placa centralizado.
3. **Linha com ícone + texto** (ex.: selo "#1" + "IMUNIDADE"): o **grupo inteiro** fica centralizado no eixo (`display:flex; justify-content:center` dentro da coluna). Não centralize só o texto.
4. **Dentro de card**: tudo alinhado à **mesma borda esquerda** (o padding do card). Linhas de dado (rótulo | barra | valor) usam colunas fixas: rótulo com largura fixa, barras começando no mesmo x, valores encostados na ponta da sua barra ou numa coluna fixa à direita.
5. **Objetos de canto** (logo, marca d'água) ficam fora do eixo de propósito, encostados na margem segura (60 px da borda), sempre no mesmo canto. Em Reels/TikTok o **canto superior direito** é o melhor, porque o perfil fica no inferior esquerdo e o "Reels/Seguindo" no superior esquerdo.
6. **Molduras de vídeo/imagem** ocupam a coluna (120–960), ou são centralizadas no eixo com largura par.
7. **Medir no repouso**, não no meio de uma animação: as animações de entrada (`scale`, `rotation`, `x`) devem terminar exatamente na posição da grade (o "to" da animação é a grade).
8. **Fonte em caixa alta pesada** (Archivo Black, Montserrat 900) tem respiro lateral desigual. Se um título de uma palavra parecer deslocado, confie na medição da tinta (o script mede a tinta, não a div).

## 2. Auditoria automática

Com o preview rodando (`npx hyperframes preview --background` no projeto):

```bash
node skills/alinhamento-video/scripts/align_audit.mjs <projeto-id> --at 1,3.5,6,9 [--axis 540] [--tol 6] [--json]
```

- `<projeto-id>` = o nome em `/api/projects` do preview (ex.: `suco-laranja`), ou a URL completa do preview.
- Escolha instantes **depois** que cada cena terminou de entrar (estado de repouso de cada bloco).
- O script usa o `chrome-headless-shell` e o `puppeteer-core` que o HyperFrames já instala.

Ele mostra, para cada instante, a caixa real de cada texto e objeto (x, centro, y) e os problemas:

| Problema | Significado | Correção |
|---|---|---|
| `fora do eixo` | Bloco centralizado com centro ≠ 540 (± tol) | Colocar na coluna 120–960 ou na legenda 180–900. |
| `borda esquerda/direita quase igual` | Dois blocos vizinhos com bordas a 2–12 px uma da outra: parece erro | Igualar a borda (mesmo `left`/padding). |
| `centros quase iguais` | Dois blocos empilhados quase centralizados um no outro | Centralizar os dois no mesmo eixo. |
| `fora da área segura` | Texto acima de 220 / abaixo de 1500 ou a menos de 60 px da borda | Trazer para dentro da grade. |

Saída 0 = nenhum problema. Itens que devem ficar fora do eixo de propósito (logo de canto, selo encostado num título) podem ser ignorados no relatório, mas cite-os.

## 3. Fluxo
1. Antes de escrever o CSS, defina os tokens da seção 1 no `:root` do `index.html` e use-os nas cenas.
2. Depois de montar: `npx hyperframes check` (zona segura, contraste) e depois `align_audit.mjs` nos instantes de repouso.
3. Corrija até zerar os problemas reais e confira os quadros com `npx hyperframes snapshot --at ...`.
4. Só então renderize.
