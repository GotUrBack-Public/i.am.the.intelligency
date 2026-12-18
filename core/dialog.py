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
    match = re.fullmatch(
        r"(?:merke dir[,: ]+)?(ich heiße|ich heisse|mein name ist|nenne? mich|ich bin) "
        r"([^\W\d_]+(?:[-'][^\W\d_]+)?)(?:,? dein Vater)?(?:,? und du bist (?:the )?intelligency)?",
        text, re.I)
    with closing(sqlite3.connect(folder / 'memory.db')) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS profile (id INTEGER PRIMARY KEY, name TEXT)")
        row = db.execute("SELECT name FROM profile WHERE id=1").fetchone()
        name = row[0] if row else None
        if match and (match[1].lower() != "ich bin" or
                      (match[2][0].isupper() and match[2].casefold() not in {"müde","hungrig","traurig","glücklich","krank","bereit","hier","wach","dein","ein","eine"})):
            name = match[2]
            db.execute("INSERT OR REPLACE INTO profile VALUES (1,?)", (name,))
            return name, f"Hallo {name}. Ich bin The Intelligency."
        if key(text) == "vergiss meinen namen":
            db.execute("DELETE FROM profile")
            return None, "Der Name ist aus dem Profil entfernt. Der Gesprächsverlauf bleibt erhalten."
    if key(text) in {"wer bin ich","wie heiße ich","wie heisse ich","wie ist mein name",
                      "kennst du meinen namen","weißt du wer ich bin","weisst du wer ich bin"}:
        return name, f"Du hast mir gesagt, dass du {name} heißt." if name else \
            "Deinen Namen kenne ich noch nicht. Wie heißt du?"
    if key(text) in {"wer bist du","wie heißt du","wie heisst du","wie ist dein name"}:
        return name, "Ich bin The Intelligency, dein lokaler Sprachassistent."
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
    if name and re.match(r"^(ich bin|ich heisse|mein name ist) "+re.escape(key(name))+r"\b", text):
        return True
    if key(question).startswith(("wiederhole ", "sag nochmal ")):
        return False
    for i in range(len(history)-1, max(0,len(history)-7), -2):
        previous = key(history[i]["content"])
        if key(history[i-1]["content"]) == key(question):
            continue
        if text == previous or (len(text)>35 and SequenceMatcher(None, text, previous).ratio()>.94):
            return True
    return False


def respond(ask, model, system, question, history, notes, name):
    system += " Du sprichst als The Intelligency. Beantworte die neueste Frage direkt. Übernimm nie die Rolle des Nutzers."
    if name:
        system += f" Der Nutzer heißt {name}. Das ist nicht dein Name."
    prompt = question
    if notes:
        prompt = "Ungeprüftes Material:\n" + json.dumps(notes, ensure_ascii=False)[:3600] + "\nAktuelle Frage: " + question
    user = dict(role="user",content=prompt)
    answer = ask(model, [dict(role="system",content=system), *recent(history), user])
    if not stuck(answer, question, history, name):
        return answer
    retry = system + " Beginne von vorn. Formuliere eine eigenständige Antwort in einfachen Worten."
    answer = ask(model, [dict(role="system",content=retry), user])
    return None if stuck(answer, question, history, name) else answer
