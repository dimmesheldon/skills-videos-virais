#!/usr/bin/env python3
"""Trilha "C-pop moderno" sintetizada (pentatônica, pluck tipo guzheng, gongo, batida trap).
Fallback para quando não há ElevenLabs. Uso: synth_music.py out.wav [--seconds 20] [--bpm 120] [--cta 16]"""
import argparse
import wave

import numpy as np

SR = 44100
rng = np.random.default_rng(7)


def t_(d):
    return np.arange(int(d * SR)) / SR


def note_hz(semi):
    return 293.66 * 2 ** (semi / 12)  # 0 = D4


PENTA = [0, 2, 4, 7, 9]  # D E F# A B


def penta(degree, octave=0):
    o, i = divmod(degree, 5)
    return note_hz(PENTA[i] + 12 * (o + octave))


def guzheng(f, d=1.2, vel=1.0):
    t = t_(d)
    bend = 1 + 0.012 * np.exp(-t * 30)  # ataque com leve queda de afinação
    vib = 1 + 0.003 * np.sin(2 * np.pi * 5.5 * t) * np.clip(t * 3, 0, 1)
    ph = 2 * np.pi * np.cumsum(f * bend * vib) / SR
    y = sum((0.9 ** k) / k * np.sin(k * ph) * np.exp(-t * (2.5 + 1.8 * k)) for k in range(1, 9))
    y += 0.15 * rng.standard_normal(len(t)) * np.exp(-t * 120)
    return vel * y * 0.35


def gong(d=4.0, vel=1.0):
    t = t_(d)
    y = sum(a * np.sin(2 * np.pi * f * t + rng.random() * 6) * np.exp(-t * dc)
            for f, a, dc in [(110, 1, 0.8), (167, .7, 1.0), (231, .6, 1.3), (298, .5, 1.6), (412, .4, 2.0), (523, .3, 2.6), (691, .2, 3.2)])
    swell = np.clip(t * 8, 0, 1)
    return vel * 0.25 * y * swell


def kick(vel=1.0):
    t = t_(0.45)
    f = 45 + 110 * np.exp(-t * 35)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)
    return vel * np.tanh(2.2 * y) * 0.9


def clap(vel=1.0):
    t = t_(0.3)
    n = rng.standard_normal(len(t))
    env = np.exp(-t * 25) + 0.6 * np.exp(-((t - 0.012) % 0.011) * 400) * (t < 0.035)
    n = np.diff(n, prepend=0)  # brilho
    return vel * 0.28 * n * env


def hat(vel=1.0, d=0.06):
    t = t_(d)
    n = np.diff(rng.standard_normal(len(t)), n=2, prepend=[0, 0])
    return vel * 0.06 * n * np.exp(-t * 70)


def bass808(f, d):
    t = t_(d)
    y = np.sin(2 * np.pi * f * t) * np.minimum(1, np.exp(-(t - d + 0.08) * 30))
    return 0.5 * np.tanh(1.6 * y) * np.clip(t * 200, 0, 1)


def pad(freqs, d):
    t = t_(d)
    y = sum(np.sin(2 * np.pi * f * dt * t + rng.random() * 6) for f in freqs for dt in (0.997, 1.003))
    env = np.clip(t / 0.4, 0, 1) * np.clip((d - t) / 0.4, 0, 1)
    return 0.04 * y * env


def riser(d):
    t = t_(d)
    n = rng.standard_normal(len(t))
    k = np.exp(np.linspace(-4, 0, len(t)))
    return 0.12 * np.convolve(n, np.ones(8) / 8, "same") * k


def reverb(x, decay=1.6, mix=0.25):
    ir = rng.standard_normal(int(decay * SR)) * np.exp(-np.linspace(0, 7, int(decay * SR)))
    ir /= np.sqrt((ir ** 2).sum())
    n = len(x) + len(ir)
    wet = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ir, n), n)[: len(x)]
    return (1 - mix) * x + mix * wet


def place(buf, s, at):
    i = int(at * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(s))
    buf[i:j] += s[: j - i]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out")
    p.add_argument("--seconds", type=float, default=20)
    p.add_argument("--bpm", type=float, default=120)
    p.add_argument("--cta", type=float, default=16, help="segundo do impacto do CTA")
    a = p.parse_args()

    L = int(a.seconds * SR) + SR
    drums, bass, lead, pads, fx = (np.zeros(L) for _ in range(5))
    b = 60 / a.bpm
    drop = 4 * b
    roots = [-10, -15, -7, -5]  # D3? -> B, G, A (I-vi-IV-V)
    chords = [[0, 4, 7], [-3, 2, 6], [-7, -3, 0], [-5, -1, 2]]

    place(fx, gong(5, 1.0), 0)
    for i in range(16):  # arpejo de abertura
        place(lead, guzheng(penta(i % 10 + 2), 0.9, 0.5 + 0.5 * i / 16), i * b / 4)
    place(fx, riser(drop), 0)

    melody = [7, 9, 10, 9, 7, 5, 7, None, 5, 7, 9, 12, 10, 9, 7, None]
    t = drop
    bar = 0
    while t < a.seconds:
        r = roots[bar % 4]
        place(pads, pad([note_hz(c) for c in chords[bar % 4]], 4 * b), t)
        place(bass, bass808(note_hz(r - 12), 1.5 * b), t)
        place(bass, bass808(note_hz(r - 12), 1.2 * b), t + 2.5 * b)
        for k, at in enumerate([0, 1.5, 2.5]):
            place(drums, kick(1.0 if k == 0 else 0.8), t + at * b)
        for at in (1, 3):
            place(drums, clap(), t + at * b)
        for s in range(8):
            place(drums, hat(0.9 if s % 2 == 0 else 0.6), t + s * b / 2)
        if bar % 2 == 1:
            for s in range(6):
                place(drums, hat(0.5, 0.03), t + 3 * b + s * b / 6)
        for s, deg in enumerate(melody):
            if deg is not None and (bar % 2 == 0 or s < 8):
                place(lead, guzheng(penta(deg - 5, 0), 1.0, 0.8), t + s * b / 4 + (0 if bar % 2 == 0 else 2 * b))
        t += 4 * b
        bar += 1

    place(fx, gong(4, 1.2), a.cta)
    place(drums, kick(1.2), a.cta)

    # ducking estilo sidechain a partir das batidas do kick
    duck = np.ones(L)
    t = drop
    while t < a.seconds:
        for at in (0, 1.5, 2.5):
            i = int((t + at * b) * SR)
            n = min(int(0.25 * SR), L - i)
            if n > 0:
                duck[i:i + n] = np.minimum(duck[i:i + n], 1 - 0.55 * np.exp(-np.arange(n) / SR * 14))
        t += 4 * b

    mixL = drums + bass * duck + reverb(lead, 1.8, 0.3) * 0.9 + reverb(pads, 2.5, 0.5) * duck + reverb(fx, 2.5, 0.35)
    mixR = drums + bass * duck + reverb(np.roll(lead, 300), 1.8, 0.35) * 0.9 + reverb(pads, 2.5, 0.5) * duck + reverb(fx, 2.5, 0.35)
    st = np.stack([mixL, mixR], 1)[: int(a.seconds * SR)]
    fade = int(0.8 * SR)
    st[-fade:] *= np.linspace(1, 0, fade)[:, None]
    st = np.tanh(1.3 * st / (np.abs(st).max() + 1e-9)) * 0.89
    with wave.open(a.out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((st * 32767).astype("<i2").tobytes())
    print(a.out)


if __name__ == "__main__":
    main()
