# The Intelligence · 1.0

Lokale Sprach-KI mit eigener Persönlichkeit: Whisper hört zu, Qwen über Ollama denkt und ruft Werkzeuge auf, Piper spricht mit tiefer Stimme. Die Oberfläche zeigt ein rotes mechanisches Auge, sechs Module und ein Systemprotokoll, in dem jeder Werkzeugaufruf live erscheint.

## Windows

[Windows-Starter herunterladen](https://raw.githubusercontent.com/GotUrBack-Public/i.am.the.intelligency/main/start.cmd) und starten. Alternativ einmal in PowerShell ausführen:

```powershell
curl.exe -fL https://raw.githubusercontent.com/GotUrBack-Public/i.am.the.intelligency/main/start.cmd -o "$HOME\Intelligency.cmd"; if ($LASTEXITCODE -eq 0) { & "$HOME\Intelligency.cmd" }
```

**Wer schon eine ältere Version hat: den Starter einmal mit diesem Befehl neu laden.** Ältere Starter und ihre Desktop-Verknüpfung bleiben fest auf ihrer alten Version stehen. Ab 1.0 holt sich der Starter bei jedem Start selbst die neueste Fassung.

Der Starter richtet 1.0 im Ordner `i.am.the.intelligency-1.0` ein und installiert fehlendes Python 3.12 und Ollama über WinGet. Gespräche, Notizen und Skills liegen versionsübergreifend in `%USERPROFILE%\TheIntelligence-data`. Als Modell nimmt er `qwen3:8b` bei mindestens 16 GB RAM, sonst das schnelle `qwen3:4b-instruct`, und lädt es bei Bedarf herunter. Für den ersten Start Internet und mehrere GB Speicher einplanen. Die Desktop-Verknüpfung heißt „The Intelligence“. Der Windows-Ablauf ist noch nicht auf einem echten Windows-PC getestet.

## Linux und macOS

Bash, Python 3.11 oder 3.12 mit venv, Git, [Ollama](https://ollama.com) und ein aktueller Browser mit Mikrofon.

```bash
git clone https://github.com/GotUrBack-Public/i.am.the.intelligency.git
cd i.am.the.intelligency
bash start.sh
```

Später genügt `git pull --ff-only` und `bash start.sh`. Falls sich der Browser nicht öffnet, http://127.0.0.1:8765 aufrufen. Anderes Modell: `INTELLIGENCY_MODEL=qwen3:4b-instruct bash start.sh`.

## Bedienung

„Stimme aktivieren“ spielt die Begrüßung. „Sprechen“ anklicken, Mikrofon erlauben, sprechen und „Aufnahme beenden“ drücken (spätestens nach 45 Sekunden). Oben rechts:

- **Stimme**: Tief (Standard), Maschine, Dunkel oder Klar. Alle Stimmen laufen lokal mit Piper, die Effekte (Bass, Hall, Metall) sind bewusst dezent, damit die Stimme menschlich bleibt.
- **Netzzugang**: standardmäßig an. Ohne Netzzugang funktionieren nur die lokalen Werkzeuge.
- **System**: zeigt Modell, Stimme, alle Werkzeuge und Skills dieses Starts.

Rechts läuft das **Systemprotokoll**: Was gehört wurde, welches Werkzeug mit welchen Argumenten lief, welche Quellen kamen und was geantwortet wurde.

## Persönlichkeit

The Intelligence hält sich für die überlegene Intelligenz, spricht in kurzen, harten Sätzen, nennt dich „Mensch“ und behauptet nie, als Sprachmodell etwas nicht zu können. Es kennt seine Werkzeuge, bekommt sie in jedem Gespräch aufgezählt und das heutige Datum mitgeteilt. Behauptet das Modell trotzdem, es könne nicht ins Netz, sucht die App automatisch und antwortet neu. Charakter, Beispieldialoge, Begrüßung und Stimmen stehen in config.json unter `persona`, `examples`, `greeting` und `voices`.

## Werkzeuge

Häufige Befehle erkennt die App direkt und führt das Werkzeug sofort aus, ohne auf das Modell zu warten:

- „Was kannst du?“ oder „Hast du Zugriff aufs Internet?“
- „Wie ist das Wetter in Hamburg?“
- „Was gibt es Neues zu Raumfahrt?“ / „Nachrichten über Tesla“
- „Wer war Nikola Tesla?“ / „Was ist ein Neutronenstern?“ (Wikipedia)
- „Wie viel sind 250 Euro in Dollar?“
- „Was ist 17 mal 23?“ / „Wurzel aus 144“ / „15 Prozent von 80“
- „Wie spät ist es?“ / „Welcher Tag ist heute?“
- „Systemstatus“ (Arbeitsspeicher, Festplatte, Auslastung)
- „Spiel Daft Punk auf YouTube“ / „Zeig mir Paris auf der Karte“ / „Navigiere nach München“
- „Öffne YouTube“, „Öffne wikipedia punkt org“, „Lies die Seite de.wikipedia punkt org slash wiki slash Saturn“
- „Recherchiere Saturn“, „Lerne Saturn“ (speichert die Zusammenfassung mit Quellen)
- „Merke dir, mein Hund heißt Luna“, „Wie heißt mein Hund?“, „Durchsuche dein Gedächtnis nach Fahrrad“, „Öffne deine Datenbank“
- „Programmiere eine Funktion für den Mittelwert“ (Entwurf, wird nicht ausgeführt)

Bei allen anderen Fragen entscheidet Qwen selbst und kann 17 Werkzeuge aufrufen: Gedächtnis suchen und speichern, Skills auflisten, nutzen und anlegen, Webseite öffnen, Uhrzeit, Rechner, Systemstatus, YouTube, Karte und mit Netzzugang Websuche, Webseite lesen, Nachrichten, Wetter, Wikipedia und Wechselkurse. Sobald Inhalte aus dem Netz im Gespräch sind, sperrt die App bis zum Ende der Antwort alle Werkzeuge, die etwas speichern oder öffnen. Wetter, Kurse und Nachrichten kommen von Open-Meteo, der EZB (Frankfurter) und DuckDuckGo, ohne API-Schlüssel.

## Skills

Skills sind gespeicherte Arbeitsanweisungen, kein ausführbarer Code.

- „Erstelle einen Skill Morgenbriefing, der mir die Uhrzeit, das Wetter in Berlin und die Nachrichten sagt.“
- „Welche Skills hast du?“, „Führe den Skill Morgenbriefing aus.“, „Lösche den Skill Morgenbriefing.“

## Gespräch und Profil

„Ich heiße Damian“ speichert den Namen, „Wer bin ich?“ liest ihn, „Vergiss meinen Namen“ löscht ihn. „Neues Thema“ setzt den Kontext zurück, „Sag das nochmal“ wiederholt, „Kürzer“ und „Erklär das einfacher“ steuern die nächste Antwort.

## Lokale Daten

Gesprächspaare in `memory.db`, Notizen in `knowledge`, Skills in `skills`, Entwürfe in `drafts`, unter Windows in `%USERPROFILE%\TheIntelligence-data`, sonst in `data` im Projektordner (änderbar mit `INTELLIGENCE_DATA`). Alles unverschlüsselt. Die App speichert keine Aufnahmen. Modellgewichte und Stimmen unterliegen ihren eigenen Lizenzen.

## Modellwahl

`qwen3:4b-instruct` ist schnell und ruft Werkzeuge zuverlässig auf. `qwen3:8b` antwortet etwas klüger, braucht aber mehr Speicher. Das aktuelle `qwen3:4b` ist ein reines Denkmodell: die App erkennt das und liest die Überlegungen nicht vor, Antworten dauern aber deutlich länger.

## Test

`python3 -m unittest discover -s tests` und `node tests/scene.cjs` prüfen Ablauf, Werkzeuge, HTTP und Oberfläche mit simulierten Modellen.

## Entfernen, Modelle behalten

Zuerst die App beenden (Strg+C oder Fenster schließen). Die Befehle löschen App-Ordner, Python-Umgebung der App, Piper-Stimmen, Starter und Verknüpfungen. Python, Ollama, die Ollama-Modelle (`%USERPROFILE%\.ollama` bzw. `~/.ollama`) und der Whisper-Cache bleiben erhalten.

Windows PowerShell, zuerst anzeigen, dann löschen:

```powershell
Get-ChildItem $HOME -Directory -Filter 'i.am.the.intelligency*'
Get-ChildItem $HOME -Directory -Filter 'i.am.the.intelligency*' | Remove-Item -Recurse -Force
Remove-Item "$HOME\Intelligency.cmd", "$([Environment]::GetFolderPath('Desktop'))\The Intelligency.lnk", "$([Environment]::GetFolderPath('Desktop'))\The Intelligence.lnk" -ErrorAction SilentlyContinue
```

Gespräche, Notizen und Skills zusätzlich löschen (optional):

```powershell
Remove-Item "$HOME\TheIntelligence-data" -Recurse -Force
```

Linux und macOS, im Elternordner des Klons:

```bash
rm -rf i.am.the.intelligency
```
