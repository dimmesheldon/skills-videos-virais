#!/usr/bin/env python3
"""Renderiza um vídeo vertical a partir de um EDL JSON (ver SKILL.md).
Rodar com o Python do .venv (numpy + Pillow): .venv/bin/python skills/video-viral/scripts/render.py <edl.json>"""
import json
import math
import os
import shutil
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT = ("/System/Library/Fonts/Avenir Next Condensed.ttc", 9)  # Heavy Italic
GRADES = {
    "warm": "eq=contrast=1.12:brightness=-0.035:saturation=1.32,"
            "colorbalance=rs=-0.02:bs=0.03:rm=0.04:bm=-0.04:rh=0.05:gh=0.01:bh=-0.06,"
            "curves=all='0/0.02 0.18/0.12 0.5/0.48 0.8/0.76 1/0.93'",
    "teal": "eq=contrast=1.1:saturation=1.15,colorbalance=rs=-0.05:bs=0.08:rh=0.06:bh=-0.04",
    "none": "null",
}


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"ffmpeg falhou:\n{' '.join(cmd)}\n{r.stderr[-3000:]}")


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=r_frame_rate", "-of", "csv=p=0", path], capture_output=True, text=True).stdout
    n, d = out.split()[0].strip(",").split("/")
    has_audio = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                                "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip() != ""
    return float(n) / float(d), has_audio


def render_cut(i, c, e, tmp):
    W, H, fps = e["width"], e["height"], e["fps"]
    src = os.path.join(e["src_dir"], c["src"])
    speed, dur = c.get("speed", 1.0), c["dur"]
    sdur = dur * speed
    sfps, has_audio = probe(src)
    z0, z1 = c.get("zoom_from", 1.0), c.get("zoom", 1.0)
    nfr = max(1, int(round(sdur * sfps)))
    fx, fy = c.get("focus", [0.5, 0.5])
    zp = (f"zoompan=z='{z0}+({z1}-{z0})*on/{nfr}':"
          f"x='max(0,min(iw-iw/zoom,iw*{fx}-iw/zoom/2))':y='max(0,min(ih-ih/zoom,ih*{fy}-ih/zoom/2))':"
          f"d=1:s={W}x{H}:fps={sfps}")
    motion = (f"minterpolate=fps={fps}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1"
              if speed < 0.85 else f"fps={fps}")
    vf = ",".join([
        f"scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase:flags=lanczos,crop={W * 2}:{H * 2}",
        zp, f"setpts=(PTS-STARTPTS)/{speed}", motion,
        "hqdn3d=1.2:1.0:3:3", GRADES[e.get("grade", "warm")],
        "unsharp=5:5:0.55:5:5:0", "vignette=angle=PI/4.2", "format=yuv420p",
    ])
    vol = c.get("audio", 0)
    cmd = ["ffmpeg", "-y", "-ss", str(c["start"]), "-t", f"{sdur + 0.2:.3f}", "-i", src]
    if vol > 0 and has_audio:
        tempo = max(0.5, speed)
        af = f"atempo={tempo},volume={vol},aresample=48000,aformat=channel_layouts=stereo"
        maps = ["-map", "0:v", "-map", "0:a", "-af", af]
    else:
        cmd += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
        maps = ["-map", "0:v", "-map", "1:a"]
    out = os.path.join(tmp, f"cut{i:02d}.mp4")
    run(cmd + maps + ["-vf", vf, "-t", f"{dur:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "12",
                      "-c:a", "aac", "-b:a", "256k", "-ar", "48000", out])
    return out


# ---------- camada de overlay (textos animados, fumaça, flash) ----------

def ease_out_back(x, s=1.9):
    x = min(max(x, 0), 1) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2


def ease_in(x):
    x = min(max(x, 0), 1)
    return x * x * x


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[k:k + 2], 16) for k in (0, 2, 4))


def sprite(text, size, color="#FFFFFF", box=None, stroke=True):
    f = ImageFont.truetype(FONT[0], size, index=FONT[1])
    l, t, r, b = f.getbbox(text)
    sw = max(3, size // 14) if stroke and not box else 0
    pad = int(size * 0.28) if box else sw + size // 6
    w, h = r - l + 2 * pad, b - t + 2 * pad
    img = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if box:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((24, 28, 20 + w, 24 + h), radius=size // 5, fill=(0, 0, 0, 150))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
        d.rounded_rectangle((20, 20, 20 + w, 20 + h), radius=size // 5, fill=hexrgb(box) + (255,))
    else:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((20 + pad - l + 6, 20 + pad - t + 10), text, font=f, fill=(0, 0, 0, 170),
                                stroke_width=sw, stroke_fill=(0, 0, 0, 170))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d.text((20 + pad - l, 20 + pad - t), text, font=f, fill=hexrgb(color) + (255,),
           stroke_width=sw, stroke_fill=(0, 0, 0, 255))
    return img


def place_sprite(canvas, spr, cx, cy, scale=1.0, alpha=1.0, rot=0.0):
    if scale <= 0.01 or alpha <= 0.01:
        return
    s = spr
    if abs(scale - 1) > 0.005:
        s = s.resize((max(1, int(s.width * scale)), max(1, int(s.height * scale))), Image.BICUBIC)
    if abs(rot) > 0.1:
        s = s.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        a = s.getchannel("A").point(lambda v: int(v * alpha))
        s = s.copy()
        s.putalpha(a)
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    layer.paste(s, (int(cx - s.width / 2), int(cy - s.height / 2)))
    canvas.alpha_composite(layer)


def draw_text(canvas, el, t, sprites):
    W, H = canvas.size
    a, b = el["start"], el["end"]
    if not (a <= t <= b):
        return
    k_in, k_out = (t - a) / 0.32, (t - (b - 0.22)) / 0.22
    cx, cy = W * el.get("x", 0.5), H * el.get("y", 0.5)
    anim = el.get("anim", "pop")
    if anim == "words":
        parts = sprites[id(el)]
        gap = -el["size"] * 0.12
        total = sum(p.width for p in parts) + gap * (len(parts) - 1) - 40 * len(parts)
        x = cx - total / 2
        for n, p in enumerate(parts):
            kk = (t - a - n * el.get("stagger", 0.14)) / 0.28
            sc = ease_out_back(kk) if kk < 1 else 1
            dy = ease_in(k_out) * H * 0.08
            al = 1 - ease_in(k_out)
            w = p.width - 40
            place_sprite(canvas, p, x + w / 2, cy + dy, sc, al if kk > 0 else 0, (1 - min(1, max(kk, 0))) * -10)
            x += w + gap
        return
    spr = sprites[id(el)]
    breathe = 1 + 0.025 * math.sin((t - a) * 7)
    if anim == "pop":
        sc = (ease_out_back(k_in) if k_in < 1 else breathe) * (1 + 0.35 * ease_in(k_out))
        place_sprite(canvas, spr, cx, cy, sc, 1 - ease_in(k_out), (1 - min(1, k_in)) * el.get("rot", -12))
    elif anim in ("slide", "slideR"):
        d = -1 if anim == "slide" else 1
        xin = cx + d * (W * 0.9) * (1 - ease_out_back(k_in, 1.4)) if k_in < 1 else cx
        x = xin - d * W * 1.1 * ease_in(k_out)
        place_sprite(canvas, spr, x, cy, breathe if k_in >= 1 else 1, 1, el.get("tilt", 0))
    elif anim == "drop":
        y = cy - H * 0.5 * (1 - ease_out_back(k_in, 1.6)) if k_in < 1 else cy
        place_sprite(canvas, spr, cx, y + H * 0.6 * ease_in(k_out), breathe if k_in >= 1 else 1, 1, el.get("tilt", 0))


class Steam:
    def __init__(self, el, W, H, seed):
        self.el, self.W, self.H = el, W, H
        r = np.random.default_rng(seed)
        self.lw, self.lh = 135, 240
        self.tex = []
        for cells, amp in ((6, 1.0), (14, 0.5), (30, 0.25)):
            small = Image.fromarray((r.random((cells * 4, cells)) * 255).astype(np.uint8))
            self.tex.append((np.asarray(small.resize((self.lw, self.lh * 4), Image.BICUBIC), dtype=np.float32) / 255, amp))

    def frame(self, t):
        el = self.el
        a, b = el["start"], el["end"]
        if not (a <= t <= b):
            return None
        lt = t - a
        fade = min(1, lt / 0.35, (b - t) / 0.35)
        yy, xx = np.mgrid[0:self.lh, 0:self.lw].astype(np.float32)
        y0, x0 = el["y"] * self.lh, el["x"] * self.lw
        hgt = np.clip((y0 - yy) / self.lh, 0, None)
        sway = (np.sin(lt * 2.1 + hgt * 9) * 0.04 + np.sin(lt * 1.3 + hgt * 4) * 0.03) * self.lw * (hgt * 3)
        width = el.get("w", 0.12) * self.lw * (1 + hgt * 5)
        mask = np.exp(-((xx - x0 - sway) ** 2) / (2 * width ** 2)) * (yy < y0) * np.exp(-hgt * 3.2)
        mask *= np.clip((y0 - yy) / 6, 0, 1)
        n = np.zeros_like(mask)
        for (tex, amp), spd in zip(self.tex, (55, 85, 120)):
            off = int(lt * spd) % (self.lh * 3)
            n += amp * tex[self.lh * 3 - off: self.lh * 4 - off]
        n = np.clip((n / 1.75 - 0.35) * 2.2, 0, 1)
        al = np.clip(n * mask * el.get("strength", 0.6) * fade, 0, 1)
        img = Image.fromarray((al * 255).astype(np.uint8)).resize((self.W, self.H), Image.BICUBIC)
        img = img.filter(ImageFilter.GaussianBlur(14))
        out = Image.new("RGBA", (self.W, self.H), (255, 255, 255, 0))
        out.putalpha(img)
        return out


_STATE = {}


def _init(e):
    W, H = e["width"], e["height"]
    sprites = {}
    for el in e.get("texts", []):
        if el.get("anim") == "words":
            sprites[id(el)] = [sprite(w, el["size"], el.get("color", "#FFFFFF"), el.get("box")) for w in el["text"].split()]
        else:
            sprites[id(el)] = sprite(el["text"], el["size"], el.get("color", "#FFFFFF"), el.get("box"))
    _STATE.update(e=e, sprites=sprites, steams=[Steam(s, W, H, k) for k, s in enumerate(e.get("steam", []))])


def _frame(args):
    n, path = args
    e = _STATE["e"]
    t = n / e["fps"]
    W, H = e["width"], e["height"]
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for st in _STATE["steams"]:
        f = st.frame(t)
        if f is not None:
            canvas.alpha_composite(f)
    for fl in e.get("flashes", []):
        k = (t - fl["at"]) / fl.get("dur", 0.18)
        if 0 <= k <= 1:
            canvas.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(200 * (1 - k) ** 2))))
    for el in e.get("texts", []):
        draw_text(canvas, el, t, _STATE["sprites"])
    canvas.save(path, compress_level=1)


def build_overlay(e, total, odir):
    os.makedirs(odir, exist_ok=True)
    n = int(math.ceil(total * e["fps"]))
    with ProcessPoolExecutor(os.cpu_count(), initializer=_init, initargs=(e,)) as ex:
        list(ex.map(_frame, [(k, os.path.join(odir, f"{k:05d}.png")) for k in range(n)], chunksize=8))


def main():
    edl_path = sys.argv[1]
    e = json.load(open(edl_path))
    e.setdefault("width", 1080), e.setdefault("height", 1920), e.setdefault("fps", 30)
    tmp = os.path.join(os.path.dirname(e["out"]), ".tmp_render")
    os.makedirs(tmp, exist_ok=True)
    only_overlay = "--overlay-only" in sys.argv

    cuts = [os.path.join(tmp, f"cut{i:02d}.mp4") for i in range(len(e["cuts"]))]
    if not only_overlay:
        with ProcessPoolExecutor(3) as ex:
            futs = [ex.submit(render_cut, i, c, e, tmp) for i, c in enumerate(e["cuts"])]
            for f in futs:
                print("ok", f.result(), flush=True)
    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{os.path.abspath(c)}'\n" for c in cuts)
    base = os.path.join(tmp, "base.mp4")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", base])

    total = sum(c["dur"] for c in e["cuts"])
    odir = os.path.join(tmp, "overlay")
    shutil.rmtree(odir, ignore_errors=True)
    build_overlay(e, total, odir)
    print("overlay ok", flush=True)

    cmd = ["ffmpeg", "-y", "-i", base, "-framerate", str(e["fps"]), "-i", os.path.join(odir, "%05d.png")]
    fc = "[0:v][1:v]overlay=format=auto:shortest=1,format=yuv420p[v];[0:a]volume=1.0[a0]"
    amix = "[a0]"
    if e.get("music"):
        cmd += ["-i", e["music"]]
        fc += f";[2:a]aresample=48000,volume={e.get('music_volume', 0.85)}[m]"
        amix += "[m]"
    n_in = amix.count("[")
    fc += f";{amix}amix=inputs={n_in}:normalize=0:duration=first,afade=t=out:st={total - 0.6}:d=0.6," \
          f"loudnorm=I=-14:TP=-1.0:LRA=9[a]"
    run(cmd + ["-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-t", f"{total:.3f}",
               "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-profile:v", "high", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", e["out"]])
    print(e["out"])


if __name__ == "__main__":
    main()
