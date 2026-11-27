#!/usr/bin/env python3
"""Gera a narração completa de um vídeo a partir de um roteiro (uma fala por linha).

Provedores:
  elevenlabs  voz premium (precisa ELEVENLABS_API_KEY no .env; voz em ELEVENLABS_VOICE_ID ou --voice)
  edge        voz Thalita (Microsoft neural pt-BR) — padrão aprovado, gratuito (precisa .venv-tts com edge-tts)
  auto        elevenlabs se houver chave, senão edge (padrão)

Arquivo de falas (.txt): uma fala por linha. Opcional: "|0.6" no fim da linha = pausa ANTES da próxima fala (s).
Linhas vazias e linhas começando com # são ignoradas.

Saída (na pasta --out):
  fala01.wav … falaNN.wav   cada fala, sem silêncio nas pontas (48 kHz mono)
  vo_full.wav               todas juntas com as pausas, normalizado em -15 LUFS
  falas.json                início/fim de cada fala no vo_full (use para posicionar as cenas)

Exemplos:
  python3 skills/elevenlabs/scripts/narracao.py roteiro_falas.txt --out clientes/x/projeto/assets/voice
  python3 skills/elevenlabs/scripts/narracao.py falas.txt --out ... --provider elevenlabs --voice <ID> --stability 0.4
  python3 skills/elevenlabs/scripts/narracao.py falas.txt --out ... --provider edge --edge-voice pt-BR-FranciscaNeural
"""
import argparse, json, os, subprocess, sys, urllib.request, urllib.error
from pathlib import Path

import shutil
API = "https://api.elevenlabs.io/v1"


def _find_env():
    """Procura o .env: pasta atual e acima, depois acima do script, depois ~/.config/skills-videos/.env"""
    here = Path.cwd().resolve()
    for d in [here, *here.parents, *Path(__file__).resolve().parents]:
        if (d / ".env").exists():
            return d / ".env"
    g = Path.home() / ".config/skills-videos/.env"
    return g if g.exists() else None


def load_env():
    env = _find_env()
    if env:
        for line in env.read_text().splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1)
                if v.strip():
                    os.environ.setdefault(k.strip(), v.strip())


def dur(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)]))


def tts_elevenlabs(text, out_mp3, a):
    body = {
        "text": text,
        "model_id": a.model,
        "voice_settings": {"stability": a.stability, "similarity_boost": a.similarity, "style": a.style, "use_speaker_boost": True, "speed": a.speed},
    }
    req = urllib.request.Request(f"{API}/text-to-speech/{a.voice}?output_format=mp3_44100_192", data=json.dumps(body).encode(), method="POST",
                                 headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"], "Content-Type": "application/json", "Accept": "audio/mpeg"})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            out_mp3.write_bytes(r.read())
    except urllib.error.HTTPError as e:
        sys.exit(f"ElevenLabs {e.code}: {e.read().decode()[:400]}")


def tts_edge(text, out_mp3, a):
    cands = [os.environ.get("EDGE_TTS", ""), shutil.which("edge-tts") or ""]
    for d in [Path.cwd().resolve(), *Path.cwd().resolve().parents, *Path(__file__).resolve().parents]:
        cands.append(str(d / ".venv-tts/bin/edge-tts"))
    exe = next((c for c in cands if c and Path(c).exists()), None)
    if not exe:
        sys.exit("edge-tts não encontrado. Instale: python3 -m venv .venv-tts && .venv-tts/bin/pip install edge-tts  (ou pipx install edge-tts)")
    subprocess.check_call([str(exe), "--voice", a.edge_voice, f"--rate={a.edge_rate}", "--text", text, "--write-media", str(out_mp3)],
                          stderr=subprocess.DEVNULL)


def main():
    load_env()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("falas")
    p.add_argument("--out", required=True)
    p.add_argument("--provider", choices=["auto", "elevenlabs", "edge"], default="auto")
    p.add_argument("--gap", type=float, default=0.45, help="pausa padrão entre falas (s)")
    p.add_argument("--lead", type=float, default=0.05, help="silêncio antes da 1ª fala (s)")
    p.add_argument("--tail", type=float, default=1.6, help="silêncio depois da última fala (s)")
    p.add_argument("--lufs", type=float, default=-15)
    # ElevenLabs
    p.add_argument("--voice", default=os.environ.get("ELEVENLABS_VOICE_ID", ""))
    p.add_argument("--model", default=os.environ.get("ELEVENLABS_MODEL", "eleven_multilingual_v2"))
    p.add_argument("--stability", type=float, default=0.45)
    p.add_argument("--similarity", type=float, default=0.8)
    p.add_argument("--style", type=float, default=0.3)
    p.add_argument("--speed", type=float, default=1.05)
    # Edge (Thalita)
    p.add_argument("--edge-voice", default="pt-BR-ThalitaMultilingualNeural")
    p.add_argument("--edge-rate", default="+10%")
    a = p.parse_args()

    prov = a.provider
    if prov == "auto":
        prov = "elevenlabs" if os.environ.get("ELEVENLABS_API_KEY") and a.voice else "edge"
    if prov == "elevenlabs" and not (os.environ.get("ELEVENLABS_API_KEY") and a.voice):
        sys.exit("Para ElevenLabs defina ELEVENLABS_API_KEY e ELEVENLABS_VOICE_ID no .env (ou passe --voice).")
    print(f"provedor: {prov}" + (f" · voz {a.voice} · {a.model}" if prov == "elevenlabs" else f" · {a.edge_voice} {a.edge_rate}"))

    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    falas = []
    for raw in Path(a.falas).read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        gap = a.gap
        if "|" in line:
            line, g = line.rsplit("|", 1); line = line.strip(); gap = float(g)
        falas.append((line, gap))

    trim = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
    t = a.lead; info = []; inputs = []; filt = []
    for i, (txt, gap) in enumerate(falas, 1):
        mp3 = out / f"fala{i:02d}.mp3"; wav = out / f"fala{i:02d}.wav"
        (tts_elevenlabs if prov == "elevenlabs" else tts_edge)(txt, mp3, a)
        subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", str(mp3), "-af", trim, "-ar", "48000", "-ac", "1", str(wav)])
        mp3.unlink()
        d = dur(wav)
        info.append({"fala": i, "texto": txt, "inicio": round(t, 3), "fim": round(t + d, 3), "duracao": round(d, 3)})
        inputs += ["-i", str(wav)]; filt.append(f"[{i - 1}]adelay={int(t * 1000)}:all=1[a{i}]")
        print(f"  {i:02d}  {t:6.2f}–{t + d:6.2f}s  {txt[:70]}")
        t += d + gap
    total = round(info[-1]["fim"] + a.tail, 2)
    filt.append("".join(f"[a{i}]" for i in range(1, len(falas) + 1)) +
                f"amix=inputs={len(falas)}:normalize=0,apad=whole_dur={total},atrim=0:{total},loudnorm=I={a.lufs}:TP=-1.5:LRA=9[o]")
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(filt), "-map", "[o]", "-ar", "48000", "-ac", "1", str(out / "vo_full.wav")])
    json.dump({"provedor": prov, "total": total, "falas": info}, open(out / "falas.json", "w"), ensure_ascii=False, indent=1)
    print(f"vo_full.wav: {total}s  ·  tempos em falas.json")


if __name__ == "__main__":
    main()
