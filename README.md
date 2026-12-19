# The Intelligence · Voice 0.9

## Windows

[Windows-Starter herunterladen](https://raw.githubusercontent.com/GotUrBack-Public/i.am.the.intelligency/main/start.cmd) und starten. Alternativ einmal in PowerShell ausführen.

```powershell
curl.exe -fL https://raw.githubusercontent.com/GotUrBack-Public/i.am.the.intelligency/main/start.cmd -o "$HOME\Intelligency.cmd"; if ($LASTEXITCODE -eq 0) { & "$HOME\Intelligency.cmd" }
```

Der Starter richtet Voice 0.9 im separaten Ordner i.am.the.intelligency-0.9 ein, lässt die vorherige Installation unverändert und installiert fehlendes Python 3.12 und Ollama über WinGet. Windows kann eine Bestätigung verlangen. Für den ersten Start Internet und mehrere GB Speicher einplanen. Den Starter behalten, die Desktop-Verknüpfung verweist darauf. Falls WinGet fehlt, den App-Installer im Microsoft Store aktualisieren. Der Windows-Ablauf ist noch nicht auf einem Windows-PC getestet.

## Linux und macOS

Sprachprototyp für Linux und macOS mit Bash, Python 3.11 oder 3.12 inklusive venv, Git, [Ollama](https://ollama.com) und aktuellem Browser mit Mikrofon. Mehrere GB freier Speicher und Internet beim Einrichten erforderlich.

```bash
git clone https://github.com/GotUrBack-Public/i.am.the.intelligency.git
cd i.am.the.intelligency
bash start.sh
```

Später genügt im Projektordner `bash start.sh`. Falls sich der Browser nicht öffnet, http://127.0.0.1:8765 aufrufen. Beenden mit Strg+C im Terminal.

## Erste Aufnahme

„Stimme aktivieren“ spielt die Begrüßung. „Sprechen“ anklicken, Mikrofon erlauben, sprechen und „Aufnahme beenden“ drücken. Die Aufnahme endet spätestens nach 45 Sekunden. Antworten kommen über die Lautsprecher. Die fünf Gehirne stehen für Sprache, Planung, Gedächtnis, Recherche und Code. Sie zeigen Funktionen der App. Planung und Code verwenden dieselbe Qwen-Instanz. Ziehen dreht die Gehirne, das Mausrad vergrößert sie und ein Doppelklick setzt die Ansicht zurück.

Die Äste zeigen Mikrofon, Whisper, Piper, Audioausgabe, Suchanbieter, Modell, Datenbank und Dateien. Beim Aktivieren der Stimme und bei jeder neuen Aufnahme lädt die Ansicht die letzten drei von der App erzeugten Notizen und Codeentwürfe pro Ordner. Ein Zugriff holt auch ältere Treffer nach vorn. Die Datenbank hat einen eigenen Ast. Dateiinhalte werden für die Ansicht nicht übertragen. Der vollständige Dateiname erscheint beim Überfahren des Endpunktes.

Das ruhige Pulsieren ist dekorativ. Helle Impulse folgen den Ereignissen der App und klingen 1,7 Sekunden nach. Rote Endpunkte markieren fehlgeschlagene Suchanfragen. Bei reduzierter Bewegung im Betriebssystem bleiben die Hervorhebungen ohne wandernde Blitze sichtbar.

- „Merke dir, mein Hund heißt Luna.“ Danach „Wie heißt mein Hund?“
- „Recherchiere Saturn.“ Mit aktivierter Websuche geht das erkannte Suchthema an DuckDuckGo, Bing und die deutsche Wikipedia. Die Antwort nutzt Suchauszüge und einen möglichen Wikipedia-Eintrag. Quellenlinks erscheinen unter der Begrüßung. Treffer können unvollständig oder falsch sein. Der Schalter gilt bis zum Ausschalten oder Neuladen.
- „Lerne Saturn.“ Speichert zusätzlich die Zusammenfassung mit Quellenlinks als ungeprüfte JSON-Datei.
- „Programmiere eine Funktion für den Mittelwert.“ Schreibt einen Entwurf nach data/drafts. Vor Nutzung prüfen.

Diese Befehle müssen am Anfang stehen. Andere Fragen gehen mit lokalem Kontext und Werkzeugen an Qwen, siehe „Werkzeuge ab 0.9“. Keine E-Mail-Verbindung, Hintergrundrecherche, Codeausführung oder Gewichtsänderung.

## Lokale Daten

Gesprächspaare in data/memory.db, Notizen in data/knowledge, Skills in data/skills, Entwürfe in data/drafts. Alle sind unverschlüsselt. Die App legt keine Aufnahmedateien an. Vor der Weitergabe persönliche Daten entfernen. Modellgewichte und Stimmen werden separat heruntergeladen und unterliegen ihren jeweiligen Lizenzen.

## Test

`python3 -m unittest discover -s tests` prüft Ablauf und HTTP mit simulierten Modellen. Zum echten Audiotest die erste Aufnahme oben verwenden. Falls Piper ausfällt, versucht der Browser eine lokale Systemstimme.

## Start und Modellprüfung

Bei einer vorhandenen Kopie im Projektordner zuerst `git pull --ff-only`, dann `bash start.sh`. Der erste Start richtet eine virtuelle Umgebung ein und lädt automatisch Qwen3 8B (Windows-Starter unter 16 GB RAM oder bei unbekannter RAM-Größe standardmäßig 4B), Whisper base und zwei Piper-Stimmen. Bei weiteren Starts prüft das Programm die Verfügbarkeit und lädt die Modelle zur Probe. Qwen nutzt ein Kontextfenster von 8192 Tokens und kann nach zehn Minuten Leerlauf entladen werden. Die verfügbare Hardware bestimmt, ob alle Modelle gleichzeitig in den Speicher passen. Bei Ladefehlern die Terminalausgabe prüfen. Frühere Modelle bleiben erhalten.

Im Menü „Stimme“ vor der Begrüßung „Maschine“ (Standard), „Tief“ oder „Natürlich“ wählen. Die Tonhöhe sinkt, das Sprechtempo bleibt durch schnellere Piper-Synthese erhalten. „Maschine“ ergänzt Bassanhebung, Sättigung, metallische Resonanz, leichte Modulation und Hall. Die lokale Browser-Ersatzstimme kann anders klingen.

Für Vorabinstallation ohne Oberfläche `bash install.sh` verwenden. Für ein anderes Qwen-Modell zum Beispiel `INTELLIGENCY_MODEL=qwen3:4b bash start.sh` aufrufen.


## Gesprächsprofil

„Ich heiße Damian“ speichert den Namen separat in der lokalen Datenbank. „Wer bin ich?“ liest das Profil. „Vergiss meinen Namen“ löscht den Profileintrag, frühere Gespräche und Notizen bleiben erhalten. Bei erkannten Antwortschleifen versucht die App es einmal ohne Verlauf. Die Windows-Version startet mit einem neuen Datenordner.

## Gesicht und Recherche

Die fünf Bereiche bilden einen Ring. Die Mundöffnung folgt dem Piper-Audiopegel, die Lippenbreite dem Verhältnis tiefer und hoher Frequenzen. Sie ist keine phonetische Lippensynchronisation. Bei reduzierter Bewegung und Browser-Ersatzstimme bleibt der Mund ruhig. Die beiden Recherchefenster zeigen Suchauszüge. Erst ein Klick öffnet die Quelle im Browser. Auf schmalen Bildschirmen stehen die Vorschauen unter der Szene.

## Gesprächssteuerung ab 0.7

- „Neues Thema“ oder „Neues Thema, wie funktioniert ein Dynamo?“ setzt die Grenze für den Gesprächskontext. Die älteren Nachrichten bleiben lokal gespeichert. Profil und passende Notizen bleiben verfügbar.
- „Sag das nochmal“ gibt die letzte gespeicherte Gesprächsantwort des aktuellen Abschnitts wieder.
- „Kürzer“ und „Erklär das einfacher“ geben dem Modell konkrete Hinweise für die nächste Antwort.
- „Ich heiße Kim“ oder „Nenn mich Kim“ setzt den Profilnamen. Eine Berufsangabe wie „Ich bin Mechaniker“ ändert ihn nicht.

Ein neuer Windows-Ordner startet mit eigener Datenbank. Es gibt keine automatische Übernahme alter Gespräche.

## Modellübersicht

Oben unter „Modelle“ stehen die konfigurierten Modelle dieses Starts. Die Anzeige nennt auch das gewählte Ollama-Tag, unabhängig davon, ob die Gewichte nach einer Ruhephase noch im Speicher liegen. Ein gesetztes INTELLIGENCY_MODEL hat Vorrang.

- Ein Qwen-Modell für Dialog, Zusammenfassung und Python-Entwürfe.
- Whisper base über faster-whisper mit CPU INT8 und Silero VAD.
- Piper de_DE-thorsten-medium für Antworten und en_US-ryan-medium für die Begrüßung.
- Die Websuche, SQLite, Dateisuche und das Punktgesicht arbeiten ohne eigenes generatives Modell.

## Persönlichkeit ab 0.9

The Intelligence spricht als kalte, überlegene Maschinenintelligenz in kurzen, ruhigen Sätzen und bleibt dabei sachlich nützlich. Der Charakter steht als Text unter `persona` in config.json und lässt sich dort ändern. Begrüßung unter `greeting`, Standardstimme unter `voice` (maschine, tief, natuerlich).

## Werkzeuge ab 0.9

Bei freien Fragen entscheidet Qwen selbst, ob es ein Werkzeug braucht: Gedächtnissuche, Notiz speichern, Skills, Webseite öffnen und Uhrzeit, mit eingeschalteter Websuche auch Websuche und Webseiten lesen. Bei aktivierter Websuche sucht die App für Fragen nach Nachrichten, Wetter, Preisen oder „heute“ zuerst im Netz. Sobald Inhalte aus dem Netz im Gespräch sind, sperrt die App bis zum Ende der Antwort alle Werkzeuge, die etwas verändern oder öffnen.

- „Öffne YouTube“ oder „Öffne wikipedia punkt org“ öffnet den Standardbrowser. Ohne Adresse öffnet DuckDuckGo den ersten Treffer, der Suchbegriff geht dabei auch ohne Websuche-Schalter an DuckDuckGo.
- „Lies die Seite de.wikipedia punkt org slash wiki slash Saturn“ lädt den Seitentext und fasst ihn zusammen. Nur mit Websuche, nur öffentliche Adressen.
- „Öffne deine Datenbank“ nennt den Umfang des Gedächtnisses. „Durchsuche dein Gedächtnis nach Fahrrad“ durchsucht auch Gespräche vor einem Themenwechsel.

## Skills ab 0.9

Skills sind gespeicherte Arbeitsanweisungen in data/skills, kein ausführbarer Code.

- „Erstelle einen Skill Morgenbriefing, der mir die Uhrzeit sagt und mich mit Namen begrüßt.“
- „Welche Skills hast du?“, „Führe den Skill Morgenbriefing aus.“, „Lösche den Skill Morgenbriefing.“

Qwen sieht die Liste der Skills und kann passende Skills auch selbst laden.

## Modellwahl

Das aktuelle `qwen3:4b` bei Ollama ist ein reines Denkmodell. Die App erkennt das beim Start und hält die Überlegungen aus der gesprochenen Antwort heraus, Antworten dauern aber deutlich länger. Schneller sind `qwen3:8b` oder `qwen3:4b-instruct`: einmal `ollama pull qwen3:4b-instruct`, danach wählt der Windows-Starter es automatisch. Unter Linux und macOS `INTELLIGENCY_MODEL=qwen3:4b-instruct bash start.sh`.

## Entfernen, Modelle behalten

Zuerst die App mit Strg+C oder durch Schließen des Fensters beenden. Die folgenden Befehle löschen App-Ordner, lokale Python-Umgebung, Gespräche, Notizen, Skills, Piper-Stimmen, Starter und Desktop-Verknüpfung. Python, Ollama und die Ollama-Modelle (`%USERPROFILE%\.ollama` bzw. `~/.ollama`) und der Whisper-Cache bleiben erhalten.

Windows PowerShell, zuerst anzeigen, dann löschen:

```powershell
Get-ChildItem $HOME -Directory -Filter 'i.am.the.intelligency*'
Get-ChildItem $HOME -Directory -Filter 'i.am.the.intelligency*' | Remove-Item -Recurse -Force
Remove-Item "$HOME\Intelligency.cmd", "$([Environment]::GetFolderPath('Desktop'))\The Intelligency.lnk", "$([Environment]::GetFolderPath('Desktop'))\The Intelligence.lnk" -ErrorAction SilentlyContinue
```

Linux und macOS, im Elternordner des Klons:

```bash
rm -rf i.am.the.intelligency
```
