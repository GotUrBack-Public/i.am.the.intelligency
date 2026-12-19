"""Live data tools without API keys: weather, news, exchange rates, calculator,
system status and links for YouTube and maps."""
import ast
import json
import math
import operator
import os
import platform
import re
import shutil
from urllib.parse import quote_plus, urlencode
from urllib.request import Request, urlopen

AGENT = {"User-Agent": "TheIntelligence/1.0 (https://github.com/GotUrBack-Public/i.am.the.intelligency)"}
WEATHER = {0: "klar", 1: "überwiegend klar", 2: "teils bewölkt", 3: "bedeckt", 45: "Nebel", 48: "Reifnebel",
           51: "leichter Niesel", 53: "Niesel", 55: "starker Niesel", 61: "leichter Regen", 63: "Regen",
           65: "starker Regen", 66: "gefrierender Regen", 67: "starker gefrierender Regen", 71: "leichter Schnee",
           73: "Schnee", 75: "starker Schnee", 77: "Schneegriesel", 80: "Regenschauer", 81: "Regenschauer",
           82: "heftige Regenschauer", 85: "Schneeschauer", 86: "starke Schneeschauer", 95: "Gewitter",
           96: "Gewitter mit Hagel", 99: "schweres Gewitter mit Hagel"}


def get(url, timeout=10):
    with urlopen(Request(url, headers=AGENT), timeout=timeout) as response:
        return json.load(response)


def weather(place):
    found = get("https://geocoding-api.open-meteo.com/v1/search?" +
                urlencode(dict(name=place, count=1, language="de", format="json")))
    if not found.get("results"):
        raise ValueError("Ort nicht gefunden")
    spot = found["results"][0]
    data = get("https://api.open-meteo.com/v1/forecast?" + urlencode(dict(
        latitude=spot["latitude"], longitude=spot["longitude"], timezone="auto", forecast_days=3,
        current="temperature_2m,apparent_temperature,weather_code,wind_speed_10m,relative_humidity_2m",
        daily="weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max")))
    now, day = data["current"], data["daily"]
    days = [f"{label}: {WEATHER.get(day['weather_code'][i], 'unbekannt')}, {round(day['temperature_2m_min'][i])} bis "
            f"{round(day['temperature_2m_max'][i])} Grad, Regenrisiko {day['precipitation_probability_max'][i]} Prozent"
            for i, label in enumerate(("Heute", "Morgen", "Übermorgen")) if i < len(day["time"])]
    return (f"Wetter in {spot['name']} ({spot.get('country', '')}): jetzt {round(now['temperature_2m'])} Grad, "
            f"gefühlt {round(now['apparent_temperature'])}, {WEATHER.get(now['weather_code'], 'unbekannt')}, "
            f"Wind {round(now['wind_speed_10m'])} km/h, Luftfeuchte {now['relative_humidity_2m']} Prozent. " +
            ". ".join(days) + ".")


def news(topic=""):
    from ddgs import DDGS
    rows = DDGS(timeout=8).news(topic or "Nachrichten Deutschland", region="de-de", max_results=6, safesearch="moderate")
    items = [dict(title=r.get("title", ""), source=r.get("source", ""), date=(r.get("date") or "")[:10],
                  text=(r.get("body") or "")[:300], url=r.get("url", "")) for r in rows]
    return [x for x in items if x["url"].startswith("https://") and x["title"]]


def exchange(amount, base, target):
    data = get("https://api.frankfurter.app/latest?" + urlencode({"amount": amount, "from": base.upper(), "to": target.upper()}))
    value = data["rates"][target.upper()]
    german = f"{value:,.2f}".replace(",", " ").replace(".", ",").replace(" ", ".")
    return f"{amount:g} {base.upper()} sind {german} {target.upper()} (Referenzkurs der EZB vom {data['date']})."


CURRENCIES = {"euro": "EUR", "euros": "EUR", "dollar": "USD", "us-dollar": "USD", "pfund": "GBP", "franken": "CHF",
              "yen": "JPY", "yuan": "CNY", "rubel": "RUB", "zloty": "PLN", "kronen": "SEK", "krone": "SEK",
              "lira": "TRY", "rupien": "INR", "eur": "EUR", "usd": "USD", "gbp": "GBP", "chf": "CHF", "jpy": "JPY"}

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
       ast.Pow: operator.pow, ast.Mod: operator.mod, ast.FloorDiv: operator.floordiv,
       ast.USub: operator.neg, ast.UAdd: operator.pos}
FUNCS = {"sqrt": math.sqrt, "sin": math.sin, "cos": math.cos, "tan": math.tan, "log": math.log10,
         "ln": math.log, "abs": abs, "round": round}
SPOKEN = [(r"\bmal\b|×|\bx\b", "*"), (r"\bgeteilt durch\b|\bdurch\b|÷", "/"), (r"\bplus\b", "+"),
          (r"\bminus\b|\bweniger\b", "-"), (r"\bhoch\b|\^", "**"), (r"\bmodulo\b", "%"),
          (r"(?:die )?(?:quadrat)?wurzel (?:aus|von) ([\d.,]+)", r"sqrt(\1)"), (r"\bprozent von\b", "/100*"),
          (r"\bpi\b", str(math.pi)), (r"(\d),(\d)", r"\1.\2")]


def spoken_math(text):
    text = text.lower()
    for pattern, replacement in SPOKEN:
        text = re.sub(pattern, replacement, text)
    text = re.sub(r"[^\d.+\-*/%()a-z ]", "", text)
    return re.sub(r"\b(?!sqrt|sin|cos|tan|log|ln|abs|round)[a-z]+\b", "", text).strip()


def calculate(expression):
    try:
        tree = ast.parse(spoken_math(expression) or "x", mode="eval")
    except SyntaxError as error:
        raise ValueError("Kein Rechenausdruck") from error

    def value(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            left, right = value(node.left), value(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 100:
                raise ValueError("Exponent zu groß")
            return OPS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in OPS:
            return OPS[type(node.op)](value(node.operand))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in FUNCS and len(node.args) == 1:
            return FUNCS[node.func.id](value(node.args[0]))
        raise ValueError("Kein Rechenausdruck")
    result = value(tree.body)
    if isinstance(result, float):
        result = round(result, 10)
        if result.is_integer():
            result = int(result)
    return str(result).replace(".", ",")


def memory_bytes():
    try:
        if os.name == "nt":
            import ctypes

            class Status(ctypes.Structure):
                _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong), ("total", ctypes.c_ulonglong),
                            ("free", ctypes.c_ulonglong)] + [(f"x{i}", ctypes.c_ulonglong) for i in range(5)]
            status = Status()
            status.length = ctypes.sizeof(Status)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status))
            return status.total, status.free
        info = dict(line.split(":", 1) for line in open("/proc/meminfo"))
        return int(info["MemTotal"].split()[0]) * 1024, int(info["MemAvailable"].split()[0]) * 1024
    except Exception:
        return 0, 0


def system_status(folder):
    total, free = memory_bytes()
    disk = shutil.disk_usage(folder)
    load = ""
    if hasattr(os, "getloadavg"):
        load = f", Last {os.getloadavg()[0]:.1f}"
    gb = 1024 ** 3
    return (f"System {platform.system()} {platform.release()}, {os.cpu_count()} Prozessorkerne{load}. "
            + (f"Arbeitsspeicher {free / gb:.1f} von {total / gb:.1f} GB frei. " if total else "")
            + f"Datenträger {disk.free / gb:.0f} von {disk.total / gb:.0f} GB frei. Python {platform.python_version()}.")


def youtube(query):
    return "https://www.youtube.com/results?search_query=" + quote_plus(query)


def maps(place):
    return "https://www.openstreetmap.org/search?query=" + quote_plus(place)
