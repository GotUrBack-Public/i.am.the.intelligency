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

    def test_profile_correction_and_job(self):
        self.say("Ich heiße Alex.")
        self.say("Nein, ich heiße nicht Alex, sondern Kim.")
        with patch.object(app.local, "ask", return_value="Was reparierst du?"):
            self.say("Ich bin Mechaniker.")
        self.assertIn("Kim", self.say("Wer bin ich?"))

    def test_reset_preserves_notes_and_profile(self):
        self.say("Ich heiße Kim.")
        self.say("Merke dir, mein Hund heißt Luna.")
        app.store.history(app.DATA, ("Vorige Frage", "Vorige Antwort"))
        with patch.object(app.local, "ask", return_value="Luna.") as ask:
            self.say("Neues Thema. Wie heißt mein Hund?")
            messages = ask.call_args.args[1]
            self.assertEqual(len(messages), 2)
            self.assertIn("Luna", messages[-1]["content"])
        self.assertIn("Kim",self.say("Wie heiße ich?"))
        self.say("Neues Gespräch.")
        self.assertEqual(app.store.history(app.DATA), [])

    def test_retry_keeps_referent(self):
        app.store.history(app.DATA, ("Erkläre die Gezeiten.", "Der Mond zieht Wasser an."))
        with patch.object(app.local, "ask", side_effect=["Der Mond zieht Wasser an.", "Wegen seiner Schwerkraft."]) as ask:
            self.assertIn("Schwerkraft", self.say("Warum?"))
            self.assertIn("Gezeiten",ask.call_args.args[1][-3]["content"])
            self.assertIn("Schwerkraft",self.say("Sag das nochmal."))
            self.assertEqual(ask.call_count,2)

    def test_no_context(self):
        self.assertIn("Thema", self.say("Warum?"))

    def test_internal_loop(self):
        with patch.object(app.local, "ask", side_effect=["Hallo! Hallo! Hallo!", "Guten Morgen."]):
            self.assertEqual(self.say("Hallo."), "Guten Morgen.")

    def test_unrelated_memory(self):
        self.say("Merke dir, mein Hund heißt Luna.")
        with patch.object(app.local, "ask", return_value="Das weiß ich nicht.") as ask:
            self.say("Wie heißt mein Fahrrad?")
            self.assertNotIn("Luna", str(ask.call_args.args[1]))
