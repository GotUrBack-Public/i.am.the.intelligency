"""Collect public search snippets and a reference article, without opening result URLs."""
from concurrent.futures import ThreadPoolExecutor, as_completed
import re
from urllib.parse import urlsplit
from learning import store


def web(topic, backend):
    from ddgs import DDGS
    rows = DDGS(timeout=8).text(topic, region="de-de", backend=backend,
                                max_results=6, safesearch="moderate")
    return [(row.get("title", ""), row.get("body", ""), row.get("href", "")) for row in rows]


STOP = set("neueste neuesten aktuelle aktuellen heute gerade suche suchen internet nach über eine einen einer "
           "dieser diese welche welcher bitte zeig sagen sage was wie wer gibt".split())


def relevant(topic, text):
    """A hit must mention at least one meaningful word of the topic (prefix match for German endings)."""
    words = [w for w in re.findall(r"\w{4,}", topic.lower()) if w not in STOP]
    text = text.lower()
    return not words or any(w[:max(4, len(w) - 2)] in text for w in words)


def news_rows(topic):
    from ddgs import DDGS
    rows = DDGS(timeout=8).news(topic, region="de-de", max_results=6, safesearch="moderate")
    return [(row.get("title", ""), row.get("body", ""), row.get("url", "")) for row in rows]


def encyclopedia(topic):
    abstract, url = store.research(topic)
    return [("Wikipedia", abstract, url)]


def collect(topic, emit):
    results, domains = [], set()
    with ThreadPoolExecutor(max_workers=3) as pool:
        jobs = {pool.submit(encyclopedia, topic): "Wikipedia"}
        for backend in ("duckduckgo", "bing"):
            jobs[pool.submit(web, topic, backend)] = backend
        for future in as_completed(jobs):
            label = jobs[future]
            try:
                rows = future.result()
            except Exception:
                emit("research", label + " · nicht verfügbar")
                continue
            emit("research", label)
            added = 0
            for title, snippet, url in rows:
                if not all(isinstance(s, str) for s in (title, snippet, url)):
                    continue
                try:
                    parsed = urlsplit(url)
                    domain = (parsed.hostname or "").removeprefix("www.")
                except ValueError:
                    continue
                if (parsed.scheme != "https" or not domain or domain in domains
                        or parsed.username or not snippet.strip() or len(url)>1800):
                    continue
                if label != "Wikipedia" and not relevant(topic, title + " " + snippet + " " + url):
                    continue
                results.append(dict(title=title[:110], domain=domain, text=snippet[:480], url=url))
                domains.add(domain)
                added += 1
                if added == 2:
                    break
    if len(results) < 2:
        # Main providers throttled or empty: fall back to the news index, then other engines,
        # and keep only hits that mention the topic.
        for label, rows in (("Nachrichtenindex", lambda: news_rows(topic)), ("Weitere Suchmaschinen", lambda: web(topic, "auto"))):
            try:
                found = rows()
            except Exception:
                emit("research", label + " · nicht verfügbar")
                continue
            emit("research", label)
            for title, snippet, url in found:
                domain = (urlsplit(url).hostname or "").removeprefix("www.")
                text = (title + " " + snippet).lower()
                if (url.startswith("https://") and domain and domain not in domains and snippet.strip()
                        and relevant(topic, text + " " + url)):
                    results.append(dict(title=title[:110], domain=domain, text=snippet[:480], url=url))
                    domains.add(domain)
            if len(results) >= 2:
                break
    return results[:6]
