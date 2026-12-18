"""Collect public search snippets and a reference article, without opening result URLs."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urlsplit
from learning import store


def web(topic, backend):
    from ddgs import DDGS
    rows = DDGS(timeout=8).text(topic, region="de-de", backend=backend,
                                max_results=6, safesearch="moderate")
    return [(row.get("title", ""), row.get("body", ""), row.get("href", "")) for row in rows]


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
                results.append(dict(title=title[:110], domain=domain, text=snippet[:480], url=url))
                domains.add(domain)
                added += 1
                if added == 2:
                    break
    return results
