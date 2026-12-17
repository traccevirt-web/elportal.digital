"""Titulares automaticos Portales de Mexico.
Lee RSS publicos de cada ciudad y genera noticias.json con SOLO
titular + enlace + fuente + fecha. No copia notas, resumenes ni fotos:
el clic lleva siempre a la fuente original.
"""
import json, re, html, urllib.request as u, xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

FEEDS = [
    ("ixtapa", "Despertar de la Costa", "https://despertardelacosta.net/feed/"),
    ("ixtapa", "Quadratín Guerrero", "https://guerrero.quadratin.com.mx/feed/"),
    ("acapulco", "El Sol de Acapulco", "https://www.elsoldeacapulco.com.mx/rss.xml"),
    ("lzc", "Gente del Balsas", "https://gentedelbalsas.mx/feed/"),
]
MAX_PER_CITY = 6

def txt(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()

def when(s):
    try:
        return parsedate_to_datetime(s).astimezone(timezone.utc).isoformat()
    except Exception:
        return None

out = {"generated_at": datetime.now(timezone.utc).isoformat(), "cities": {}}
for city, name, url in FEEDS:
    rows = []
    try:
        req = u.Request(url, headers={"User-Agent": "PortalesMX/1.0 (+https://www.elportal.digital)"})
        raw = u.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
        items = []
        try:
            root = ET.fromstring(raw)
            items = [(it.findtext("title"), it.findtext("link"), it.findtext("pubDate")) for it in root.iter("item")]
        except Exception:
            for m in re.finditer(r"<item>(.*?)</item>", raw, re.S):
                b = m.group(1)
                g = lambda t: (re.search(rf"<{t}>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</{t}>", b, re.S) or [None, ""])[1]
                items.append((g("title"), g("link"), g("pubDate")))
        for t, link, pub in items:
            title, link = txt(t), (link or "").strip()
            if title and link.startswith("http"):
                rows.append({"title": title[:220], "url": link, "source": name,
                             "date": when(pub)})
            if len(rows) >= MAX_PER_CITY:
                break
    except Exception as e:
        print("ERROR", city, name, e)
    out["cities"].setdefault(city, []).extend(rows)
    print(city, name, len(rows))
for city in out["cities"]:
    seen, merged = set(), []
    for r in sorted(out["cities"][city], key=lambda x: x.get("date") or "", reverse=True):
        if r["url"] not in seen:
            seen.add(r["url"]); merged.append(r)
    out["cities"][city] = merged[:8]

with open("noticias.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
