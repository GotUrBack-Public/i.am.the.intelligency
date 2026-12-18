# The Intelligency · Voice 0.2

Sprachprototyp für Linux und macOS mit Bash, Python 3.11 oder 3.12 inklusive venv, Git, [Ollama](https://ollama.com) und aktuellem Browser mit Mikrofon. Mehrere GB freier Speicher und Internet beim Einrichten erforderlich.

```bash
git clone https://github.com/GotUrBack-Public/i.am.the.intelligency.git
cd i.am.the.intelligency
bash install.sh && bash start.sh
```

Später genügt im Projektordner `bash start.sh`. Falls sich der Browser nicht öffnet, http://127.0.0.1:8765 aufrufen. Beenden mit Strg+C im Terminal.

## Erste Aufnahme

„Stimme aktivieren“ spielt die Begrüßung. „Sprechen“ anklicken, Mikrofon erlauben, sprechen und „Aufnahme beenden“ drücken. Die Aufnahme endet spätestens nach 45 Sekunden. Antworten kommen über die Lautsprecher. Die Punkte lassen sich durch Ziehen drehen. Die fünf Bereiche zeigen Verarbeitungsschritte, mehrere verwenden dasselbe Modell. Die Zweige sind symbolisch, aktive Dateinamen erscheinen unten rechts.

- „Merke dir, mein Hund heißt Luna.“ Danach „Wie heißt mein Hund?“
- „Recherchiere Saturn.“ Mit aktiviertem Wikipedia-Schalter wird das gesprochene Thema an die deutsche Wikipedia geschickt. Der Schalter gilt bis zum Ausschalten oder Neuladen.
- „Lerne Saturn.“ Speichert zusätzlich die Zusammenfassung mit Quellenlink als ungeprüfte JSON-Datei.
- „Programmiere eine Funktion für den Mittelwert.“ Schreibt einen Entwurf nach data/drafts. Vor Nutzung prüfen.

Diese Befehle müssen am Anfang stehen. Andere Fragen gehen mit lokalem Kontext an Qwen. Keine E-Mail-Verbindung, Hintergrundrecherche, Erweiterungsausführung oder Gewichtsänderung.

## Lokale Daten

Gesprächspaare in data/memory.db, Notizen in data/knowledge, Entwürfe in data/drafts. Alle sind unverschlüsselt. Die App legt keine Aufnahmedateien an. Vor der Weitergabe persönliche Daten entfernen. Modellgewichte und Stimmen werden separat heruntergeladen und unterliegen ihren jeweiligen Lizenzen.

## Test

`python3 -m unittest discover -s tests` prüft Ablauf und HTTP mit simulierten Modellen. Zum echten Audiotest die erste Aufnahme oben verwenden. Falls Piper ausfällt, versucht der Browser eine lokale Systemstimme.
