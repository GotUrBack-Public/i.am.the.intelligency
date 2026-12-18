import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
from core import app


class Conversation(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        data = patch.object(app, "DATA", Path(tmp.name))
        data.start()
        self.addCleanup(data.stop)

    def say(self, text):
        with patch.object(app.local, "hear", return_value=text):
            return app.turn(b'audio', False, lambda *_:None)

    def test_identity(self):
        self.assertIn('noch nicht', self.say("Wer bin ich?"))
        self.say("Ich bin Damian, dein Vater und du bist Intelligency.")
        self.assertIn("Damian", self.say("Wer bin ich?"))
        self.assertNotIn("Damian", self.say("Wer bist du?"))
        with patch.object(app.local,'ask',side_effect=["Ich bin Damian, dein Vater.", "Dumm bedeutet unklug."]) as ask:
            self.assertEqual(self.say("Was bedeutet dumm?"), "Dumm bedeutet unklug.")
            self.assertEqual(ask.call_count,2)
            self.assertEqual(ask.call_args.args[1][-1]["content"],"Was bedeutet dumm?")
        self.say("Ich heiße Alex.")
        self.assertIn("Alex",self.say("Wie heiße ich?"))
        self.say("Vergiss meinen Namen.")
        self.assertIn("noch nicht", self.say("Wer bin ich?"))

    def test_loop(self):
        for _ in range(3):
            app.store.history(app.DATA,("Kennst du mich?","Ich weiß, wer du bist."))
        with patch.object(app.local,'ask',return_value="Ich weiß, wer du bist.") as ask:
            self.assertIn("Wiederholung", self.say("Warum ist der Himmel blau?"))
            self.assertEqual(ask.call_count,2)
            self.assertEqual(len(ask.call_args_list[0].args[1]),2)
            self.assertEqual(len(app.store.history(app.DATA)),6)

    def test_followup(self):
        with patch.object(app.local,'ask',side_effect=["Paris.","In Frankreich."]) as ask:
            self.say("Was ist die Hauptstadt von Frankreich?")
            self.say("Wo liegt das?")
            self.assertEqual(ask.call_args.args[1][-2]["content"],"Paris.")
