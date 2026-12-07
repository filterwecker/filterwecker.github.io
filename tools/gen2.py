#!/usr/bin/env python3
"""Filterwecker v3: neues Design. produkte.json -> statische Seiten."""
import json, html, os, sys, re

SRC = sys.argv[1]           # Ordner mit produkte.json
OUT = sys.argv[2]           # Ausgabeordner
LIVE = sys.argv[3] if len(sys.argv) > 3 else None  # alter Live-Ordner (impressum/datenschutz-Texte)

def e(s): return html.escape(str(s or ""))

# Erinnerungsabstand in Monaten, und ob es nur eine Pruef-Erinnerung ist (Hersteller nennt kein festes Intervall)
MONATE = {
    "samsung-hafex-exp": (6, True), "samsung-haf-cin-exp": (6, True), "samsung-hafin2-exp": (6, True),
    "lg-lt800p-adq73613401": (6, False), "lg-lt1000p": (6, False), "philips-fy0194": (12, False),
    "levoit-core-300-rf": (6, False), "philips-fy2422": (24, False), "levoit-core-400s-rf": (12, False),
    "bosch-ultraclarity-pro-11032518": (6, False), "xiaomi-smart-air-purifier-4-filter": (6, False),
    "xiaomi-smart-air-purifier-4-lite-filter": (6, False), "xiaomi-smart-air-purifier-4-pro-filter": (6, False),
    "xiaomi-smart-air-purifier-4-compact-filter": (6, False), "dyson-hepa-965432-01": (12, False),
    "liebherr-wasserfilter": (6, False), "winix-filter-a": (6, True), "coway-ap-1512hh-filterset": (12, False),
    "siemens-ultraclarity-11034151": (6, False), "dyson-970341-01": (12, True),
}
def badge(slug):
    m, pruefen = MONATE[slug]
    if pruefen: return "nach Anzeige"
    return "alle 2 Jahre" if m == 24 else ("jährlich" if m == 12 else f"alle {m} Monate")

PRODUKTE_SHOP = [
    ("Bundle Haushalt im Griff", "Alle 4 Vorlagen + Hausakte, 17 Seiten", "7,99 €", True, "https://payhip.com/b/t3uSl", "bundle"),
    ("Wartungsplan Haushaltsgeräte", "Jahresplan, 4 Seiten A4", "3,49 €", False, "https://payhip.com/b/38aEF", "wartungsplan"),
    ("Filterwechsel-Tracker", "Tabelle A4 + Karten A6", "2,49 €", False, "https://payhip.com/b/WuLfC", "tracker"),
    ("Wartungs-Checkliste", "Nach Jahreszeiten, 8 Seiten", "3,99 €", False, "https://payhip.com/b/48AqK", "checkliste"),
    ("Zählerstand-Tracker", "Strom, Gas, Wasser", "2,49 €", False, "https://payhip.com/b/uLalb", "zaehler"),
]
SHOP = "https://payhip.com/filterwecker"
HUBS = {
    "wasser": ("kuehlschrank-wasserfilter-wechseln", "Kühlschrank-Wasserfilter wechseln: alle Intervalle im Überblick", "Kühlschrank-Wasserfilter"),
    "luft": ("luftreiniger-filter-wechseln", "Luftreiniger-Filter wechseln: alle Intervalle im Überblick", "Luftreiniger-Filter"),
}
def katvon(p): return "wasser" if p["typ"].startswith("Kühl") else "luft"

LOGO = """<svg class="logo-mark" viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="22" r="14" fill="var(--teal)"/><path d="M20 12c-4 5-6.5 8.4-6.5 11.2a6.5 6.5 0 0 0 13 0C26.5 20.4 24 17 20 12z" fill="#fff"/><path d="M20 19v5l3 2" stroke="var(--teal)" stroke-width="1.8" fill="none" stroke-linecap="round"/><path d="M8.5 9.5l4 3M31.5 9.5l-4 3" stroke="var(--teal)" stroke-width="2.6" stroke-linecap="round"/></svg>"""

ICON_WASSER = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3c-3.5 4.4-6 7.8-6 10.8a6 6 0 0 0 12 0C18 10.8 15.5 7.4 12 3z" fill="currentColor"/></svg>'
ICON_LUFT = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 9h11a3 3 0 1 0-3-3M3 15h15a3 3 0 1 1-3 3M3 12h8" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round"/></svg>'
ICON_KAL = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="5" width="17" height="15" rx="3" stroke="currentColor" stroke-width="2" fill="none"/><path d="M3.5 10h17M8 3v4M16 3v4" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>'

CSS = r"""
:root{--ink:#13232b;--muted:#5b6b73;--line:#e3e0d8;--bg:#faf8f4;--card:#fff;--teal:#0f5b66;--teal-2:#e6f1f1;--sun:#f08a3c;--sun-2:#fff1e6;--r:16px}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Roboto,Helvetica,Arial,sans-serif;color:var(--ink);background:var(--bg);line-height:1.6;font-size:17px}
a{color:var(--teal)}img,svg{display:block}
.wrap{max-width:1080px;margin:0 auto;padding:0 20px}
.top{position:sticky;top:0;z-index:5;background:rgba(250,248,244,.92);backdrop-filter:saturate(1.4) blur(8px);border-bottom:1px solid var(--line)}
.top .wrap{display:flex;align-items:center;justify-content:space-between;height:64px}
.brand{display:flex;align-items:center;gap:10px;text-decoration:none;color:var(--ink);font-weight:750;font-size:1.15rem;letter-spacing:-.01em}
.logo-mark{width:34px;height:34px}
.nav{display:flex;gap:22px;font-size:.95rem}.nav a{color:var(--ink);text-decoration:none;opacity:.8}.nav a:hover{opacity:1}
.btn{display:inline-flex;align-items:center;gap:8px;border-radius:999px;padding:12px 20px;font-weight:650;text-decoration:none;border:0;cursor:pointer;font-size:1rem;line-height:1.2}
.btn svg{width:18px;height:18px}
.btn-sun{background:var(--sun);color:#fff}.btn-sun:hover{background:#e27a2c}
.btn-ghost{background:#fff;color:var(--teal);border:1.5px solid var(--teal)}.btn-ghost:hover{background:var(--teal-2)}
.btn-teal{background:var(--teal);color:#fff}
.hero{padding:64px 0 40px;background:radial-gradient(1200px 400px at 85% -10%,#dcecea 0,transparent 60%)}
.hero h1{font-size:clamp(2rem,5vw,3.3rem);line-height:1.08;letter-spacing:-.025em;margin:0 0 16px;max-width:16ch}
.hero h1 em{font-style:normal;color:var(--teal)}
.lead{font-size:1.15rem;color:var(--muted);max-width:56ch;margin:0 0 28px}
.search{display:flex;gap:10px;max-width:560px;background:#fff;border:1.5px solid var(--line);border-radius:999px;padding:6px 6px 6px 20px;box-shadow:0 6px 24px rgba(19,35,43,.06)}
.search input{flex:1;border:0;outline:0;font-size:1rem;background:transparent;min-width:0}
.trust{display:flex;flex-wrap:wrap;gap:18px;margin-top:22px;color:var(--muted);font-size:.92rem}
.trust span{display:flex;align-items:center;gap:6px}.trust span:before{content:"✓";color:var(--teal);font-weight:800}
section{padding:36px 0}
h2{font-size:1.6rem;letter-spacing:-.015em;margin:0 0 6px}
.sub{color:var(--muted);margin:0 0 22px}
.cat-head{display:flex;align-items:center;gap:12px;margin:28px 0 14px}
.cat-ico{width:40px;height:40px;border-radius:12px;display:grid;place-items:center;background:var(--teal-2);color:var(--teal)}.cat-ico svg{width:22px;height:22px}
.cat-head h3{margin:0;font-size:1.2rem}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:14px}@media (max-width:600px){.grid{grid-template-columns:1fr 1fr;gap:10px}.card{padding:14px}.card .part{font-size:.95rem}}
.card{display:flex;flex-direction:column;gap:6px;background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:18px;text-decoration:none;color:var(--ink);transition:transform .15s,box-shadow .15s,border-color .15s}
.card:hover{transform:translateY(-2px);box-shadow:0 10px 28px rgba(19,35,43,.08);border-color:#cfd9d9}
.card .brandname{font-size:.8rem;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);font-weight:650}
.card .part{font-weight:700;font-size:1.05rem;line-height:1.3}
.pill{align-self:flex-start;margin-top:auto;font-size:.8rem;font-weight:650;padding:4px 10px;border-radius:999px;background:var(--sun-2);color:#a14f12}
.pill.teal{background:var(--teal-2);color:var(--teal)}
.steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px;counter-reset:s}
.step{background:#fff;border:1px solid var(--line);border-radius:var(--r);padding:22px}
.step b{display:block;font-size:1.05rem;margin-bottom:4px}
.step:before{counter-increment:s;content:counter(s);display:grid;place-items:center;width:32px;height:32px;border-radius:50%;background:var(--teal);color:#fff;font-weight:800;margin-bottom:12px}
.step p{margin:0;color:var(--muted)}
.shop{background:var(--teal);color:#fff;border-radius:24px;padding:36px;display:grid;grid-template-columns:1.1fr 1fr;gap:28px;align-items:center}
.shop h2{color:#fff}.shop .sub{color:#cfe3e3}
.shop ul{list-style:none;margin:0;padding:0;display:grid;gap:8px}
.shop li{display:flex;justify-content:space-between;gap:12px;background:rgba(255,255,255,.08);border-radius:12px;padding:10px 14px}
.shop li small{display:block;color:#cfe3e3}
.shop li.hl{background:var(--sun);}.shop li.hl small{color:#fff3e8}
.price{font-weight:750;white-space:nowrap}
footer{margin-top:40px;border-top:1px solid var(--line);padding:28px 0 40px;color:var(--muted);font-size:.9rem}
footer .wrap{display:flex;flex-wrap:wrap;justify-content:space-between;gap:16px}
footer a{color:var(--muted)}
.crumb{font-size:.88rem;color:var(--muted);padding-top:22px}.crumb a{color:var(--muted)}
.hero-grid{display:grid;grid-template-columns:1.15fr .85fr;gap:28px;align-items:center}.hero-ill{width:100%;height:auto;max-width:460px;justify-self:end}
.cat-banner{display:flex;align-items:center;gap:20px;margin:34px 0 16px;background:var(--card);border:1px solid var(--line);border-radius:20px;padding:12px 22px 12px 12px}
.cat-banner img{width:168px;height:auto;border-radius:14px;flex:none}.cat-banner h3{margin:0 0 4px;font-size:1.3rem}.cat-banner p{margin:0;color:var(--muted);font-size:.95rem}
.grid>*{min-width:0}.card .part,.card .brandname{overflow-wrap:anywhere}
.ph-wrap{display:flex;gap:28px;align-items:center;justify-content:space-between}.ph-ill{width:150px;height:150px;flex:none}
@media (max-width:860px){.hero-grid{grid-template-columns:1fr}.hero-ill{max-width:240px;justify-self:center;margin-top:4px}}
@media (max-width:600px){.ph-ill{display:none}.cat-banner img{width:112px}.cat-banner{gap:14px;padding:10px 14px 10px 10px}}
.page-head{padding:14px 0 6px}
.page-head h1{font-size:clamp(1.7rem,4vw,2.5rem);line-height:1.12;letter-spacing:-.02em;margin:6px 0 12px}
.layout{display:grid;grid-template-columns:1fr 340px;gap:28px;align-items:start;padding-bottom:10px}
.facts{position:sticky;top:84px;background:#fff;border:1px solid var(--line);border-radius:20px;padding:22px;box-shadow:0 8px 30px rgba(19,35,43,.06)}
.facts .big{font-size:1.6rem;font-weight:800;color:var(--teal);line-height:1.15;margin:2px 0 10px}
.facts dl{margin:0 0 16px;display:grid;grid-template-columns:auto 1fr;gap:6px 12px;font-size:.92rem}
.facts dt{color:var(--muted)}.facts dd{margin:0;font-weight:600}
.facts .btn{width:100%;justify-content:center;margin-top:8px}
.facts .note{font-size:.82rem;color:var(--muted);margin:10px 0 0}
.block{background:#fff;border:1px solid var(--line);border-radius:var(--r);padding:22px 24px;margin-bottom:16px}
.block h2{font-size:1.2rem;margin-bottom:10px}
.block ul{margin:0;padding-left:20px}.block p{margin:0}
.callout{background:var(--sun-2);border:1px solid #f6d3b8;border-radius:var(--r);padding:18px 20px;margin-bottom:16px}
.callout b{color:#a14f12}
details{background:#fff;border:1px solid var(--line);border-radius:var(--r);padding:14px 20px;margin-bottom:16px;font-size:.9rem}
details summary{cursor:pointer;font-weight:650}
details ul{padding-left:18px;word-break:break-all}
.legal{max-width:760px;padding:30px 0}.legal h1{font-size:2rem;letter-spacing:-.02em}
.mini-shop{display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap;background:var(--teal-2);border-radius:var(--r);padding:18px 22px;margin-bottom:16px}
.mini-shop p{margin:0}
.shophead{display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap;margin-bottom:18px}.shophead .sub{margin:0}
.prods{display:grid;grid-template-columns:repeat(5,1fr);gap:14px}
.prod{display:flex;flex-direction:column;background:#fff;border:1px solid var(--line);border-radius:var(--r);overflow:hidden;text-decoration:none;color:var(--ink);transition:transform .15s,box-shadow .15s}
.prod:hover{transform:translateY(-2px);box-shadow:0 10px 28px rgba(19,35,43,.08)}
.prod img{width:100%;height:auto;aspect-ratio:1;object-fit:cover;background:#eef3f4}
.prod .pn{font-weight:700;padding:12px 14px 0;line-height:1.3}.prod .ps{color:var(--muted);font-size:.85rem;padding:2px 14px 0}
.prod .pp{padding:8px 14px 14px;margin-top:auto;font-weight:800;color:var(--teal)}.prod .pp em{font-style:normal;font-size:.75rem;background:var(--sun);color:#fff;border-radius:999px;padding:2px 8px;margin-left:6px;font-weight:700}
.prod.hl{border:2px solid var(--sun)}
.mini-shop img{width:72px;height:72px;border-radius:10px}
.empty{display:none;color:var(--muted);padding:12px 0}
@media (max-width:960px){.prods{grid-template-columns:repeat(2,1fr)}.prods .hl{grid-column:1/-1}}
.tbl{background:#fff;border:1px solid var(--line);border-radius:var(--r);overflow:hidden;margin-bottom:16px}
.tr{display:grid;grid-template-columns:1.1fr 1fr 2.2fr;gap:14px;padding:14px 20px;border-top:1px solid var(--line);align-items:start;text-decoration:none;color:var(--ink)}
.tr:first-child{border-top:0}.tr.th{background:var(--teal-2);font-weight:700;font-size:.85rem;color:var(--teal);text-transform:uppercase;letter-spacing:.05em}
a.tr:hover{background:#fbfaf7}.tr .m{font-weight:700;line-height:1.3}.tr .m small{display:block;font-weight:600;color:var(--muted);font-size:.8rem;text-transform:uppercase;letter-spacing:.06em}
.tr .h{color:var(--muted);font-size:.92rem;line-height:1.5}.tr .pill{margin-top:0}
.hub-link{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;background:#fff;border:1px dashed #cfd9d9;border-radius:var(--r);padding:14px 20px;margin-bottom:16px;text-decoration:none;color:var(--ink)}
.hub-link b{color:var(--teal)}.cat-more{margin:12px 0 0;font-size:.95rem}
@media (max-width:640px){.tr{grid-template-columns:1fr auto}.tr .h{grid-column:1/-1}.tr.th{display:none}}
@media (max-width:860px){.layout{grid-template-columns:1fr}.facts{position:static;order:-1}.shop{grid-template-columns:1fr;padding:26px}.nav{display:none}.hero{padding:40px 0 28px}}
"""

JS = r"""<script>
function fwPad(n){return String(n).padStart(2,'0')}
function fwDate(d){return d.getFullYear()+fwPad(d.getMonth()+1)+fwPad(d.getDate())}
function fwStart(m){var d=new Date();d.setMonth(d.getMonth()+m);return d}
function fwIcs(el){var m=+el.dataset.m,t=el.dataset.t,s=fwStart(m),e=new Date(s);e.setDate(e.getDate()+1);
var ics=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Filterwecker//DE','BEGIN:VEVENT','UID:'+Date.now()+'@filterwecker.de','DTSTAMP:'+fwDate(new Date())+'T000000Z','DTSTART;VALUE=DATE:'+fwDate(s),'DTEND;VALUE=DATE:'+fwDate(e),'RRULE:FREQ=MONTHLY;INTERVAL='+m,'SUMMARY:'+t,'DESCRIPTION:Infos zum Filter: '+location.href,'BEGIN:VALARM','ACTION:DISPLAY','DESCRIPTION:'+t,'TRIGGER:PT9H','END:VALARM','END:VEVENT','END:VCALENDAR'].join('\r\n');
var a=document.createElement('a');a.href=URL.createObjectURL(new Blob([ics],{type:'text/calendar'}));a.download='filterwechsel.ics';a.click();return false}
function fwGcal(el){var m=+el.dataset.m,t=el.dataset.t,s=fwStart(m),e=new Date(s);e.setDate(e.getDate()+1);
el.href='https://calendar.google.com/calendar/render?action=TEMPLATE&text='+encodeURIComponent(t)+'&dates='+fwDate(s)+'/'+fwDate(e)+'&details='+encodeURIComponent('Infos zum Filter: '+location.href)+'&recur='+encodeURIComponent('RRULE:FREQ=MONTHLY;INTERVAL='+m);return true}
</script>"""

SEARCH_JS = r"""<script>
(function(){var i=document.getElementById('q');if(!i)return;i.addEventListener('input',function(){var q=i.value.trim().toLowerCase(),n=0;
document.querySelectorAll('.card[data-k]').forEach(function(c){var on=!q||c.dataset.k.indexOf(q)>-1;c.style.display=on?'':'none';if(on)n++});
document.querySelectorAll('.cat').forEach(function(s){var v=[].some.call(s.querySelectorAll('.card'),function(c){return c.style.display!=='none'});s.style.display=v?'':'none'});
document.getElementById('empty').style.display=n?'none':'block'});
document.getElementById('qf').addEventListener('submit',function(ev){ev.preventDefault();var f=document.querySelector('.card[data-k]:not([style*="none"])');if(f)location.href=f.href})})();
</script>"""

FUSS_WERBUNG = "Mit * markierte Links sind Werbelinks. Kaufst du darüber, erhalten wir eine Provision, der Preis für dich bleibt gleich. Als Amazon-Partner verdienen wir an qualifizierten Verkäufen. Markennamen dienen nur der Beschreibung der Passform."
FUSS_OHNE = "Diese Seite enthält keine Werbelinks. Auf den Filterseiten sind Werbelinks mit * gekennzeichnet; als Amazon-Partner verdienen wir an qualifizierten Verkäufen. Markennamen dienen nur der Beschreibung der Passform."

def page(title, desc, body, slug, extra=""):
    canon = f"https://filterwecker.de/{slug}"
    return f"""<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{canon}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{canon}"><meta property="og:type" content="website"><meta property="og:image" content="https://filterwecker.de/img/og.jpg"><meta property="og:locale" content="de_DE"><meta name="p:domain_verify" content="8929e760280973e5d20b1838e9dff5ba"><meta name="theme-color" content="#0f5b66"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/fw.css?v=1"></head><body>
<header class="top"><div class="wrap"><a class="brand" href="/">{LOGO}Filterwecker</a><nav class="nav"><a href="/#wasser">Wasserfilter</a><a href="/#luft">Luftreiniger</a><a href="/#so-gehts">So geht's</a><a href="/#vorlagen">Vorlagen</a></nav></div></header>
<main>{body}</main>
<footer><div class="wrap"><div><strong style="color:var(--ink)">Filterwecker</strong><br>Ersatzfilter finden. Wechsel nie mehr vergessen.</div><div><a href="/impressum.html">Impressum</a> · <a href="/datenschutz.html">Datenschutz</a><br><small>{FUSS_WERBUNG if 'rel="sponsored' in body else FUSS_OHNE}</small></div></div></footer>
{extra}<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "be6077568eab44408e465a06b8785325"}}'></script><!-- End Cloudflare Web Analytics --></body></html>"""

def card(p):
    m, pruefen = MONATE[p["slug"]]
    k = " ".join([p["marke"], p["teilenummer"], " ".join(p["geraete"]), p["typ"]]).lower()
    teil = p["teilenummer"]
    return (f'<a class="card" href="/{e(p["slug"])}.html" data-k="{e(k)}"><span class="brandname">{e(p["marke"])}</span>'
            f'<span class="part">{e(teil)}</span><span class="pill{" teal" if pruefen else ""}">{badge(p["slug"])}</span></a>')

def index(data):
    wasser = [p for p in data if p["typ"].startswith("Kühlschrank")]
    luft = [p for p in data if p["typ"].startswith("Luft")]
    shop_items = "".join(f'<a class="prod{" hl" if hl else ""}" href="{u}"><img src="/img/{img}.jpg" alt="{e(n)}" width="600" height="600" loading="lazy"><span class="pn">{e(n)}</span><span class="ps">{e(sub)}</span><span class="pp">{e(pr)}{" <em>Spar-Paket</em>" if hl else ""}</span></a>' for n, sub, pr, hl, u, img in PRODUKTE_SHOP)
    body = f"""
<section class="hero"><div class="wrap hero-grid"><div>
<h1>Der richtige Filter. <em>Zur richtigen Zeit.</em></h1>
<p class="lead">Finde den passenden Ersatzfilter für deinen Kühlschrank oder Luftreiniger, mit Wechselintervall laut Hersteller. Und lass dich per Kalender erinnern, wenn er fällig ist.</p>
<form class="search" id="qf" role="search"><input id="q" type="search" placeholder="Marke, Modell oder Teilenummer, z. B. Philips FY2422" aria-label="Filter suchen"><button class="btn btn-teal" type="submit">Finden</button></form>
<div class="trust"><span>Angaben laut Hersteller</span><span>Kostenlose Kalender-Erinnerung</span><span>Kein Konto, keine Daten</span></div>
</div><img class="hero-ill" src="/img/ill/hero.svg" alt="" width="520" height="440"></div></section>
<section><div class="wrap">
<h2>Filter nach Gerät</h2><p class="sub">{len(data)} Ersatzfilter mit Passform, Wechselintervall und Anleitung.</p>
<p class="empty" id="empty">Dazu haben wir noch keine Seite. Schreib uns an <a href="mailto:hallo@filterwecker.de">hallo@filterwecker.de</a>, dann ergänzen wir den Filter.</p>
<div class="cat" id="wasser"><div class="cat-banner"><img src="/img/ill/cat-wasser.svg" alt="" width="320" height="200" loading="lazy"><div><h3>Kühlschrank-Wasserfilter</h3><p>{len(wasser)} Wasserfilter für Kühlschränke mit Wasser- und Eisspender</p></div></div><div class="grid">{''.join(card(p) for p in wasser)}</div><p class="cat-more"><a href="/{HUBS['wasser'][0]}.html">Alle Wasserfilter-Intervalle als Tabelle →</a></p></div>
<div class="cat" id="luft"><div class="cat-banner"><img src="/img/ill/cat-luft.svg" alt="" width="320" height="200" loading="lazy"><div><h3>Luftreiniger-Filter</h3><p>{len(luft)} HEPA- und Aktivkohlefilter für gängige Luftreiniger</p></div></div><div class="grid">{''.join(card(p) for p in luft)}</div><p class="cat-more"><a href="/{HUBS['luft'][0]}.html">Alle Luftreiniger-Intervalle als Tabelle →</a></p></div>
</div></section>
<section id="so-gehts"><div class="wrap"><h2>So funktioniert's</h2><p class="sub">In einer Minute erledigt, und dann musst du nie wieder daran denken.</p>
<div class="steps"><div class="step"><b>Filter finden</b><p>Gerät oder Teilenummer suchen und Passform prüfen.</p></div>
<div class="step"><b>Wechseln</b><p>Kurze Anleitung und Intervall laut Hersteller auf jeder Seite.</p></div>
<div class="step"><b>Erinnern lassen</b><p>Ein Klick, und der nächste Wechsel steht in deinem Kalender. Wiederholt sich automatisch.</p></div></div></div></section>
<section id="vorlagen"><div class="wrap"><div class="shophead"><div><h2>Haushalt im Griff, auf Papier</h2><p class="sub">Unsere Vorlagen zum Ausdrucken: alle Wartungstermine im Haushalt auf einen Blick. Sofort als PDF, beliebig oft ausdrucken.</p></div><a class="btn btn-ghost" href="{SHOP}">Alle Vorlagen</a></div><div class="prods">{shop_items}</div></div></section>
"""
    return page("Filterwecker: Ersatzfilter finden und rechtzeitig wechseln", "Passende Ersatzfilter für Kühlschrank-Wasserfilter und Luftreiniger, mit Wechselintervall laut Hersteller und kostenloser Kalender-Erinnerung.", body, "", SEARCH_JS + '<script type="application/ld+json">{"@context":"https://schema.org","@type":"WebSite","name":"Filterwecker","url":"https://filterwecker.de/"}</script>')

def filterseite(p):
    m, pruefen = MONATE[p["slug"]]
    name = f'{p["marke"]} {p["teilenummer"]}'
    t = e(f"Filter prüfen: {name}" if pruefen else f"Filterwechsel: {name}")
    geraete = "".join(f"<li>{e(g)}</li>" for g in p["geraete"])
    alt = "".join(f"<li>{e(a)}</li>" for a in p.get("kompatibel", []))
    shops = "".join(f'<li><a href="{e(s["url"])}" rel="sponsored nofollow">{e(s["name"])}*</a></li>' for s in p.get("shops", []))
    quellen = "".join(f'<li><a href="{e(q)}" rel="nofollow">{e(q)}</a></li>' for q in p["quellen"])
    was = f"Erinnerung in {m} Monaten: prüfen, ob die Filteranzeige den Wechsel meldet." if pruefen else f"Erinnerung in {m} Monaten, danach automatisch alle {m} Monate."
    kauf = (f'<div class="block buy"><h2>Hier bekommst du ihn</h2><p>Vergleiche Preise und achte auf die genaue Teilenummer <strong>{e(p["teilenummer"])}</strong>.</p>' + ''.join(f'<a class="btn btn-sun" href="{e(s["url"])}" rel="sponsored nofollow noopener" target="_blank">{e(s["name"])}*</a>' for s in p.get("shops", [])) + '<p class="note" style="margin-top:10px;font-size:.82rem;color:var(--muted)">* Werbelink. Als Amazon-Partner verdienen wir an qualifizierten Verkäufen.</p></div>') if p.get("shops") else ""
    body = f"""
<div class="wrap"><div class="crumb"><a href="/">Start</a> › <a href="/#{'wasser' if p['typ'].startswith('Kühl') else 'luft'}">{e(p['typ'])}</a> › {e(name)}</div>
<div class="page-head ph-wrap"><div><span class="pill{' teal' if pruefen else ''}">{e(p['typ'])}</span><h1>{e(name)}: passender Ersatzfilter und Wechselintervall</h1><p class="lead" style="margin-bottom:8px">{e(p['kurz'])}</p></div><img class="ph-ill" src="/img/ill/head-{'wasser' if p['typ'].startswith('Kühl') else 'luft'}.svg" alt="" width="240" height="240"></div>
<div class="layout"><div>
<div class="callout"><b>Wechseln:</b> {e(p['intervall'])}</div>
<div class="block"><h2>Passt in diese Geräte</h2><ul>{geraete}</ul></div>
{kauf}
<div class="block"><h2>Original oder kompatibel?</h2><p>{e(p.get('original_vs_kompatibel',''))}</p>{('<ul style="margin-top:10px">'+alt+'</ul>') if alt else ''}</div>
<div class="block"><h2>So wechselst du den Filter</h2><p>{e(p.get('anleitung',''))}</p></div>
<div class="mini-shop"><img src="/img/tracker.jpg" alt="Filterwechsel-Tracker" width="72" height="72" loading="lazy"><p style="flex:1;min-width:200px"><strong>Alle Filter im Blick:</strong> Filterwechsel-Tracker zum Ausdrucken, Tabelle A4 und Karten A6. Sofort als PDF, 2,49 €.</p><a class="btn btn-ghost" href="https://payhip.com/b/WuLfC">Ansehen</a></div>
<a class="hub-link" href="/{HUBS[katvon(p)][0]}.html"><span>Mehrere Geräte im Haushalt?</span><b>Alle {e(HUBS[katvon(p)][2])} mit Wechselintervall →</b></a>
<details><summary>Quellen und Stand</summary><ul>{quellen}</ul><p>Stand: {e(p['stand'])}. Markennamen nur zur Beschreibung der Passform, keine Verbindung zum Hersteller.</p></details>
</div>
<aside class="facts"><div style="color:var(--muted);font-size:.9rem">Nächster Wechsel</div><div class="big">{badge(p['slug'])}</div>
<dl><dt>Marke</dt><dd>{e(p['marke'])}</dd><dt>Teil</dt><dd>{e(p['teilenummer'])}</dd><dt>Art</dt><dd>{e(p['typ'])}</dd></dl>
{('<a class="btn btn-teal" href="'+e(p["shops"][0]["url"])+'" rel="sponsored nofollow noopener" target="_blank">Ersatzfilter bei Amazon*</a>') if p.get("shops") else ''}
<a href="#" class="btn btn-sun" data-m="{m}" data-t="{t}" onclick="return fwIcs(this)">{ICON_KAL}In meinen Kalender</a>
<a href="#" class="btn btn-ghost" target="_blank" rel="noopener" data-m="{m}" data-t="{t}" onclick="return fwGcal(this)">In Google Kalender</a>
<p class="note">{e(was)} Funktioniert mit iPhone, Outlook und Google. Es werden keine Daten an uns übertragen.</p></aside>
</div></div>"""
    cat = 'wasser' if p['typ'].startswith('Kühl') else 'luft'
    ld = json.dumps({"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":1,"name":"Start","item":"https://filterwecker.de/"},
        {"@type":"ListItem","position":2,"name":p['typ'],"item":f"https://filterwecker.de/#{cat}"},
        {"@type":"ListItem","position":3,"name":name,"item":f"https://filterwecker.de/{p['slug']}.html"}]}, ensure_ascii=False)
    return page(f"{name} Ersatzfilter: Passform und Wechselintervall | Filterwecker", p["kurz"][:155], body, p["slug"] + ".html", JS + f'<script type="application/ld+json">{ld}</script>')

def uebersicht(data, kat):
    slug, h1, label = HUBS[kat]
    ps = sorted([p for p in data if katvon(p) == kat], key=lambda p: (p["marke"], p["teilenummer"]))
    fest = [p for p in ps if not MONATE[p["slug"]][1]]
    anz = [p for p in ps if MONATE[p["slug"]][1]]
    rows = "".join(f'<a class="tr" href="/{e(p["slug"])}.html"><span class="m"><small>{e(p["marke"])}</small>{e(p["teilenummer"])}{(\'<small style="text-transform:none;letter-spacing:0">\'+e(p["teil_hinweis"])+\'</small>\') if p.get("teil_hinweis") else ""}</span><span><span class="pill{" teal" if MONATE[p["slug"]][1] else ""}">{badge(p["slug"])}</span></span><span class="h">{e(p["intervall"])}</span></a>' for p in ps)
    marken = sorted(set(p["marke"] for p in ps))
    intro = ("Wie oft der Wasserfilter im Kühlschrank gewechselt werden muss, legt jeder Hersteller selbst fest. Manche nennen feste Monate, andere richten sich nach der Filteranzeige oder der Literleistung." if kat == "wasser"
             else "Wie oft der Filter im Luftreiniger gewechselt werden muss, hängt vom Gerät ab. Die Hersteller nennen Richtwerte in Monaten, viele Geräte melden den Wechsel zusätzlich über eine Filteranzeige.")
    andere = "luft" if kat == "wasser" else "wasser"
    body = f"""
<div class="wrap"><div class="crumb"><a href="/">Start</a> › <a href="/#{kat}">{e(label)}</a> › Wechselintervalle</div>
<div class="page-head ph-wrap"><div><span class="pill teal">{len(ps)} Filter · {len(marken)} Marken</span><h1>{e(h1)}</h1><p class="lead" style="margin-bottom:8px">{e(intro)} Hier stehen die Angaben für alle {e(label)} auf Filterwecker, jeweils mit Quelle auf der Filterseite.</p></div><img class="ph-ill" src="/img/ill/head-{kat}.svg" alt="" width="240" height="240"></div>
<div class="callout"><b>Kurz gesagt:</b> {len(fest)} der {len(ps)} Filter haben laut Hersteller ein festes Intervall{(", bei " + str(len(anz)) + " gibt die Anzeige am Gerät den Takt vor") if anz else ""}. Tipp: Auf jeder Filterseite trägst du den nächsten Wechsel mit einem Klick in deinen Kalender ein.</div>
<div class="tbl"><div class="tr th"><span>Filter</span><span>Intervall</span><span>Angabe des Herstellers</span></div>{rows}</div>
<div class="mini-shop"><img src="/img/tracker.jpg" alt="Filterwechsel-Tracker" width="72" height="72" loading="lazy"><p style="flex:1;min-width:200px"><strong>Mehrere Filter im Haushalt?</strong> Mit dem Filterwechsel-Tracker zum Ausdrucken hast du alle Termine auf einem Blatt. Tabelle A4 und Karten A6, sofort als PDF, 2,49 €.</p><a class="btn btn-ghost" href="https://payhip.com/b/WuLfC">Ansehen</a></div>
<div class="block"><h2>So nutzt du die Übersicht</h2><ul><li>Teilenummer am alten Filter oder im Handbuch des Geräts ablesen.</li><li>In der Tabelle auf den Filter tippen: Dort stehen passende Geräte, Hinweise zu Original und Nachbau sowie die Quelle des Herstellers.</li><li>Auf der Filterseite die Kalender-Erinnerung setzen, dann meldet sich dein Kalender, wenn der Wechsel fällig ist.</li></ul></div>
<a class="hub-link" href="/{HUBS[andere][0]}.html"><span>Auch einen {"Luftreiniger" if andere == "luft" else "Kühlschrank mit Wasserspender"}?</span><b>{e(HUBS[andere][1].split(":")[0])}: Übersicht →</b></a>
<p class="note" style="font-size:.85rem;color:var(--muted)">Angaben laut Herstellerquellen, Stand siehe jeweilige Filterseite. Markennamen dienen nur der Beschreibung der Passform, keine Verbindung zu den Herstellern.</p>
</div>"""
    ld = [{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":1,"name":"Start","item":"https://filterwecker.de/"},
        {"@type":"ListItem","position":2,"name":label,"item":f"https://filterwecker.de/#{kat}"},
        {"@type":"ListItem","position":3,"name":"Wechselintervalle","item":f"https://filterwecker.de/{slug}.html"}]},
        {"@context":"https://schema.org","@type":"ItemList","name":h1,"itemListElement":[{"@type":"ListItem","position":i+1,"url":f"https://filterwecker.de/{p['slug']}.html","name":f"{p['marke']} {p['teilenummer']}"} for i, p in enumerate(ps)]}]
    desc = f"Wie oft {label} wechseln? Intervalle laut Hersteller für {', '.join(marken[:6])} und mehr, mit Teilenummer und kostenloser Kalender-Erinnerung."
    return page(f"{h1.split(':')[0]}: wie oft? Intervalle aller Modelle | Filterwecker", desc[:158], body, slug + ".html", f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>')

def legal(slug, live_dir):
    s = open(os.path.join(live_dir, slug + ".html"), encoding="utf-8").read()
    inner = re.search(r"<main>(.*)</main>", s, re.S).group(1)
    title = re.search(r"<h1>(.*?)</h1>", inner).group(1)
    return page(f"{title} | Filterwecker", f"{title} Filterwecker", f'<div class="wrap legal">{inner}</div>', slug + ".html")

FAV = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40"><circle cx="20" cy="22" r="14" fill="#0f5b66"/><path d="M20 12c-4 5-6.5 8.4-6.5 11.2a6.5 6.5 0 0 0 13 0C26.5 20.4 24 17 20 12z" fill="#fff"/><path d="M8.5 9.5l4 3M31.5 9.5l-4 3" stroke="#0f5b66" stroke-width="2.6" stroke-linecap="round"/></svg>'

data = json.load(open(os.path.join(SRC, "produkte.json"), encoding="utf-8"))
os.makedirs(OUT, exist_ok=True)
for p in data:
    open(os.path.join(OUT, p["slug"] + ".html"), "w", encoding="utf-8").write(filterseite(p))
open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(index(data))
for kat in HUBS:
    open(os.path.join(OUT, HUBS[kat][0] + ".html"), "w", encoding="utf-8").write(uebersicht(data, kat))
for k in ("impressum", "datenschutz"):
    open(os.path.join(OUT, k + ".html"), "w", encoding="utf-8").write(legal(k, LIVE))
open(os.path.join(OUT, "favicon.svg"), "w").write(FAV)
open(os.path.join(OUT, "fw.css"), "w", encoding="utf-8").write(CSS.strip() + "\n")
print("ok", len(data))
