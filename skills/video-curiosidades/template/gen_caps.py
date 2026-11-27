#!/usr/bin/env python3
"""Gera compositions/caps.html a partir do texto correto (GROUPS) + tempos do Whisper (transcript.json).
Uso: python3 gen_caps.py transcript.json [inicio_da_cena=3.6] [fim=53.75]
Cada grupo: (texto, palavra(s) em destaque). Sintaxe: palavras do destaque entre [colchetes]."""
import json, re, sys, unicodedata, difflib, html

GROUPS = [
    "Já te [conto] qual é",
    "Benefício número 1: [imunidade]",
    "Um copo de suco [natural]",
    "tem toda a [vitamina C]",
    "que um adulto precisa no [dia]",
    "Número 2: [ferro]",
    "A [vitamina C] ajuda o corpo",
    "a absorver o [ferro] dos alimentos",
    "Suco de laranja com [feijão]",
    "é combinação de vó, e [funciona]",
    "Número 3: [digestão]",
    "Tomado com o [bagaço]",
    "o suco mantém as [fibras]",
    "que ajudam o [intestino]",
    "a funcionar",
    "Número 4: [hidratação]",
    "A laranja é quase [90%] água",
    "Perfeita pro nosso [calor]",
    "E o número 5 é puro [prazer]",
    "O [cheirinho] da laranja",
    "ajuda a [relaxar]",
    "e o docinho natural dá [energia]",
    "sem precisar de [refrigerante]",
    "Ela concentra mais [antioxidantes]",
    "do que o próprio [suco]",
    "Lava bem, [ferve] a casca",
    "por [5 minutos] e pronto:",
    "um [chá] cheiroso",
    "que ajuda na [digestão]",
    "e alivia o [estufamento]",
]

def norm(w):
    w = unicodedata.normalize('NFKD', w.lower())
    w = ''.join(c for c in w if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9%]', '', w)

tr = json.load(open(sys.argv[1]))
tw = tr if isinstance(tr, list) else tr.get('words', tr)
scene0 = float(sys.argv[2]) if len(sys.argv) > 2 else 3.6
scene_end = float(sys.argv[3]) if len(sys.argv) > 3 else 53.75
tw = [w for w in tw if w['start'] >= scene0 - 0.1]

# tokens do roteiro, com marca de grupo e destaque
toks = []
for gi, g in enumerate(GROUPS):
    for m in re.finditer(r'\[([^\]]+)\]|(\S+)', g):
        if m.group(1):
            parts = m.group(1).split()
            for k, p in enumerate(parts):
                toks.append(dict(g=gi, text=p, hl=True, hlfirst=(k == 0), hllen=len(parts)))
        else:
            toks.append(dict(g=gi, text=m.group(2), hl=False))

a = [norm(t['text']) for t in toks]
b = [norm(w['text']) for w in tw]
sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
for blk in sm.get_matching_blocks():
    for k in range(blk.size):
        toks[blk.a + k]['t'] = tw[blk.b + k]['start']; toks[blk.a + k]['e'] = tw[blk.b + k]['end']
# fuzzy para os não casados (ex.: "C" -> "ser", "pro" -> "para")
for i, t in enumerate(toks):
    if 't' in t: continue
    prev = next((toks[j] for j in range(i - 1, -1, -1) if 't' in toks[j]), None)
    nxt = next((toks[j] for j in range(i + 1, len(toks)) if 't' in toks[j]), None)
    lo = prev['e'] if prev else scene0
    hi = nxt['t'] if nxt else lo + 0.4
    t['t'] = round(lo + 0.02, 3); t['e'] = round(max(hi - 0.02, t['t'] + 0.1), 3)

groups = {}
for t in toks: groups.setdefault(t['g'], []).append(t)
rows = []
gl = sorted(groups)
for idx, gi in enumerate(gl):
    ws = groups[gi]
    st = ws[0]['t'] - 0.06
    end_words = ws[-1]['e'] + 0.35
    nxt_st = groups[gl[idx + 1]][0]['t'] - 0.06 if idx + 1 < len(gl) else scene_end
    en = min(nxt_st, max(end_words, st + 0.6), scene_end)
    spans = []
    i = 0
    while i < len(ws):
        w = ws[i]
        if w['hl'] and w.get('hlfirst'):
            n = w['hllen']; txt = ' '.join(x['text'] for x in ws[i:i + n]); tt = w['t']
            spans.append(f'<span class="w hl" data-t="{tt - scene0:.2f}">{html.escape(txt)}</span>'); i += n
        else:
            spans.append(f'<span class="w">{html.escape(w["text"])}</span>'); i += 1
    rows.append((gi, st - scene0, en - st, ''.join(spans)))

caps = '\n'.join(
    f'    <div id="cap{gi + 1}" class="cap clip" data-start="{s:.2f}" data-duration="{d:.2f}" data-track-index="0">\n'
    f'      <span class="plate">{sp}</span>\n    </div>' for gi, s, d, sp in rows)

out = f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    .cap {{ position: absolute; left: 180px; width: 720px; top: 1050px; text-align: center; font-family: "Montserrat", sans-serif; font-weight: 900;
      font-size: 52px; line-height: 1.15; color: #fff; text-transform: uppercase; text-shadow: 0 3px 0 rgba(0,0,0,.55); }}
    .cap .plate {{ background: rgba(10,30,15,.82); border-radius: 18px; padding: 8px 8px 4px; line-height: 1.5; -webkit-box-decoration-break: clone; box-decoration-break: clone; }}
    .cap .w {{ display: inline-block; margin: 0 6px; }}
    .cap .w.hl {{ background: rgba(139,212,0,0); color: #fff; padding: 0 12px; border-radius: 10px; }}
  </style>
  <div id="root" data-composition-id="caps" data-width="1080" data-height="1920">
{caps}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    document.querySelectorAll("#root .cap").forEach((cap) => {{
      tl.fromTo(cap, {{ scale: 0.85, y: 20 }}, {{ scale: 1, y: 0, duration: 0.16, ease: "back.out(2.2)" }}, parseFloat(cap.dataset.start));
    }});
    document.querySelectorAll("#root .cap .w.hl").forEach((el) => {{
      const t = parseFloat(el.dataset.t);
      tl.fromTo(el, {{ backgroundColor: "rgba(139,212,0,0)", color: "#ffffff", scale: 1 }}, {{ backgroundColor: "rgba(139,212,0,1)", color: "#0f3d1c", scale: 1, duration: 0.12, ease: "power2.out" }}, t);
    }});
    window.__timelines["caps"] = tl;
  </script>
</template>
'''
open('compositions/caps.html', 'w').write(out)
for gi, s, d, sp in rows:
    print(f'{s + scene0:6.2f}–{s + scene0 + d:6.2f}  {re.sub("<[^>]+>", "", sp)}')
