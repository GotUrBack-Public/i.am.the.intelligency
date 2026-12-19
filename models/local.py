import json
import io
import re
import os
import subprocess
import time
from functools import lru_cache
from urllib.request import Request, urlopen

HOST = "http://127.0.0.1:11434"
service = None
WHISPER = "base"
CONTEXT = 8192
# Thinking-only models (for example the current qwen3:4b) ignore think=False and
# write their reasoning into the answer. probe() detects that once at start; then
# reasoning goes to Ollama's separate thinking field and is never spoken.
THINK = False


class ToolCalls(list):
    """Tool requests from the model: a list of (name, arguments) plus any text it said."""
    def __init__(self, calls, content=""):
        super().__init__(calls)
        self.content = content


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


def ask(model, messages, tools=None, schema=None):
    """Return the reply text, or ToolCalls when the model asks for tools."""
    payload = dict(model=model, messages=messages, stream=False, think=THINK,
                   keep_alive="10m", options=dict(num_predict=4096 if THINK else 650, num_ctx=CONTEXT,
                                                  repeat_penalty=1.12))
    if tools:
        payload["tools"] = tools
    if schema:
        payload["format"] = schema
    request = Request(HOST + "/api/chat", json.dumps(payload).encode(),
                      {"Content-Type": "application/json"})
    with urlopen(request, timeout=600 if THINK else 240) as result:
        response = json.load(result)
    message = response["message"]
    if response.get("done_reason") == "length" and not message.get("tool_calls"):
        raise RuntimeError("Antwort zu lang")
    calls = []
    for call in message.get("tool_calls") or []:
        function = call.get("function") or {}
        arguments = function.get("arguments") or {}
        if isinstance(arguments, str):
            try:
                arguments = json.loads(arguments)
            except ValueError:
                arguments = {}
        if function.get("name"):
            calls.append((function["name"], arguments if isinstance(arguments, dict) else {}))
    if calls:
        return ToolCalls(calls, (message.get("content") or "").strip())
    answer = re.sub(r"(?s)^.*</think>", "", message.get("content") or "").strip()
    if not answer:
        raise RuntimeError("Leere Antwort")
    return answer


def probe(model):
    """Set THINK when the model keeps reasoning in its answer despite think=False."""
    global THINK
    payload = dict(model=model, stream=False, think=False, keep_alive="10m",
                   messages=[dict(role="user", content="Antworte nur mit dem einen Wort: Bereit")],
                   options=dict(num_predict=80, num_ctx=CONTEXT))
    request = Request(HOST + "/api/chat", json.dumps(payload).encode(), {"Content-Type": "application/json"})
    with urlopen(request, timeout=300) as result:
        response = json.load(result)
    answer = (response.get("message") or {}).get("content") or ""
    THINK = response.get("done_reason") == "length" or len(answer.strip()) > 40 or "bereit" not in answer.lower()
    return THINK


@lru_cache(maxsize=3)
def voice(path):
    from piper import PiperVoice
    return PiperVoice.load(str(path))


def render(text, path, style=None):
    """Synthesize text to base64 WAV. style: dict of Piper SynthesisConfig fields."""
    import base64
    import wave
    from piper import SynthesisConfig
    style = {k: v for k, v in (style or {}).items() if k not in ("model",)}
    model = voice(path)
    speaker = style.pop("speaker", None)
    if speaker is not None:
        ids = model.config.speaker_id_map or {}
        style["speaker_id"] = ids.get(str(speaker), int(speaker) if str(speaker).isdigit() and int(speaker) < model.config.num_speakers else None)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as target:
        model.synthesize_wav(text, target, syn_config=SynthesisConfig(**style))
    return base64.b64encode(buf.getvalue()).decode("ascii")
