"""Skills: named, reusable procedures The Intelligence writes for itself.

A skill is plain text (name, description, steps) in data/skills/<slug>.json.
Skills are never executed as code; the model reads the steps and follows them
with its normal tools."""
import json
import re
import time
from difflib import get_close_matches


def slug(name):
    text = name.casefold().strip()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")):
        text = text.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")[:60]


def save(folder, name, description, steps):
    key = slug(name)
    if not key:
        raise ValueError("Skill braucht einen Namen")
    if isinstance(steps, str):
        steps = [s.strip(" -•") for s in re.split(r"\n|(?<=[.!?])\s+(?=\S)", steps) if s.strip(" -•")]
    steps = [str(s).strip()[:400] for s in steps if str(s).strip()][:12]
    if not steps:
        raise ValueError("Skill braucht mindestens einen Schritt")
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / (key + ".json")
    old = json.loads(path.read_text(encoding="utf8")) if path.exists() else {}
    item = dict(name=name.strip()[:80], description=str(description).strip()[:300], steps=steps,
                created=old.get("created", int(time.time())), updated=int(time.time()),
                uses=old.get("uses", 0))
    path.write_text(json.dumps(item, ensure_ascii=False, indent=2), encoding="utf8")
    return item


def catalog(folder):
    items = []
    for path in sorted(folder.glob("*.json")) if folder.is_dir() else []:
        try:
            item = json.loads(path.read_text(encoding="utf8"))
        except ValueError:
            continue
        if isinstance(item, dict) and item.get("name") and isinstance(item.get("steps"), list):
            items.append(item)
    return sorted(items, key=lambda x: -x.get("uses", 0))


def find(folder, name):
    skills = {slug(item["name"]): item for item in catalog(folder)}
    key = slug(name)
    if key in skills:
        return skills[key]
    close = get_close_matches(key, list(skills), n=1, cutoff=.72)
    if close:
        return skills[close[0]]
    return next((v for k, v in skills.items() if key and (key in k or k in key)), None)


def use(folder, name):
    item = find(folder, name)
    if item:
        item["uses"] = item.get("uses", 0) + 1
        (folder / (slug(item["name"]) + ".json")).write_text(
            json.dumps(item, ensure_ascii=False, indent=2), encoding="utf8")
    return item


def delete(folder, name):
    item = find(folder, name)
    if item:
        (folder / (slug(item["name"]) + ".json")).unlink(missing_ok=True)
    return item


def describe(item):
    return item["name"] + ": " + item["description"] + "\nSchritte:\n" + \
        "\n".join(f"{i}. {s}" for i, s in enumerate(item["steps"], 1))
