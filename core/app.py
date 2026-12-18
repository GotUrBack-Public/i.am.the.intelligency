import json, os, sqlite3, urllib.request
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "config.json").read_text())
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)
def db():
    c = sqlite3.connect(DATA / "memory.db")
    c.execute("CREATE TABLE IF NOT EXISTS messages (role TEXT, content TEXT)")
    return c
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/":
            self.send_error(404); return
        body = (ROOT / "interface/index.html").read_bytes()
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(body)
    def do_POST(self):
        if self.path != "/chat" or self.headers.get("Origin") != "http://127.0.0.1:8765":
            self.send_error(403); return
        try:
            n = int(self.headers.get("Content-Length", "0"))
            if not 0 < n <= 65536: raise ValueError("Invalid request size")
            prompt = json.loads(self.rfile.read(n))["message"]
            if not isinstance(prompt, str): raise ValueError("Invalid message")
            with db() as c:
                history = list(reversed(c.execute("SELECT role,content FROM messages ORDER BY rowid DESC LIMIT 20").fetchall()))
                messages = [{"role":"system","content":"You are The Intelligency, a local assistant. Be accurate and acknowledge uncertainty."}] + [{"role":r,"content":t} for r,t in history] + [{"role":"user","content":prompt}]
                req = urllib.request.Request("http://127.0.0.1:11434/api/chat", data=json.dumps({"model":os.getenv("INTELLIGENCY_MODEL",CONFIG["model"]),"messages":messages,"stream":False}).encode(), headers={"Content-Type":"application/json"})
                with urllib.request.urlopen(req, timeout=180) as response:
                    answer = json.load(response)["message"]["content"]
                c.executemany("INSERT INTO messages VALUES (?,?)",[("user",prompt),("assistant",answer)])
            body = json.dumps({"answer":answer}).encode()
            self.send_response(200); self.send_header("Content-Type","application/json"); self.end_headers(); self.wfile.write(body)
        except Exception:
            self.send_error(502,"Local model unavailable or invalid request")
if __name__ == "__main__":
    print("I am the Intelligency. Open http://127.0.0.1:8765", flush=True)
    ThreadingHTTPServer(("127.0.0.1",8765),Handler).serve_forever()
