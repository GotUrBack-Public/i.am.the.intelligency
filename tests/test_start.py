import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, Mock
from models import setup
from learning import search


class SetupTests(unittest.TestCase):
    def test_check_and_pull(self):
        for missing in (False, True):
            with patch.object(setup.subprocess, "run", return_value=Mock(returncode=int(missing))) as run, \
                    patch.object(setup, "warm") as warm, patch.object(setup.local, "probe", return_value=False), patch.object(setup.local, "recognizer") as whisper, \
                    patch.object(setup.local, "voice"), patch.object(setup, "prepare_voice") as voices:
                setup.prepare(Path("."), "qwen3:1.7b")
                self.assertEqual([x.args[0][1] for x in run.call_args_list], ["show","pull"] if missing else ["show"])
                warm.assert_called_once()
                whisper.assert_called_once()
                self.assertEqual(voices.call_count, 1)

    def test_voice_repair(self):
        def download(cmd, cwd, check):
            for suffix in (".onnx", ".onnx.json"):
                (Path(cwd) / (cmd[-1]+suffix)).write_bytes(b"model")
        with tempfile.TemporaryDirectory() as tmp, patch.object(setup.subprocess, "run", side_effect=download) as run, \
                patch.object(setup.local, "render", side_effect=lambda text, path: path.read_bytes()):
            setup.prepare_voice(Path(tmp), "de")
            setup.prepare_voice(Path(tmp), "de")
            run.assert_called_once()
            self.assertTrue((Path(tmp) / "de.onnx.json").exists())


class SearchTests(unittest.TestCase):
    def test_partial(self):
        def provider(topic, backend):
            if backend == "bing":
                raise TimeoutError()
            return [("A","Saturn X","https://example.org"),("B","Saturn Y","https://www.example.org/x"),
                    ("C","Saturn Z","javascript:bad"),("Waffle","Wortspiel","https://waffle.example"),
                    ("D","Saturns Ringe","https://example.net")]
        with patch.object(search, "web", side_effect=provider), patch.object(search, "encyclopedia", side_effect=OSError), \
                patch.object(search, "news_rows", side_effect=OSError):
            rows = search.collect("Saturn", Mock())
            self.assertEqual([x["domain"] for x in rows], ["example.org","example.net"])

    def test_no_results(self):
        with patch.object(search, "web", side_effect=TimeoutError), patch.object(search, "encyclopedia", side_effect=OSError), \
                patch.object(search, "news_rows", side_effect=OSError):
            self.assertEqual(search.collect("Saturn", Mock()), [])
