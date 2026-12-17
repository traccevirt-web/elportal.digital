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
        root = ET.fromstring(u.urlopen(req, timeout=30).read())
        for it in root.iter("item"):
            title, link = txt(it.findtext("title")), (it.findtext("link") or "").strip()
            if title and link.startswith("http"):
                rows.append({"title": title[:220], "url": link, "source": name,
                             "date": when(it.findtext("pubDate"))})
            if len(rows) >= MAX_PER_CITY:
                break
    except Exception as e:
        print("ERROR", city, name, e)
    out["cities"][city] = rows
    print(city, name, len(rows))

with open("noticias.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
