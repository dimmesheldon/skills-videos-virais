#!/usr/bin/env python3
"""Gera cenas de benefício no molde do #1 (selo + título, vídeo emoldurado sobre o próprio vídeo desfocado,
depois um card estilo recorte de reportagem). Edite BENEFICIOS e rode: python3 gen_beneficio.py"""

BENEFICIOS = [
    dict(id="b2", num="#2", title="Ferro", dur=8.75, video="ferro", label="vitamina C + ferro",
         t_title=0.9, t_card=1.5, pill="NUTRIÇÃO", meta="Curiosidade",
         headline='Vitamina C <b>aumenta a absorção</b> do ferro dos vegetais, como o do feijão',
         body="eq", items=[("Laranja", 5.89), ("Feijão", 6.63), ("Mais ferro", 8.02)],
         src="Fonte: OMS · Ministério da Saúde"),
    dict(id="b3", num="#3", title="Digestão", dur=6.4, video="gomos", label="com bagaço",
         t_title=0.96, t_card=1.7, pill="SAÚDE", meta="Curiosidade",
         headline='Suco <b>com bagaço</b> mantém as fibras da laranja',
         body="checks", items=[("Bagaço no copo", 2.59), ("Mais fibras", 4.0), ("Intestino em dia", 5.0)],
         src="Fonte: Tabela TACO (Unicamp)"),
    dict(id="b5", num="#5", title="Prazer", dur=7.9, video="copo_mao", label="suco natural",
         t_num=0.6, t_title=1.41, t_card=2.15, pill="BEM-ESTAR", meta="Curiosidade",
         headline='Aroma de laranja <b>ajuda a relaxar</b> e o açúcar natural dá energia',
         body="checks", items=[("Aroma que relaxa", 3.81), ("Energia natural", 5.61), ("Refrigerante", 7.14)],
         strike_last=True, src="Fonte: estudos de aromaterapia com óleo de laranja"),
]

CHECK = '<svg viewBox="0 0 24 24" width="34" height="34"><circle cx="12" cy="12" r="12" fill="#8bd400"/><path d="M6.5 12.5l3.6 3.6 7.4-8" stroke="#0f3d1c" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'
CROSS = '<svg viewBox="0 0 24 24" width="34" height="34"><circle cx="12" cy="12" r="12" fill="#d9381e"/><path d="M7.5 7.5l9 9M16.5 7.5l-9 9" stroke="#fff" stroke-width="3" stroke-linecap="round"/></svg>'

def scene(b):
    i = b["id"]; d = b["dur"]; tn = b.get("t_num", 0.05); tc = b["t_card"]
    if b["body"] == "eq":
        a, bb, c = b["items"]
        body = (f'<div class="{i}-eq"><span id="{i}-e1" class="chip">{a[0]}</span><span id="{i}-p1" class="op">+</span>'
                f'<span id="{i}-e2" class="chip">{bb[0]}</span><span id="{i}-p2" class="op">=</span>'
                f'<span id="{i}-e3" class="chip strong">{c[0]}</span></div>')
        anims = (f'    tl.fromTo("#{i}-e1", {{ scale: 0, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.3, ease: "back.out(2.4)" }}, {a[1]});\n'
                 f'    tl.fromTo(["#{i}-p1", "#{i}-e2"], {{ scale: 0, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.3, ease: "back.out(2.4)", stagger: 0.08 }}, {bb[1]});\n'
                 f'    tl.fromTo(["#{i}-p2", "#{i}-e3"], {{ scale: 0, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.35, ease: "back.out(2.4)", stagger: 0.1 }}, {c[1]});\n')
    else:
        rows = []; anims = ""
        for k, (txt, t) in enumerate(b["items"]):
            last = b.get("strike_last") and k == len(b["items"]) - 1
            icon = CROSS if last else CHECK
            cls = "row strike" if last else "row"
            rows.append(f'<div id="{i}-r{k}" class="{cls}">{icon}<span>{txt}</span>{f"<i id={chr(34)}{i}-st{chr(34)}></i>" if last else ""}</div>')
            anims += f'    tl.fromTo("#{i}-r{k}", {{ x: -40, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.3, ease: "power3.out" }}, {t});\n'
            if last:
                anims += f'    tl.fromTo("#{i}-st", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.3, ease: "power2.out" }}, {t + 0.25});\n'
        body = f'<div class="{i}-rows">' + "".join(rows) + "</div>"
    return f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; overflow: hidden; background: #0f3d1c; }}
    #{i}-bg {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
    #{i}-shade {{ position: absolute; inset: 0; background: rgba(5,25,10,.45); }}
    #{i}-head {{ position: absolute; left: 120px; width: 840px; top: 300px; display: flex; align-items: center; justify-content: center; gap: 22px; }}
    #{i}-num {{ width: 128px; height: 128px; border-radius: 50%; background: #f26b1d; color: #fff; font-family: "Archivo Black", sans-serif;
      font-size: 70px; line-height: 128px; text-align: center; box-shadow: 0 12px 40px rgba(0,0,0,.4); flex: none; }}
    #{i}-title {{ font-family: "Archivo Black", sans-serif; font-size: 88px; color: #fff; text-transform: uppercase; line-height: 1; text-shadow: 0 6px 24px rgba(0,0,0,.5); }}
    #{i}-title i {{ display: block; height: 12px; background: #8bd400; border-radius: 6px; margin-top: 10px; transform-origin: 0 50%; }}
    #{i}-label {{ position: absolute; left: 144px; top: 492px; font-family: "Montserrat", sans-serif; font-weight: 800; font-size: 28px; color: #fff;
      background: rgba(15,61,28,.92); padding: 8px 18px; border-radius: 10px; z-index: 3; }}
    #{i}-frame {{ position: absolute; left: 120px; top: 520px; width: 840px; height: 640px; border-radius: 26px; overflow: hidden; border: 6px solid #fff;
      box-shadow: 0 30px 80px rgba(0,0,0,.55); transform-origin: 50% 0%; }}
    #{i}-vid {{ position: absolute; left: 0; top: -360px; width: 100%; height: 1330px; object-fit: cover; }}
    #{i}-card {{ position: absolute; left: 120px; width: 840px; top: 500px; background: #fff; border-radius: 26px; padding: 30px 34px 26px; box-shadow: 0 30px 90px rgba(0,0,0,.6); z-index: 4; }}
    #{i}-card .meta {{ display: flex; align-items: center; gap: 14px; font-family: "Montserrat", sans-serif; font-weight: 700; font-size: 28px; color: #4a4a4a; }}
    #{i}-card .pill {{ background: #0f3d1c; color: #fff; font-weight: 800; padding: 4px 16px; border-radius: 999px; letter-spacing: 1px; }}
    #{i}-card h2 {{ font-family: "Inter", sans-serif; font-weight: 900; font-size: 50px; line-height: 1.1; color: #14181a; margin: 18px 0 24px; letter-spacing: -0.5px; }}
    #{i}-card h2 b {{ color: #c4500f; }}
    #{i}-card .src {{ margin-top: 10px; font-family: "Montserrat", sans-serif; font-weight: 600; font-size: 28px; color: #555; }}
    .{i}-eq {{ display: flex; align-items: center; justify-content: flex-start; gap: 12px; margin-bottom: 8px; }}
    .{i}-eq .chip {{ font-family: "Archivo Black", sans-serif; font-size: 34px; text-transform: uppercase; padding: 10px 18px 6px; border-radius: 14px; background: #fde3d2; color: #7a2f06; }}
    .{i}-eq .chip.strong {{ background: #0f3d1c; color: #8bd400; }}
    .{i}-eq .op {{ font-family: "Archivo Black", sans-serif; font-size: 42px; color: #14181a; }}
    .{i}-rows .row {{ position: relative; display: flex; align-items: center; gap: 16px; margin-bottom: 14px; font-family: "Montserrat", sans-serif; font-weight: 800; font-size: 36px; color: #14181a; width: fit-content; }}
    .{i}-rows .row.strike span {{ color: #8a1d0c; }}
    .{i}-rows .row i {{ position: absolute; left: 44px; right: -6px; top: 50%; height: 5px; margin-top: -2px; background: #d9381e; transform-origin: 0 50%; border-radius: 3px; }}
  </style>
  <div id="root" data-composition-id="{i}" data-width="1080" data-height="1920">
    <video id="{i}-bg" class="clip" src="assets/video/{b["video"]}_blur.mp4" muted playsinline data-start="0" data-duration="{d}" data-track-index="0"></video>
    <div id="{i}-shade"></div>
    <div id="{i}-head" class="clip" data-start="0" data-duration="{d}" data-track-index="1">
      <div id="{i}-num">{b["num"]}</div>
      <div id="{i}-title"><span data-var-text="{i}-title">{b["title"]}</span><i id="{i}-ul"></i></div>
    </div>
    <div id="{i}-frame">
      <video id="{i}-vid" class="clip" src="assets/video/{b["video"]}.mp4" muted playsinline data-start="0" data-duration="{d}" data-track-index="2"></video>
    </div>
    <div id="{i}-label" class="clip" data-start="0.3" data-duration="{tc - 0.3:.2f}" data-track-index="3">{b["label"]}</div>
    <div id="{i}-card" class="clip" data-start="{tc}" data-duration="{d - tc:.2f}" data-track-index="4">
      <div class="meta"><span class="pill">{b["pill"]}</span><span>{b["meta"]}</span></div>
      <h2 data-var-text="{i}-headline">{b["headline"]}</h2>
      {body}
      <div class="src">{b["src"]}</div>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#{i}-num", {{ scale: 0, rotation: -90 }}, {{ scale: 1, rotation: 0, duration: 0.4, ease: "back.out(2.2)" }}, {tn});
    tl.fromTo("#{i}-title", {{ x: 80, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.35, ease: "power3.out" }}, {b["t_title"]});
    tl.fromTo("#{i}-ul", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.4, ease: "power3.out" }}, {b["t_title"] + 0.25:.2f});
    tl.fromTo("#{i}-label", {{ opacity: 0, x: -20 }}, {{ opacity: 1, x: 0, duration: 0.3 }}, 0.3);
    tl.fromTo("#{i}-frame", {{ y: 260, scale: 0.85, opacity: 0, rotation: 3 }}, {{ y: 0, scale: 1, opacity: 1, rotation: 0, duration: 0.5, ease: "power3.out" }}, 0.1);
    tl.fromTo("#{i}-vid", {{ scale: 1.0 }}, {{ scale: 1.12, duration: {d}, ease: "none" }}, 0);
    tl.to("#{i}-frame", {{ y: 160, scale: 0.8, opacity: 0, duration: 0.45, ease: "power2.in" }}, {tc - 0.05:.2f});
    tl.fromTo("#{i}-card", {{ y: 380, opacity: 0, rotation: -2 }}, {{ y: 0, opacity: 1, rotation: 0, duration: 0.55, ease: "back.out(1.4)" }}, {tc});
{anims}    window.__timelines["{i}"] = tl;
  </script>
</template>
'''

for b in BENEFICIOS:
    open(f'compositions/{b["id"]}.html', 'w').write(scene(b))
    print('ok', b["id"])
