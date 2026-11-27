---
name: roteiro-viral
description: Escreve roteiros virais para Reels/TikTok/Shorts e anúncios em PT-BR, para qualquer assunto (comida, saúde, varejo, serviços, curiosidades, notícias) — gancho nos 2 primeiros segundos, loop de curiosidade, benefícios em contagem, prova/recorte de reportagem, CTA local. Entrega roteiro falado + texto de tela + plano de cenas com tempos. Use antes de gravar, narrar (elevenlabs/tts) ou montar (video-viral/hyperframes).
---

# Roteiro viral

Roteiro é o que segura a pessoa. A edição só amplifica. Toda frase precisa ganhar o próximo segundo.

## 1. Briefing (pergunte só o que faltar)
- **Cliente / produto / assunto** e **objetivo**: visita à loja, mensagem no WhatsApp, seguidor, venda online.
- **Público** (quem, onde, que dor ou desejo tem).
- **Duração**: 15–20s (anúncio), 30–45s (Reels), 60–90s (conteúdo educativo).
- **Formato de voz**: narração em off (homem/mulher), voz original do dono ou sem voz (só texto).
- **CTA**: endereço, @instagram, WhatsApp, promoção. **Sem preço**, a menos que o cliente peça.
- **Material disponível**: cenas gravadas, banco de imagens, logo. O roteiro só promete o que dá pra mostrar.

## 2. Estrutura (escolha uma)

| Estrutura | Quando usar | Esqueleto |
|---|---|---|
| **Loop aberto** | saúde, curiosidade, "segredo" | Gancho com promessa escondida → "já te conto" → itens → revelação no fim → CTA |
| **Contagem (Top N)** | benefícios, dicas, motivos | "N motivos pra…" → #N… #1 (o melhor por último) → CTA |
| **Erro comum** | educativo, autoridade | "Você está fazendo X errado" → por quê → jeito certo → CTA |
| **Mito × verdade** | saúde, mercado | Mito popular → "na verdade…" + dado → consequência prática → CTA |
| **Antes × depois / resultado primeiro** | serviços, estética, comida | Mostra o resultado em 1s → como chegou lá → CTA |
| **Recorte de notícia** | dados, tendências | Card de manchete/dado → "isso significa que…" → aplica ao público → CTA |

## 3. Gancho (0–2s) — regras
- Imagem mais forte + uma frase curta (até 10 palavras) **na tela e na voz**, desde o quadro 0.
- Use um destes gatilhos: **perda** ("você joga fora…"), **erro** ("pare de…"), **número** ("3 coisas que…"), **contraste** ("não é a vitamina C que…"), **pergunta específica**, **segredo/curiosidade**.
- Proibido começar com "Olá", "Oi pessoal", nome da loja ou logo.
- Escreva 5 ganchos alternativos e escolha 1 (entregue os outros como variações de teste A/B para tráfego).

## 4. Corpo
- Uma ideia a cada 3–5s; frase falada de até ~12 palavras.
- Cada bloco = **palavra-chave de tela** (1–3 palavras, ex.: "IMUNIDADE") + **frase falada** + **cena**.
- Reengaje a cada ~15s: "e o próximo quase ninguém sabe", "mas o melhor vem agora", contagem visível (#3, #2…).
- Um dado concreto por benefício (número, mg, %, tempo). **Só fatos verificáveis**; fale "ajuda", "contribui" — nunca "cura" ou "trata" (regra de anúncios de saúde Meta/ANVISA). Cite fonte genérica (ex.: "Tabela TACO", "Ministério da Saúde") sem imitar marca de jornal.
- "Recorte de reportagem": card estilo notícia com chapéu ("SAÚDE"), manchete factual e linha de fonte. Nunca logotipo ou nome de veículo real em manchete inventada.

## 5. CTA (últimos 5–8s)
- Feche o loop aberto antes do CTA.
- Um verbo + facilidade + local: "Passa aqui na Loja X, Rua Y, no Centro."
- Na tela: endereço, @instagram e WhatsApp juntos, por no mínimo 3s. Na voz: no máximo 2 deles.
- Termine com frase-assinatura curta (pode fazer loop com o gancho).

## 6. Entregável (sempre neste formato)
Salve em `clientes/<cliente>/roteiros/<nome>.md`:

```markdown
# <Cliente> — <tema> (<duração>, 9:16)
Objetivo · Público · Voz · CTA
## Ganchos (A/B)
1. … (escolhido)  2. …  3. …  4. …  5. …
## Roteiro
| Tempo | Voz (falado) | Texto na tela (destaque) | Cena / efeito |
|---|---|---|---|
| 0,0–2,5 | … | … | … |
## Legenda do post + hashtags
## Fontes dos dados
```

## 7. Tempo de fala
PT-BR narrado ≈ **2,6–2,9 palavras/s** em ritmo de Reels. 30s ≈ 80 palavras; 60s ≈ 165; 90s ≈ 245. Corte palavras, não acelere a voz acima de 1,1×.

## 8. Checklist antes de entregar
- [ ] Gancho funciona **sem som** (texto na tela no quadro 0)?
- [ ] Existe um motivo para assistir até o fim (loop aberto / contagem)?
- [ ] Todo dado tem fonte e nenhuma promessa de cura?
- [ ] Cada cena prometida existe no material (ou há banco de imagem)?
- [ ] CTA com endereço + @ + WhatsApp na tela?
- [ ] Duração dentro do pedido pela contagem de palavras?

Depois: narração → skill `elevenlabs` (ou `hyperframes tts`); montagem → `video-viral` (ffmpeg) ou `hyperframes`.
