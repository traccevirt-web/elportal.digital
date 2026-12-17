"""Titulares Portales de Mexico: RSS -> noticias.json.

Cada nota: titular + imagen (media RSS u og:image de la nota) + primer
parrafo/resumen breve de la fuente + fuente + fecha + enlace original.
El portal muestra imagen y primer parrafo y abre un lector interno;
la nota completa se lee en la fuente. No se copia la nota completa.
"""
import json, re, html, urllib.request as u
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

FEEDS = [
    # Ixtapa-Zihuatanejo: medio local + estatal filtrado a la ciudad
    ("ixtapa", "Despertar de la Costa", "https://despertardelacosta.net/feed/", None),
    ("ixtapa", "Quadratín Guerrero", "https://guerrero.quadratin.com.mx/feed/", ("ixtapa", "zihuatanejo")),
    # Acapulco: El Sol + El Sur + estatal filtrado a la ciudad
    # Ojo: /rss.xml devuelve la edicion El Sol de Mexico; la de Acapulco es /rss
    ("acapulco", "El Sol de Acapulco", "https://www.elsoldeacapulco.com.mx/rss", ("acapulco", "local")),
    # El Sur de Acapulco: su RSS responde 403 al lector; va como embed Facebook
    ("acapulco", "Quadratín Guerrero", "https://guerrero.quadratin.com.mx/feed/", ("acapulco",)),
    # Lazaro Cardenas: Gente del Balsas + Paco Rivera Noticias
    ("lzc", "Gente del Balsas", "https://gentedelbalsas.mx/feed/", None),
    ("lzc", "Paco Rivera Noticias", "https://pacoriveranoticias.com/feed/", None),
]
MAX_PER_CITY = 8
UA = {"User-Agent": "Mozilla/5.0 (compatible; PortalesMX/1.0; +https://www.elportal.digital)"}

def fetch(url, timeout=30):
    return u.urlopen(u.Request(url, headers=UA), timeout=timeout).read().decode("utf-8", "ignore")

def txt(s):
    s = re.sub(r"The post .*? first appeared on .*", "", s or "", flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()

def first_para(block):
    m = re.search(r"<content:encoded>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</content:encoded>", block, re.S)
    body = m.group(1) if m else ""
    for p in re.findall(r"<p[^>]*>(.*?)</p>", body, re.S):
        t = txt(p)
        if len(t) >= 70 and not t.lower().startswith(("source", "por ")):
            return t
    m = re.search(r"<description>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</description>", block, re.S)
    t = txt(m.group(1)) if m else ""
    return t

def image_of(block, link):
    for pat in (r'<media:content[^>]+url="([^"]+)"', r'<media:thumbnail[^>]+url="([^"]+)"',
                r'<enclosure[^>]+url="([^"]+)"[^>]+type="image', r'<img[^>]+src="([^"]+)"'):
        m = re.search(pat, block)
        if m:
            return html.unescape(m.group(1))
    try:
        page = fetch(link, timeout=20)
        m = re.search(r'property="og:image"[^>]+content="([^"]+)"', page) or \
            re.search(r'content="([^"]+)"[^>]+property="og:image"', page)
        if m:
            return html.unescape(m.group(1))
    except Exception as e:
        print("OG sin imagen", link[:70], e)
    # WordPress sin og:image (Paco Rivera): foto destacada via REST API
    try:
        from urllib.parse import urlparse
        p = urlparse(link)
        slug = p.path.rstrip("/").rsplit("/", 1)[-1]
        api = f"{p.scheme}://{p.netloc}/wp-json/wp/v2/posts?slug={slug}&_embed=1"
        posts = json.loads(fetch(api, timeout=20))
        media = posts[0]["_embedded"]["wp:featuredmedia"][0]
        return media.get("source_url", "")
    except Exception as e:
        print("WP sin imagen", link[:70], e)
    return ""

def when(s):
    try:
        return parsedate_to_datetime(s).astimezone(timezone.utc).isoformat()
    except Exception:
        return None

out = {"generated_at": datetime.now(timezone.utc).isoformat(), "cities": {}}
for city, name, url, keys in FEEDS:
    rows = []
    try:
        # Feeds WordPress dan 10 notas por pagina; con filtro de ciudad
        # (Quadratin estatal) hay que paginar o la ciudad queda en 0-3.
        pages = [url] + [f"{url}?paged={n}" for n in range(2, 6)] \
            if keys and url.endswith("/feed/") else [url]
        blocks = []
        for page_url in pages:
            blocks += re.findall(r"<item>(.*?)</item>", fetch(page_url), re.S)
            if len(blocks) >= 100:
                break
        for block in blocks[:100]:
            g = lambda t: (re.search(rf"<{t}>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</{t}>", block, re.S) or [None, ""])[1]
            title, link = txt(g("title")), txt(g("link"))
            if not title or not link.startswith("http"):
                continue
            cats = " ".join(re.findall(r"<category>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</category>", block, re.S))
            if keys and not any(k in (title + " " + txt(g("description")) + " " + cats).lower() for k in keys):
                continue
            summary = first_para(block)
            if len(summary) > 340:
                summary = summary[:337].rsplit(" ", 1)[0] + "…"
            rows.append({"title": title[:220], "url": link, "source": name,
                         "date": when(g("pubDate")), "image": image_of(block, link),
                         "summary": summary})
            if len(rows) >= MAX_PER_CITY:
                break
    except Exception as e:
        print("ERROR", city, name, e)
    out["cities"].setdefault(city, []).extend(rows)
    print(city, name, len(rows), "con imagen", sum(1 for r in rows if r["image"]))

for city in out["cities"]:
    by_source = {}
    for r in sorted(out["cities"][city], key=lambda x: x.get("date") or "", reverse=True):
        by_source.setdefault(r["source"], []).append(r)
    merged, seen = [], set()
    while len(merged) < 8 and any(by_source.values()):
        for src in list(by_source):
            if by_source[src]:
                r = by_source[src].pop(0)
                if r["url"] not in seen:
                    seen.add(r["url"]); merged.append(r)
    out["cities"][city] = merged[:8]

with open("noticias.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("OK noticias.json")
