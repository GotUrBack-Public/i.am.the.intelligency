import json
import re
import sqlite3
import uuid
from contextlib import closing
from urllib.parse import urlencode
from urllib.request import Request, urlopen


def research(topic):
    params = urlencode(dict(action="query", generator="search", gsrsearch=topic,
                            gsrlimit=1, prop="extracts", exintro=1, explaintext=1,
                            format="json", redirects=1))
    req = Request("https://de.wikipedia.org/w/api.php?" + params,
                  headers={"User-Agent": "TheIntelligency/0.2 (https://github.com/GotUrBack-Public/i.am.the.intelligency)"})
    with urlopen(req, timeout=12) as result:
        pages = json.load(result).get("query", {}).get("pages", {})
    page = next(iter(pages.values()), {})
    if not page.get("extract"):
        raise ValueError("Keine Quelle")
    return page["extract"][:3500], "https://de.wikipedia.org/?curid=" + str(page["pageid"])


def save(folder, topic, summary, sources):
    folder.mkdir(exist_ok=True, parents=True)
    item = dict(topic=topic, summary=summary, sources=sources, reviewed=False)
    path = folder / (uuid.uuid4().hex + ".json")
    path.write_text(json.dumps(item, ensure_ascii=False, indent=2), encoding="utf8")
    return path.name


def recall(folder, question):
    words = set(re.findall(r"\w{4,}", question.lower()))
    words.difference_update("mein meine meinen meinem meiner dein deine bitte über heißt heisst kannst kann welche welcher warum wann bedeutet erkläre noch etwas mich sich eine einen einer diese dieser habe hast weiß weisst nicht auch oder".split())
    if not words:
        return []
    hits = []
    for path in folder.glob("*.json"):
        item = json.loads(path.read_text(encoding="utf8"))
        text = item["topic"] + " " + item["summary"]
        score = len(words.intersection(re.findall(r"\w{4,}", text.lower())))
        if score:
            hits.append((score, path.name, text[:1200]))
    return sorted(hits, reverse=True)[:3]


def search_history(folder, query, limit=6):
    """Find earlier conversation turns (also before a topic change) that share words with query."""
    words = [w for w in re.findall(r"\w{4,}", query.lower())][:6]
    if not words or not (folder / "memory.db").exists():
        return []
    with closing(sqlite3.connect(folder / "memory.db")) as db:
        db.execute("CREATE TABLE IF NOT EXISTS messages (role TEXT, content TEXT)")
        rows = db.execute(
            "SELECT rowid, role, content FROM messages WHERE " +
            " OR ".join("lower(content) LIKE ?" for _ in words) + " ORDER BY rowid DESC LIMIT 60",
            ["%" + w + "%" for w in words]).fetchall()
    scored = sorted(rows, key=lambda r: (-sum(w in r[2].lower() for w in words), -r[0]))
    return [dict(role=role, content=content[:400]) for _, role, content in scored[:limit]]


def history(folder, pair=None, *, reset=False):
    with closing(sqlite3.connect(folder / "memory.db")) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS messages (role TEXT, content TEXT)")
        db.execute("CREATE TABLE IF NOT EXISTS conversation (id INTEGER PRIMARY KEY, boundary INTEGER)")
        if reset:
            db.execute("INSERT OR REPLACE INTO conversation SELECT 1,COALESCE(MAX(rowid),0) FROM messages")
        if pair:
            db.executemany("INSERT INTO messages VALUES (?,?)", zip(("user","assistant"), pair))
        rows = db.execute("SELECT role,content FROM messages WHERE rowid > COALESCE((SELECT boundary FROM conversation WHERE id=1),0) ORDER BY rowid DESC LIMIT 20")
        return [dict(role=r, content=t) for r,t in reversed(rows.fetchall())]
