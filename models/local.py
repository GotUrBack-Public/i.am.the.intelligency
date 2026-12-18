import json
import io
import os
import subprocess
import time
from functools import lru_cache
from urllib.request import Request, urlopen

HOST = "http://127.0.0.1:11434"
service = None
WHISPER = "base"


def ensure_server():
    global service
    for attempt in range(31):
        try:
            with urlopen(HOST + "/api/tags", timeout=2):
                return
        except OSError:
            if not attempt:
                service = subprocess.Popen(["ollama", "serve"], env=dict(os.environ, OLLAMA_HOST=HOST))
            time.sleep(.5)
    raise RuntimeError("Ollama bitte lokal starten")


@lru_cache(maxsize=1)
def recognizer():
    from faster_whisper import WhisperModel
    try:
        return WhisperModel(WHISPER, device="cpu", compute_type="int8", local_files_only=True)
    except (OSError, ValueError, RuntimeError):
        return WhisperModel(WHISPER, device="cpu", compute_type="int8")


def hear(audio):
    segments, _ = recognizer().transcribe(io.BytesIO(audio), language="de", vad_filter=True)
    return " ".join(s.text.strip() for s in segments).strip()


def ask(model, messages):
    payload = dict(model=model, messages=messages, stream=False, think=False,
                   keep_alive="10m", options=dict(num_predict=650, num_ctx=4096, repeat_penalty=1.12))
    request = Request(HOST + "/api/chat", json.dumps(payload).encode(),
                      {"Content-Type": "application/json"})
    with urlopen(request, timeout=180) as result:
        response = json.load(result)
    if response.get("done_reason") == "length":
        raise RuntimeError("Antwort zu lang")
    answer = response["message"]["content"].strip()
    if not answer:
        raise RuntimeError("Leere Antwort")
    return answer


@lru_cache(maxsize=2)
def voice(path):
    from piper import PiperVoice
    return PiperVoice.load(str(path))


def render(text, path):
    import base64
    import wave
    buf = io.BytesIO()
    with wave.open(buf, "wb") as target:
        voice(path).synthesize_wav(text, target)
    return base64.b64encode(buf.getvalue()).decode("ascii")
