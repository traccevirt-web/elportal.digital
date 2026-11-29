"""Noticias automáticas: lee las fuentes activas (tabla sources, RSS/Atom) y publica en articles.
Guarda título + resumen corto + enlace y nombre de la fuente (no copia el artículo completo). Deduplica por source_url."""
import os, json, re, html, urllib.request as u, xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
URL, KEY = os.environ["SUPABASE_URL"].rstrip("/"), os.environ["SUPABASE_SERVICE_KEY"]
H = {"apikey": KEY, "Authorization": "Bearer " + KEY, "Content-Type": "application/json"}
def api(path, method="GET", data=None, extra=None):
    r = u.Request(f"{URL}/rest/v1/{path}", method=method, headers={**H, **(extra or {})}, data=json.dumps(data).encode() if data is not None else None)
    with u.urlopen(r, timeout=30) as f:
        b = f.read(); return json.loads(b) if b else None
def txt(s): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()
def items(xml):
    root = ET.fromstring(xml); ns = {"a": "http://www.w3.org/2005/Atom", "m": "http://search.yahoo.com/mrss/"}
    for it in root.iter("item"):
        img = it.find("m:content", ns); enc = it.find("enclosure")
        yield dict(title=txt(it.findtext("title")), link=(it.findtext("link") or "").strip(), sum=txt(it.findtext("description")),
                   date=it.findtext("pubDate"), img=(img.get("url") if img is not None else enc.get("url") if enc is not None else None))
    for e in root.iter("{http://www.w3.org/2005/Atom}entry"):
        l = e.find("a:link", ns)
        yield dict(title=txt(e.findtext("a:title", namespaces=ns)), link=l.get("href") if l is not None else "", sum=txt(e.findtext("a:summary", namespaces=ns)), date=e.findtext("a:updated", namespaces=ns), img=None)
def when(s):
    try: return parsedate_to_datetime(s).astimezone(timezone.utc).isoformat()
    except Exception: return datetime.now(timezone.utc).isoformat()
for s in api("sources?active=eq.true&kind=eq.rss"):
    try:
        req = u.Request(s["url"], headers={"User-Agent": "PortalesMX/1.0"}); xml = u.urlopen(req, timeout=30).read()
        kws = [k.strip().lower() for k in (s.get("keywords") or "").split(",") if k.strip()]
        rows = []
        for it in list(items(xml))[:15]:
            if not it["title"] or not it["link"]: continue
            if kws and not any(k in (it["title"] + it["sum"]).lower() for k in kws): continue   # filtro por palabras clave de la ciudad
            rows.append(dict(city_id=s["city_id"], category=s["category"], title=it["title"][:300], subtitle=it["sum"][:280], image=it["img"],
                             source_name=s["name"], source_url=it["link"], is_manual=False, priority=0, status="published", published_at=when(it["date"])))
        if rows: api("articles?on_conflict=source_url", "POST", rows, {"Prefer": "resolution=ignore-duplicates"})
        api(f"sources?id=eq.{s['id']}", "PATCH", {"last_run": datetime.now(timezone.utc).isoformat()})
        print(s["name"], len(rows))
    except Exception as e: print("ERROR", s["name"], e)
