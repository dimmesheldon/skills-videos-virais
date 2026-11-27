#!/usr/bin/env python3
"""ElevenLabs CLI: narração (tts), efeitos sonoros (sfx), música (music) e listagem de vozes."""
import argparse
from pathlib import Path
import json
import os
import sys
import urllib.error
import urllib.request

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
    path = _find_env()
    if path:
        for line in open(path, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"'))


def key():
    k = os.environ.get("ELEVENLABS_API_KEY")
    if not k:
        sys.exit("ELEVENLABS_API_KEY não definida (adicione no .env do projeto ou em ~/.config/skills-videos/.env).")
    return k


def call(method, path, body=None, accept="audio/mpeg"):
    req = urllib.request.Request(
        API + path,
        method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"xi-api-key": key(), "Content-Type": "application/json", "Accept": accept},
    )
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        sys.exit(f"ElevenLabs {e.code}: {e.read().decode(errors='replace')}")


def save(data, out):
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "wb") as f:
        f.write(data)
    print(out)


def main():
    load_env()
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)

    t = sub.add_parser("tts", help="texto -> narração mp3")
    t.add_argument("text")
    t.add_argument("-o", "--out", required=True)
    t.add_argument("--voice", default=os.environ.get("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM"))
    t.add_argument("--model", default="eleven_multilingual_v2")
    t.add_argument("--stability", type=float, default=0.45)
    t.add_argument("--style", type=float, default=0.35)

    s = sub.add_parser("sfx", help="descrição -> efeito sonoro mp3")
    s.add_argument("prompt")
    s.add_argument("-o", "--out", required=True)
    s.add_argument("--seconds", type=float, default=5)

    m = sub.add_parser("music", help="descrição -> trilha mp3")
    m.add_argument("prompt")
    m.add_argument("-o", "--out", required=True)
    m.add_argument("--seconds", type=float, default=20)

    sub.add_parser("voices", help="lista vozes da conta")

    a = p.parse_args()
    if a.cmd == "tts":
        body = {
            "text": a.text,
            "model_id": a.model,
            "voice_settings": {"stability": a.stability, "similarity_boost": 0.8, "style": a.style},
        }
        save(call("POST", f"/text-to-speech/{a.voice}", body), a.out)
    elif a.cmd == "sfx":
        save(call("POST", "/sound-generation", {"text": a.prompt, "duration_seconds": a.seconds}), a.out)
    elif a.cmd == "music":
        body = {"prompt": a.prompt, "music_length_ms": int(a.seconds * 1000)}
        save(call("POST", "/music", body), a.out)
    elif a.cmd == "voices":
        data = json.loads(call("GET", "/voices", accept="application/json"))
        for v in data.get("voices", []):
            print(f"{v['voice_id']}  {v['name']}  {v.get('labels', {})}")


if __name__ == "__main__":
    main()
