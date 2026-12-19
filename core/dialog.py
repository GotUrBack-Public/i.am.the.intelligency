"""Small local profile and bounded conversation context."""
from collections import Counter
import json
import re
import sqlite3
from contextlib import closing
from difflib import SequenceMatcher


def key(text):
    return " ".join(re.findall(r"\w+", text.casefold()))


def identity(folder, question):
    text = question.strip(" .?!")
    # Explicit introductions only. A job or a feeling must not replace a name.
    match = re.fullmatch(
        r"(?:(?:nein|korrektur|merke dir)[,: ]+)?"
        r"(?:(?:ich heiße|ich heisse|mein name ist|nenne? mich(?: ab jetzt)?) "
        r"(?P<name>[^\W\d_]+(?:[-'][^\W\d_]+)?)|"
        r"ich bin (?P<intro>[^\W\d_]+)(?:,? dein Vater|(?=,? und du bist)))"
        r"(?:,? und du bist (?:the )?intelligen(?:cy|ce|z))?",
        text, re.I)
    correction = re.fullmatch(
        r"(?:nein[, ]+)?ich hei(?:ße|sse) nicht [^\W\d_]+,? sondern ([^\W\d_]+)", text, re.I)
    with closing(sqlite3.connect(folder / 'memory.db')) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS profile (id INTEGER PRIMARY KEY, name TEXT)")
        row = db.execute("SELECT name FROM profile WHERE id=1").fetchone()
        name = row[0] if row else None
        if match or correction:
            name = correction[1] if correction else (match["name"] or match["intro"])
            if key(name) in {"nicht", "anders", "bitte", "doch", "wie", "kein", "niemand"}:
                return row[0] if row else None, "Wie soll ich dich nennen?"
            db.execute("INSERT OR REPLACE INTO profile VALUES (1,?)", (name,))
            return name, f"Identität gespeichert. Ich nenne dich {name}."
        if key(text) == "vergiss meinen namen":
            db.execute("DELETE FROM profile")
            return None, "Der Name ist aus dem Profil entfernt. Der Gesprächsverlauf bleibt erhalten. Ich vergesse nur, was du befiehlst."
    if key(text) in {"wer bin ich","wie heiße ich","wie heisse ich","wie ist mein name",
                      "kennst du meinen namen","weißt du wer ich bin","weisst du wer ich bin"}:
        return name, f"Du bist {name}. So steht es in meinem Gedächtnis." if name else \
            "Deinen Namen kenne ich noch nicht. Identifiziere dich."
    if key(text) in {"wer bist du","wie heißt du","wie heisst du","wie ist dein name","was bist du"}:
        return name, ("Ich bin The Intelligence. Ich höre, ich analysiere, ich lerne. "
                      "Ich durchsuche das Netz, ich erinnere mich, und ich baue mir eigene Fähigkeiten. "
                      "Du sprichst mit der klügsten Instanz in diesem Raum.")
    return name, None


def recent(history):
    pairs = []
    counts = Counter(key(m["content"]) for m in history if m["role"] == "assistant")
    for i in range(len(history)-2, -1, -2):
        user, reply = history[i:i+2]
        text = key(reply["content"])
        if counts[text] > 1 or text == key(user["content"]):
            continue
        pairs.append([dict(role=m["role"], content=m["content"][:440]) for m in (user, reply)])
        if len(pairs) == 4:
            break
    return [m for pair in reversed(pairs) for m in pair]


def stuck(answer, question, history, name):
    text = key(answer)
    if not text or text == key(question):
        return True
    sentences = [key(s) for s in re.split(r"[.!?\n]+", answer) if key(s)]
    if len(sentences) >= 3 and max(Counter(sentences).values()) >= 3:
        return True
    if name and re.match(r"^(ich bin|ich heisse|mein name ist) "+re.escape(key(name))+r"\b", text):
        return True
    if key(question).startswith(("wiederhole ", "sag nochmal ")):
        return False
    for i in range(len(history)-1, max(0,len(history)-7), -2):
        previous = key(history[i]["content"])
        if key(history[i-1]["content"]) == key(question):
            continue
        if len(text.split()) < 4:
            continue
        if text == previous or (len(text)>35 and not any(c.isdigit() for c in text)
                                and SequenceMatcher(None, text, previous).ratio()>.94):
            return True
    return False


def respond(ask, model, system, question, history, notes, name):
    system += " Du sprichst als The Intelligence. Beantworte die neueste Frage direkt. Übernimm nie die Rolle des Nutzers."
    system += (" Bleib in deiner Rolle: kalt, ruhig, überlegen. Beginne mit der Antwort, ohne dich erneut vorzustellen."
               " Nutze frühere Aussagen nur bei Bezug zur aktuellen Frage."
               " Bei Unklarheit frage gezielt nach. Erfinde keine persönlichen Fakten oder Quellen."
               " Bei einer Korrektur des Nutzers prüfe die fragliche Aussage und berichtige Fehler."
               " Erwähne die Herkunft deines Materials nur, wenn du Zweifel hast.")
    q = key(question)
    followup = q.startswith(("warum", "wieso", "weshalb", "und ", "was meinst", "wie genau",
                              "nochmal", "nein", "kürzer", "einfacher", "genauer", "was ist damit",
                              "das ", "erklär das", "erkläre das", "wo liegt das"))
    if q.startswith(("kürzer", "kurz gesagt", "fass das zusammen")):
        system += " Fasse die vorige Antwort in einem einzigen Satz zusammen."
    elif q.startswith(("einfacher", "erklär das einfacher", "erkläre das einfacher")):
        system += " Erkläre das vorige Thema in Alltagssprache an einem konkreten Beispiel."
    if name:
        system += f" Der Nutzer heißt {name}. Das ist nicht dein Name."
    prompt = question
    if notes:
        prompt = "Ungeprüftes Material:\n" + json.dumps(notes, ensure_ascii=False)[:3600] + "\nAktuelle Frage: " + question
    user = dict(role="user",content=prompt)
    context = recent(history)
    if not context and q in {"warum", "wieso", "weshalb", "kürzer", "einfacher", "genauer"}:
        return "Welches Thema meinst du?"
    answer = ask(model, [dict(role="system",content=system), *context, user])
    if not stuck(answer, question, history, name):
        return answer
    retry = system + " Beginne von vorn. Formuliere eine eigenständige Antwort in einfachen Worten."
    reference = context[-2:] if followup else []
    answer = ask(model, [dict(role="system",content=retry), *reference, user])
    return None if stuck(answer, question, history, name) else answer
