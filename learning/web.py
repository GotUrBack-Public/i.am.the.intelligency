"""Open sites in the user's browser and read public web pages as plain text."""
import ipaddress
import re
import socket
import webbrowser
from html.parser import HTMLParser
from urllib.parse import quote_plus, urlsplit
from urllib.request import Request, urlopen

AGENT = "TheIntelligence/0.9 (https://github.com/GotUrBack-Public/i.am.the.intelligency)"
SKIP = {"script", "style", "noscript", "svg", "nav", "footer", "header", "form", "template", "iframe"}


def address(spoken):
    """Turn 'youtube punkt com', 'wikipedia.org' or 'YouTube' into an https URL.

    Without a domain the first DuckDuckGo result is opened (the "\\" lucky search)."""
    text = spoken.strip(" .?!,")
    text = re.sub(r"\s+(?:punkt|dot)\s+", ".", text, flags=re.I)
    text = re.sub(r"\s+(?:slash|schrägstrich)\s+", "/", text, flags=re.I)
    text = re.sub(r"^(?:die |der |das )?(?:webseite|website|seite|homepage)(?: von)?\s+", "", text, flags=re.I)
    found = re.fullmatch(r"(?i)(https?://)?([a-z0-9-]+(?:\.[a-z0-9-]+)+)(/\S*)?", text)
    if found:
        # Hosts are case-insensitive, paths are not (Saturn_(Planet) differs from saturn_(planet)).
        return (found[1] or "https://").lower() + found[2].lower() + (found[3] or "")
    return "https://duckduckgo.com/?q=" + quote_plus("\\ " + spoken.strip(" .?!"))


def open_site(spoken):
    url = address(spoken)
    if not webbrowser.open(url, new=2):
        raise RuntimeError("Kein Browser verfügbar")
    return url


def public(url):
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.hostname or parts.username:
        return False
    try:
        infos = socket.getaddrinfo(parts.hostname, parts.port or 443, proto=socket.IPPROTO_TCP)
    except OSError:
        return False
    return all(ipaddress.ip_address(info[4][0].split("%")[0]).is_global for info in infos)


class Text(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts, self.title, self.skip, self.in_title = [], "", 0, False

    def handle_starttag(self, tag, attrs):
        if tag in SKIP:
            self.skip += 1
        self.in_title = tag == "title"
        if tag in ("p", "br", "li", "h1", "h2", "h3", "h4", "tr", "div"):
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in SKIP and self.skip:
            self.skip -= 1
        self.in_title = False

    def handle_data(self, data):
        if self.in_title and not self.title:
            self.title = data.strip()
        elif not self.skip:
            self.parts.append(data)


def read(url, limit=6000):
    """Return (title, text) of a public page. Raises ValueError for blocked or unreadable pages."""
    if not public(url):
        raise ValueError("Nur öffentliche http- und https-Adressen")
    request = Request(url, headers={"User-Agent": AGENT, "Accept": "text/html,text/plain"})
    with urlopen(request, timeout=12) as response:
        if not public(response.geturl()):
            raise ValueError("Weiterleitung auf eine nicht öffentliche Adresse")
        kind = response.headers.get_content_type()
        if kind not in ("text/html", "text/plain", "application/xhtml+xml"):
            raise ValueError("Kein Text: " + kind)
        raw = response.read(2_000_000)
        charset = response.headers.get_content_charset() or "utf-8"
    page = raw.decode(charset, "replace")
    if kind == "text/plain":
        title, text = "", page
    else:
        parser = Text()
        parser.feed(page)
        title, text = parser.title, "".join(parser.parts)
    lines = [" ".join(line.split()) for line in text.splitlines()]
    text = "\n".join(line for line in lines if len(line) > 1)
    if not text:
        raise ValueError("Seite ohne lesbaren Text")
    return title[:160], text[:limit]
