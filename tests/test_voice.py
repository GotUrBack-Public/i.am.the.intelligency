import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from core import app


class Tests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        data = patch.object(app, "DATA", Path(tmp.name))
        data.start()
        self.addCleanup(data.stop)
        self.events = []

    def say(self, text, online=False):
        with patch.object(app.local, "hear", return_value=text):
            return app.turn(b"audio", online, lambda *e: self.events.append(e))

    def test_silence(self):
        self.assertIn("nichts", self.say(""))

    def test_notes(self):
        self.say("Merke dir, mein Hund heißt Luna.")
        with patch.object(app.local, "ask", return_value="Luna") as ask:
            self.say("Wie heißt mein Hund?")
            self.assertIn("Luna", ask.call_args.args[1][-1]["content"])
            self.assertEqual(len(app.store.history(app.DATA)), 2)

    def test_offline(self):
        with patch.object(app.search, "collect") as research:
            self.assertIn("einschalten", self.say("Recherchiere Saturn"))
            research.assert_not_called()

    def test_learn(self):
        with patch.object(app.search, "collect", return_value=[dict(title="Saturn",text="Ringe",url="https://example.org",domain="example.org")]), patch.object(app.local, "ask", return_value="Ringe"):
            self.say("Lerne Saturn", True)
            self.assertTrue(app.store.recall(app.DATA / "knowledge", "Saturn"))

    def test_code(self):
        with patch.object(app.local, "ask", return_value="print(123)"):
            self.say("Programmiere eine Ausgabe")
            self.assertEqual(next((app.DATA / "drafts").glob("*.txt")).read_text(), "print(123)")


class ServerTests(unittest.TestCase):
    def test_request(self):
        import http.client
        import threading
        import json
        with tempfile.TemporaryDirectory() as tmp, patch.object(app, "DATA", Path(tmp)), \
                patch.object(app.local, "hear", return_value="Hallo"), \
                patch.object(app.local, "ask", return_value="Antwort"), \
                patch.object(app.local, "render", return_value="wav"), \
                app.ThreadingHTTPServer(("127.0.0.1",0),app.Handler) as server:
            threading.Thread(target=server.serve_forever,daemon=True).start()
            try:
                def post(path, origin):
                    client = http.client.HTTPConnection(*server.server_address, timeout=4)
                    client.request("POST",path,b"sample",{"Origin":origin,"Host":app.ORIGIN[7:],"Content-Type":"audio/webm"})
                    return client.getresponse()
                self.assertEqual(post("/voice","https://example.org").status,403)
                self.assertEqual(post("/chat",app.ORIGIN).status,403)
                for path in ["/intro","/voice"]:
                    events = [json.loads(line) for line in post(path,app.ORIGIN).read().splitlines()]
                    self.assertEqual(events[-1],["sound","wav"])
                self.assertEqual(len(app.store.history(app.DATA)),2)
            finally:
                server.shutdown()
