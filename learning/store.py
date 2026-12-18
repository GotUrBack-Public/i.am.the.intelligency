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
    hits = []
    for path in folder.glob("*.json"):
        item = json.loads(path.read_text(encoding="utf8"))
        text = item["topic"] + " " + item["summary"]
        score = len(words.intersection(re.findall(r"\w{4,}", text.lower())))
        if score:
            hits.append((score, path.name, text[:1200]))
    return sorted(hits, reverse=True)[:3]


def history(folder, pair=None):
    with closing(sqlite3.connect(folder / "memory.db")) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS messages (role TEXT, content TEXT)")
        if pair:
            db.executemany("INSERT INTO messages VALUES (?,?)", zip(("user","assistant"), pair))
        rows = db.execute("SELECT role,content FROM messages ORDER BY rowid DESC LIMIT 20")
        return [dict(role=r, content=t) for r,t in reversed(rows.fetchall())]
