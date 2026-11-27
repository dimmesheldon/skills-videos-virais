#!/usr/bin/env python3
"""OpenAI CLI: roteiros/copies (text), transcrição (transcribe), análise de quadros (vision) e imagens (image)."""
import argparse
from pathlib import Path
import base64
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.request
import uuid

API = "https://api.openai.com/v1"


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
    k = os.environ.get("OPENAI_API_KEY")
    if not k:
        sys.exit("OPENAI_API_KEY não definida (adicione no .env do projeto ou em ~/.config/skills-videos/.env).")
    return k


def post(path, body=None, data=None, content_type="application/json"):
    req = urllib.request.Request(
        API + path,
        method="POST",
        data=data if data is not None else json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {key()}", "Content-Type": content_type},
    )
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        sys.exit(f"OpenAI {e.code}: {e.read().decode(errors='replace')}")


def chat(model, system, content):
    out = post("/chat/completions", {
        "model": model,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": content}],
    })
    return out["choices"][0]["message"]["content"]


def main():
    load_env()
    model = os.environ.get("OPENAI_MODEL", "gpt-4.1")
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)

    t = sub.add_parser("text", help="gera roteiro, copy, legendas, hooks")
    t.add_argument("prompt")
    t.add_argument("--system", default="Você é roteirista de vídeos virais e criativos de tráfego pago em PT-BR. Seja direto, use ganchos fortes nos 2 primeiros segundos.")

    v = sub.add_parser("vision", help="analisa imagens (quadros de vídeo)")
    v.add_argument("prompt")
    v.add_argument("images", nargs="+")

    tr = sub.add_parser("transcribe", help="áudio/vídeo -> texto ou srt")
    tr.add_argument("file")
    tr.add_argument("--format", default="srt", choices=["text", "srt", "vtt", "json"])

    im = sub.add_parser("image", help="gera imagem (thumb, capa)")
    im.add_argument("prompt")
    im.add_argument("-o", "--out", required=True)
    im.add_argument("--size", default="1024x1536")

    a = p.parse_args()
    if a.cmd == "text":
        print(chat(model, a.system, a.prompt))
    elif a.cmd == "vision":
        parts = [{"type": "text", "text": a.prompt}]
        for img in a.images:
            mime = mimetypes.guess_type(img)[0] or "image/jpeg"
            b64 = base64.b64encode(open(img, "rb").read()).decode()
            parts.append({"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}})
        print(chat(model, "Você é diretor de fotografia e editor de vídeos para redes sociais.", parts))
    elif a.cmd == "transcribe":
        boundary = uuid.uuid4().hex
        fields = {"model": "whisper-1", "response_format": a.format, "language": "pt"}
        body = b""
        for k, val in fields.items():
            body += f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{val}\r\n'.encode()
        body += (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{os.path.basename(a.file)}"\r\n'
                 f"Content-Type: application/octet-stream\r\n\r\n").encode() + open(a.file, "rb").read() + f"\r\n--{boundary}--\r\n".encode()
        req = urllib.request.Request(API + "/audio/transcriptions", data=body, method="POST", headers={
            "Authorization": f"Bearer {key()}", "Content-Type": f"multipart/form-data; boundary={boundary}"})
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                print(r.read().decode())
        except urllib.error.HTTPError as e:
            sys.exit(f"OpenAI {e.code}: {e.read().decode(errors='replace')}")
    elif a.cmd == "image":
        out = post("/images/generations", {"model": "gpt-image-1", "prompt": a.prompt, "size": a.size})
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        with open(a.out, "wb") as f:
            f.write(base64.b64decode(out["data"][0]["b64_json"]))
        print(a.out)


if __name__ == "__main__":
    main()
