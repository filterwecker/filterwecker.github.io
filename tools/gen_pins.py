"""Erzeugt Pin-Bilder (1000x1500) je Filterseite und den Pinterest-RSS-Feed pins.xml.
Aufruf: python3 gen_pins.py <ausgabeordner>   (z. B. v3)
"""
import json, sys, os, re
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
from xml.sax.saxutils import escape
from PIL import Image, ImageDraw, ImageFont

MONATE = {
    "samsung-hafex-exp": (6, True), "samsung-haf-cin-exp": (6, True), "samsung-hafin2-exp": (6, True),
    "lg-lt800p-adq73613401": (6, False), "lg-lt1000p": (6, False), "philips-fy0194": (12, False),
    "levoit-core-300-rf": (6, False), "philips-fy2422": (24, False), "levoit-core-400s-rf": (12, False),
    "bosch-ultraclarity-pro-11032518": (6, False), "xiaomi-smart-air-purifier-4-filter": (6, False),
    "xiaomi-smart-air-purifier-4-lite-filter": (6, False), "xiaomi-smart-air-purifier-4-pro-filter": (6, False),
    "xiaomi-smart-air-purifier-4-compact-filter": (6, False), "dyson-hepa-965432-01": (12, False),
    "liebherr-wasserfilter": (6, False), "winix-filter-a": (12, False), "coway-ap-1512hh-filterset": (12, False),
    "siemens-ultraclarity-11034151": (6, False), "dyson-970341-01": (12, True),
}
def badge(slug):
    m, pruefen = MONATE[slug]
    if pruefen: return "nach Anzeige"
    return "alle 2 Jahre" if m == 24 else ("jährlich" if m == 12 else f"alle {m} Monate")


OUT = sys.argv[1] if len(sys.argv) > 1 else "v3"
BASE = "https://filterwecker.de"
TEAL, SUN, BG, INK = (15, 91, 102), (240, 138, 60), (250, 248, 244), (19, 35, 43)
F = "/usr/share/fonts/opentype/inter/"
def font(w, s): return ImageFont.truetype(F + {"b": "Inter-Bold.otf", "sb": "Inter-SemiBold.otf", "r": "Inter-Regular.otf", "xb": "Inter-ExtraBold.otf"}[w], s)

def wrap(draw, text, fnt, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= maxw: cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def kurz_teil(t, marke=""):
    t = re.sub(r"\s*\(.*?\)", "", t).strip()
    if marke and t.lower().startswith(marke.lower() + " "): t = t[len(marke)+1:]
    return t

LOGO_SVG = '<svg viewBox="0 0 40 40" width="64" height="64"><circle cx="20" cy="22" r="14" fill="#0f5b66"/><path d="M20 12c-4 5-6.5 8.4-6.5 11.2a6.5 6.5 0 0 0 13 0C26.5 20.4 24 17 20 12z" fill="#fff"/><path d="M20 19v5l3 2" stroke="#0f5b66" stroke-width="1.8" fill="none" stroke-linecap="round"/><path d="M8.5 9.5l4 3M31.5 9.5l-4 3" stroke="#0f5b66" stroke-width="2.6" stroke-linecap="round"/></svg>'
ICO = {"Kühlschrank-Wasserfilter": '<svg viewBox="0 0 24 24" width="30" height="30"><path d="M12 3c-3.5 4.4-6 7.8-6 10.8a6 6 0 0 0 12 0C18 10.8 15.5 7.4 12 3z" fill="currentColor"/></svg>',
       "Luftreiniger-Filter": '<svg viewBox="0 0 24 24" width="30" height="30"><path d="M3 9h11a3 3 0 1 0-3-3M3 15h15a3 3 0 1 1-3 3M3 12h8" stroke="currentColor" stroke-width="2.2" fill="none" stroke-linecap="round"/></svg>'}

def pin_html(p):
    import html as H
    e = H.escape
    geraete = e(", ".join(p["geraete"][:3]))
    m, pruefen = MONATE[p["slug"]]
    unter = "Hersteller nennt kein festes Intervall, die Anzeige am Gerät gibt den Takt vor." if pruefen else "Laut Hersteller. Mit Kalender-Erinnerung, damit du es nicht vergisst."
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:I;src:url(file:///usr/share/fonts/opentype/inter/Inter-Regular.otf);font-weight:400}}
@font-face{{font-family:I;src:url(file:///usr/share/fonts/opentype/inter/Inter-SemiBold.otf);font-weight:600}}
@font-face{{font-family:I;src:url(file:///usr/share/fonts/opentype/inter/Inter-Bold.otf);font-weight:700}}
@font-face{{font-family:I;src:url(file:///usr/share/fonts/opentype/inter/Inter-ExtraBold.otf);font-weight:800}}
*{{box-sizing:border-box}}body{{margin:0;width:1000px;height:1500px;font-family:I;color:#13232b;background:#faf8f4;
background-image:radial-gradient(900px 520px at 90% -5%,#d6e9e7 0,transparent 62%);display:flex;flex-direction:column;padding:70px 72px 64px}}
.top{{display:flex;align-items:center;gap:16px;font-weight:800;font-size:40px;letter-spacing:-.01em}}
.pill{{display:inline-flex;align-items:center;gap:12px;background:#e6f1f1;color:#0f5b66;font-weight:700;font-size:30px;border-radius:999px;padding:12px 26px;margin-top:70px;align-self:flex-start}}
.k{{font-size:44px;font-weight:600;color:#5b6b73;margin:40px 0 6px}}
h1{{font-size:{92 if len(p["marke"]+kurz_teil(p["teilenummer"], p["marke"]))<26 else 78}px;line-height:1.04;letter-spacing:-.03em;margin:0;font-weight:800}}
h1 em{{font-style:normal;color:#0f5b66}}
.card{{background:#fff;border:1.5px solid #e3e0d8;border-radius:28px;padding:40px 44px;margin-top:54px;box-shadow:0 10px 30px rgba(19,35,43,.06)}}
.lab{{font-size:26px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#5b6b73}}
.big{{display:inline-block;background:#f08a3c;color:#fff;font-weight:800;font-size:64px;border-radius:999px;padding:10px 40px;margin:16px 0 18px}}
.sub{{font-size:29px;line-height:1.45;color:#3b4b53}}
.fit{{margin-top:26px;font-size:28px;line-height:1.45}}.fit b{{color:#0f5b66}}
.trust{{display:flex;flex-direction:column;gap:14px;margin-top:auto;font-size:30px;font-weight:600}}
.trust span:before{{content:"✓";color:#0f5b66;font-weight:800;margin-right:14px}}
.cta{{margin-top:40px;background:#0f5b66;color:#fff;border-radius:20px;padding:30px 36px;display:flex;justify-content:space-between;align-items:center;font-size:34px;font-weight:700}}
.cta b{{font-weight:800;font-size:38px}}
</style></head><body>
<div class="top">{LOGO_SVG}Filterwecker</div>
<div class="pill">{ICO.get(p["typ"],"")}{e(p["typ"])}</div>
<div class="k">Wann wechseln?</div>
<h1>{e(p["marke"])} <em>{e(kurz_teil(p["teilenummer"], p["marke"]))}</em></h1>
<div class="card"><div class="lab">Wechselintervall</div><div class="big">{e(badge(p["slug"]))}</div><div class="sub">{e(unter)}</div>
<div class="fit"><b>Passt zu:</b> {geraete}</div></div>
<div class="trust"><span>Teilenummer und passende Geräte</span><span>Angaben aus Herstellerquellen</span><span>Erinnerung im Kalender</span></div>
<div class="cta"><span>Alles auf einen Blick</span><b>filterwecker.de</b></div>
</body></html>"""

def render_all(prod, out):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch(); pg = b.new_page(viewport={"width": 1000, "height": 1500})
        for p in prod:
            tmp = f"/tmp/pin_{p['slug']}.html"; open(tmp, "w").write(pin_html(p))
            pg.goto("file://" + tmp); pg.wait_for_timeout(150)
            pg.screenshot(path=f"/tmp/pin_{p['slug']}.png")
            Image.open(f"/tmp/pin_{p['slug']}.png").convert("RGB").save(f"{out}/img/pin/{p['slug']}.jpg", "JPEG", quality=86, optimize=True)
        b.close()

def main():
    prod = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "produkte.json")))
    os.makedirs(f"{OUT}/img/pin", exist_ok=True)
    items = []
    start = datetime(2026, 12, 6, 10, 0, tzinfo=timezone.utc)
    render_all(prod, OUT)
    for i, p in enumerate(prod):
        titel = f"{p['marke']} {kurz_teil(p['teilenummer'], p['marke'])}: wann wechseln? ({badge(p['slug'])})"
        desc = f"{p['kurz']} Passende Geräte, Wechselintervall und Kalender-Erinnerung auf Filterwecker. #Haushalt #Ersatzfilter #{p['marke']}"
        items.append((titel, f"{BASE}/{p['slug']}.html", desc, f"{BASE}/img/pin/{p['slug']}.jpg", start + timedelta(minutes=5*i)))
    rss = ['<?xml version="1.0" encoding="UTF-8"?>', '<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/">', "<channel>",
           "<title>Filterwecker Pins</title>", f"<link>{BASE}/</link>", "<description>Ersatzfilter finden und rechtzeitig wechseln</description>", "<language>de-de</language>"]
    for t, link, desc, img, ts in items:
        rss += ["<item>", f"<title>{escape(t)}</title>", f"<link>{link}</link>", f"<guid isPermaLink=\"false\">pin-{link}</guid>",
                f"<pubDate>{format_datetime(ts)}</pubDate>", f"<description>{escape(desc)}</description>",
                f'<enclosure url="{img}" type="image/jpeg" length="0"/>', f'<media:content url="{img}" medium="image" type="image/jpeg"/>', "</item>"]
    rss += ["</channel>", "</rss>"]
    open(f"{OUT}/pins.xml", "w").write("\n".join(rss))
    print(len(items), "Pins erzeugt")

if __name__ == "__main__":
    main()
