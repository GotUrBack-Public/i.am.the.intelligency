"""Load all local stages before opening the microphone UI."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.request import Request, urlopen
from models import local

# Fallback when config.json names no voices.
VOICES = ("de_DE-mls-medium",)


def prepare_voice(folder, name):
    target = folder / (name + ".onnx")
    try:
        local.render("Test.", target)
        return
    except Exception:
        local.voice.cache_clear()
    print("Lade Stimme", name, flush=True)
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        subprocess.run([sys.executable, "-m", "piper.download_voices", name],
                       cwd=temp, check=True)
        candidate = Path(temp) / target.name
        local.render("Test.", candidate)
        local.voice.cache_clear()
        for suffix in (".json", ""):
            os.replace(str(candidate) + suffix, str(target) + suffix)
    local.render("Test.", target)


def warm(model):
    request = Request(local.HOST + "/api/generate", json.dumps({
        "model": model, "prompt": "", "stream": False, "keep_alive": "10m",
        "options": {"num_ctx": local.CONTEXT}
    }).encode(), {"Content-Type": "application/json"})
    with urlopen(request, timeout=180) as response:
        if not json.load(response).get("done"):
            raise RuntimeError("Modell konnte nicht geladen werden")


def prepare(folder, model, voices=VOICES):
    print("Prüfe", model, flush=True)
    env = dict(os.environ, OLLAMA_HOST=local.HOST)
    if subprocess.run(["ollama", "show", model], env=env,
                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode:
        subprocess.run(["ollama", "pull", model], env=env, check=True)
    warm(model)
    if local.probe(model):
        print("Hinweis:", model, "denkt immer vor der Antwort. Das kostet Zeit. Schneller ist zum Beispiel "
              "INTELLIGENCY_MODEL=qwen3:4b-instruct oder qwen3:8b.", flush=True)
    print("Prüfe Whisper und Piper …", flush=True)
    local.recognizer()
    for name in voices:
        prepare_voice(folder, name)
    for name in voices:
        local.voice(folder / (name + ".onnx"))
