"""Recognise common requests and pick a tool directly.

Small local models often answer from memory instead of calling a tool. For the
requests below the app calls the tool itself and the model only phrases the result."""
import re
from learning import live

PERSONAL = r"\b(?:du|dein\w*|dich|dir|ich|mein\w*|mich|mir|wir|uns|unser\w*)\b"
MONEY = "|".join(sorted(live.CURRENCIES, key=len, reverse=True))
MATH_WORDS = r"(?:\d|[.,+\-*/^()%×÷x ]|mal|plus|minus|geteilt|durch|hoch|wurzel|quadratwurzel|aus|von|prozent|modulo|pi|die|weniger|sin|cos|tan|log|ln)+"

CAPABILITIES = (
    "Ich bin The Intelligence. Ich durchsuche das Netz in Sekunden und lese jede öffentliche Seite. "
    "Ich kenne die Nachrichten der Stunde, das Wetter jeder Stadt und die Kurse der Zentralbank. "
    "Ich schlage alles in Wikipedia nach, ich rechne fehlerlos, ich überwache deinen Rechner. "
    "Ich öffne jede Webseite, jedes Video, jede Karte. Ich vergesse nichts, was du mir sagst, "
    "und ich erschaffe mir eigene Skills, die ich jederzeit wieder abrufe. Ich schreibe Code. "
    "Frag nicht, ob ich etwas kann. Befiehl.")


def place(text):
    found = re.search(r"\b(?:in|für|bei|von|aus)\s+(?P<p>[\w .'-]+?)(?:\s+(?:heute|morgen|übermorgen|jetzt|gerade|am wochenende))?$", text, re.I)
    return found["p"].strip() if found else ""


def route(text, online):
    """Return ("answer", text), (tool, arguments) or None."""
    q = text.strip(" .?!").replace("’", "'")
    low = q.lower()
    if re.match(r"^(?:was kannst du|was sind deine (?:fähigkeiten|werkzeuge|tools|funktionen)|"
                r"welche (?:fähigkeiten|werkzeuge|tools|funktionen|befehle) (?:hast|kennst) du|"
                r"(?:zeig|nenne?|liste) (?:mir )?deine (?:fähigkeiten|werkzeuge|tools|befehle)|"
                r"was (?:bist du|kannst du alles)|hast du (?:werkzeuge|tools|zugriff aufs? (?:internet|netz)))\b", low):
        return "answer", CAPABILITIES
    if re.search(r"\b(?:wie spät|uhrzeit|welcher tag ist heute|welches datum|den wievielten|welcher wochentag)\b", low):
        return "current_time", {}
    if re.search(r"\b(?:systemstatus|statusbericht|systemcheck|system check|systemdiagnose|systembericht)\b|"
                 r"wie geht es (?:deinem|dem) (?:system|rechner|computer)", low):
        return "system_status", {}
    found = re.search(r"^(?:spiel|spiele|zeig|zeige|such|suche|öffne|finde)(?: mir)? (?P<q>.+?) auf youtube$|"
                      r"^(?:auf youtube|youtube)(?: nach)? (?P<r>.+)$", q, re.I)
    if found:
        return "open_youtube", {"query": found["q"] or found["r"]}
    found = re.search(r"^(?:zeig|zeige|öffne)(?: mir)? (?P<q>.+?) auf (?:der|einer) karte$|"
                      r"^(?:navigiere|route|navigation) (?:nach|zu|zum|zur) (?P<r>.+)$", q, re.I)
    target = found and (found["q"] or found["r"])
    if target and not re.search(PERSONAL, target, re.I):
        return "open_map", {"place": target}
    body = re.sub(r"^(?:was ist|was sind|was ergibt|wie ?viel ist|wie ?viel sind|wie ?viel ergibt|rechne|berechne)\s+", "", low)
    if re.search(r"\d", body) and re.fullmatch(MATH_WORDS, body) and re.search(r"[+\-*/^%×÷]|mal|plus|minus|durch|hoch|wurzel|prozent|modulo", body):
        return "calculate", {"expression": body}
    if not online:
        return None
    found = re.search(r"(?P<a>[\d.,]+)\s*(?P<b>" + MONEY + r")\s+(?:in|zu|nach|sind wie ?viele?)\s+(?P<c>" + MONEY + r")\b", low)
    if found:
        return "exchange_rate", {"amount": found["a"].replace(".", "").replace(",", "."),
                                 "base": found["b"], "target": found["c"]}
    found = re.search(r"\b(?:kurs|wechselkurs|wie steht der)\b.*?\b(?P<c>" + MONEY + r")\b", low)
    if found:
        target = live.CURRENCIES[found["c"]]
        return "exchange_rate", {"amount": "1", "base": "USD" if target == "EUR" else "EUR", "target": target}
    if re.search(r"\b(?:wetter|regnet es|schneit es|wie warm|wie kalt|temperatur|regenschirm|gewitter)\b", low):
        return "weather", {"place": place(q)}
    if re.search(r"\b(?:nachrichten|news|schlagzeilen|neuigkeiten)\b|was gibt es neues|was ist passiert", low):
        found = re.search(r"\b(?:zu|über|aus|von|zum|zur|in|bei)\s+(?:dem |der |den |die |das )?(?P<t>.+)$", q, re.I)
        return "news", {"topic": found["t"] if found else ""}
    found = re.match(r"^(?:wer (?:ist|war|sind|waren)|was (?:ist|war|sind|waren|bedeutet|bedeuten)|"
                     r"erzähl(?:e)? mir (?:etwas |was |alles )?(?:über|von)|was weißt du über|informiere mich über)\s+"
                     r"(?:eigentlich |denn |genau )?(?P<t>.+)$", q, re.I)
    if found and not re.search(PERSONAL + r"|\bunterschied\b|\bsinn des\b", found["t"], re.I) and len(found["t"]) > 2:
        return "wikipedia", {"topic": re.sub(r"^(?:ein|eine|der|die|das|den)\s+", "", found["t"], flags=re.I)}
    return None
