# The Intelligency · Voice 0.3

Sprachprototyp für Linux und macOS mit Bash, Python 3.11 oder 3.12 inklusive venv, Git, [Ollama](https://ollama.com) und aktuellem Browser mit Mikrofon. Mehrere GB freier Speicher und Internet beim Einrichten erforderlich.

```bash
git clone https://github.com/GotUrBack-Public/i.am.the.intelligency.git
cd i.am.the.intelligency
bash start.sh
```

Später genügt im Projektordner `bash start.sh`. Falls sich der Browser nicht öffnet, http://127.0.0.1:8765 aufrufen. Beenden mit Strg+C im Terminal.

## Erste Aufnahme

„Stimme aktivieren“ spielt die Begrüßung. „Sprechen“ anklicken, Mikrofon erlauben, sprechen und „Aufnahme beenden“ drücken. Die Aufnahme endet spätestens nach 45 Sekunden. Antworten kommen über die Lautsprecher. Die Punkte lassen sich durch Ziehen drehen. Die fünf Bereiche zeigen Verarbeitungsschritte, mehrere verwenden dasselbe Modell. Die Zweige sind symbolisch, aktive Dateinamen erscheinen unten rechts.

- „Merke dir, mein Hund heißt Luna.“ Danach „Wie heißt mein Hund?“
- „Recherchiere Saturn.“ Mit aktivierter Websuche geht das erkannte Suchthema an DuckDuckGo, Bing und die deutsche Wikipedia. Die Antwort nutzt Suchauszüge und einen möglichen Wikipedia-Eintrag. Quellenlinks erscheinen unter der Begrüßung. Treffer können unvollständig oder falsch sein. Der Schalter gilt bis zum Ausschalten oder Neuladen.
- „Lerne Saturn.“ Speichert zusätzlich die Zusammenfassung mit Quellenlinks als ungeprüfte JSON-Datei.
- „Programmiere eine Funktion für den Mittelwert.“ Schreibt einen Entwurf nach data/drafts. Vor Nutzung prüfen.

Diese Befehle müssen am Anfang stehen. Andere Fragen gehen mit lokalem Kontext an Qwen. Keine E-Mail-Verbindung, Hintergrundrecherche, Erweiterungsausführung oder Gewichtsänderung.

## Lokale Daten

Gesprächspaare in data/memory.db, Notizen in data/knowledge, Entwürfe in data/drafts. Alle sind unverschlüsselt. Die App legt keine Aufnahmedateien an. Vor der Weitergabe persönliche Daten entfernen. Modellgewichte und Stimmen werden separat heruntergeladen und unterliegen ihren jeweiligen Lizenzen.

## Test

`python3 -m unittest discover -s tests` prüft Ablauf und HTTP mit simulierten Modellen. Zum echten Audiotest die erste Aufnahme oben verwenden. Falls Piper ausfällt, versucht der Browser eine lokale Systemstimme.

## Start und Modellprüfung

Bei einer vorhandenen Kopie im Projektordner zuerst `git pull --ff-only`, dann `bash start.sh`. Der erste Start richtet eine virtuelle Umgebung ein und lädt automatisch Qwen3 1.7B, Whisper base und zwei Piper-Stimmen. Bei weiteren Starts prüft das Programm die Verfügbarkeit und lädt die Modelle zur Probe. Qwen nutzt ein Kontextfenster von 4096 Tokens und kann nach zehn Minuten Leerlauf entladen werden. Die verfügbare Hardware bestimmt, ob alle Modelle gleichzeitig in den Speicher passen. Bei Ladefehlern die Terminalausgabe prüfen. Eine frühere 8B-Installation bleibt erhalten.

Im Menü „Stimme“ vor der Begrüßung „Tief“, „Sehr tief“ oder „Natürlich“ wählen. Tiefere Einstellungen verlangsamen auch die Wiedergabe. Die lokale Browser-Ersatzstimme kann anders klingen.

Für Vorabinstallation ohne Oberfläche `bash install.sh` verwenden. Für ein anderes Qwen-Modell zum Beispiel `INTELLIGENCY_MODEL=qwen3:4b bash start.sh` aufrufen.
