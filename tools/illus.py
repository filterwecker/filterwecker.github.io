"""Illustrationen im Filterwecker-Stil als SVG-Dateien (img/ill/*.svg)."""
import os, sys

T, T2, S, S2, INK, LINE, W, BG = "#0f5b66", "#e6f1f1", "#f08a3c", "#fff1e6", "#13232b", "#d9d5cb", "#ffffff", "#faf8f4"

def fridge(x, y, s=1.0):
    # Kühlschrank mit Wasserspender, Ursprung oben links, Breite 150*s, Höhe 250*s
    g = f'<g transform="translate({x} {y}) scale({s})">'
    g += f'<rect x="6" y="244" width="138" height="10" rx="5" fill="{INK}" opacity=".08"/>'
    g += f'<rect x="0" y="0" width="150" height="246" rx="18" fill="{W}" stroke="{INK}" stroke-width="3"/>'
    g += f'<line x1="75" y1="4" x2="75" y2="242" stroke="{INK}" stroke-width="3"/>'
    g += f'<rect x="58" y="70" width="8" height="70" rx="4" fill="{INK}"/><rect x="84" y="70" width="8" height="70" rx="4" fill="{INK}"/>'
    # Spender
    g += f'<rect x="12" y="34" width="44" height="64" rx="10" fill="{T2}" stroke="{T}" stroke-width="2.5"/>'
    g += f'<rect x="28" y="44" width="12" height="10" rx="3" fill="{T}"/>'
    g += f'<path d="M34 62c-4 5-6 8-6 10.5a6 6 0 0 0 12 0C40 70 38 67 34 62z" fill="{T}"/>'
    g += f'<rect x="18" y="84" width="32" height="6" rx="3" fill="{T}" opacity=".35"/>'
    # Füße
    g += f'<rect x="14" y="246" width="16" height="6" rx="3" fill="{INK}"/><rect x="120" y="246" width="16" height="6" rx="3" fill="{INK}"/>'
    return g + "</g>"

def purifier(x, y, s=1.0):
    # Luftreiniger, Breite 110*s, Höhe 200*s
    g = f'<g transform="translate({x} {y}) scale({s})">'
    g += f'<ellipse cx="55" cy="200" rx="52" ry="7" fill="{INK}" opacity=".08"/>'
    g += f'<rect x="0" y="0" width="110" height="198" rx="26" fill="{W}" stroke="{INK}" stroke-width="3"/>'
    g += f'<rect x="14" y="14" width="82" height="22" rx="11" fill="{T2}"/>'
    g += f'<circle cx="34" cy="25" r="5" fill="{T}"/><circle cx="55" cy="25" r="5" fill="{S}"/><circle cx="76" cy="25" r="5" fill="{T}" opacity=".4"/>'
    for r in range(6):
        for c in range(5):
            g += f'<circle cx="{23 + c*16}" cy="{62 + r*20}" r="4" fill="{T}" opacity=".55"/>'
    g += f'<rect x="30" y="182" width="50" height="6" rx="3" fill="{INK}" opacity=".15"/>'
    return g + "</g>"

def airflow(x, y, s=1.0):
    return (f'<g transform="translate({x} {y}) scale({s})" fill="none" stroke="{T}" stroke-width="4" stroke-linecap="round" opacity=".55">'
            f'<path d="M0 30c18-16 36-16 54 0s36 16 54 0"/><path d="M14 58c14-12 28-12 42 0s28 12 42 0" opacity=".7"/></g>')

def clock(x, y, s=1.0):
    return (f'<g transform="translate({x} {y}) scale({s})">'
            f'<path d="M14 14l12 9M86 14l-12 9" stroke="{T}" stroke-width="7" stroke-linecap="round"/>'
            f'<circle cx="50" cy="56" r="40" fill="{T}"/><circle cx="50" cy="56" r="31" fill="{W}"/>'
            f'<path d="M50 34v24l14 9" stroke="{T}" stroke-width="6" fill="none" stroke-linecap="round"/>'
            f'<path d="M28 94l-6 8M72 94l6 8" stroke="{T}" stroke-width="6" stroke-linecap="round"/></g>')

def cal_card(x, y, label, value):
    return (f'<g transform="translate({x} {y})">'
            f'<rect x="4" y="8" width="196" height="96" rx="18" fill="{INK}" opacity=".07"/>'
            f'<rect x="0" y="0" width="196" height="96" rx="18" fill="{W}" stroke="{LINE}" stroke-width="2"/>'
            f'<rect x="16" y="16" width="34" height="34" rx="9" fill="{T2}"/>'
            f'<rect x="23" y="25" width="20" height="18" rx="3" fill="none" stroke="{T}" stroke-width="2.5"/><path d="M23 31h20M28 21v6M38 21v6" stroke="{T}" stroke-width="2.5" stroke-linecap="round"/>'
            f'<text x="62" y="30" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="13" font-weight="600" fill="#5b6b73">{label}</text>'
            f'<text x="62" y="47" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="15" font-weight="800" fill="{INK}">Filter wechseln</text>'
            f'<rect x="16" y="62" width="112" height="22" rx="11" fill="{S}"/>'
            f'<text x="72" y="77.5" text-anchor="middle" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="12.5" font-weight="800" fill="{W}">{value}</text></g>')

def svg(w, h, inner, title):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{title}"><title>{title}</title>{inner}</svg>'

def hero():
    i = f'<circle cx="300" cy="230" r="190" fill="{T2}"/><circle cx="420" cy="90" r="46" fill="{S2}"/>'
    i += fridge(150, 90, 1.0) + purifier(330, 150, 0.95)
    i += clock(392, 44, 0.9)
    i += cal_card(40, 300, "Nächster Termin", "in 6 Monaten")
    return svg(520, 440, i, "Kühlschrank mit Wasserfilter und Luftreiniger mit Erinnerung")

def cat_wasser():
    i = f'<rect width="320" height="200" rx="24" fill="{T2}"/><circle cx="250" cy="60" r="34" fill="{S2}"/>' + fridge(70, 20, 0.66)
    i += f'<g transform="translate(200 70)"><rect x="0" y="0" width="40" height="86" rx="12" fill="{W}" stroke="{INK}" stroke-width="3"/><rect x="6" y="18" width="28" height="44" rx="6" fill="{T}" opacity=".8"/><rect x="12" y="-10" width="16" height="12" rx="3" fill="{INK}"/></g>'
    i += f'<path d="M182 110h-50" stroke="{S}" stroke-width="5" stroke-linecap="round" stroke-dasharray="2 10"/>'
    return svg(320, 200, i, "Kühlschrank-Wasserfilter")

def cat_luft():
    i = f'<rect width="320" height="200" rx="24" fill="{T2}"/><circle cx="70" cy="56" r="30" fill="{S2}"/>' + purifier(120, 24, 0.78) + airflow(214, 46, 0.85)
    i += f'<g transform="translate(40 110)"><rect x="0" y="0" width="62" height="70" rx="10" fill="{W}" stroke="{INK}" stroke-width="3"/>'
    for r in range(4):
        i += f'<path d="M10 {14 + r*14}h42" stroke="{T}" stroke-width="3" opacity=".6"/>'
    i += '</g>'
    return svg(320, 200, i, "Luftreiniger-Filter")

def head(kind):
    i = f'<circle cx="120" cy="120" r="112" fill="{T2}"/><circle cx="200" cy="40" r="26" fill="{S2}"/>'
    i += fridge(62, 22, 0.78) if kind == "wasser" else (purifier(50, 34, 0.86) + airflow(148, 60, 0.7))
    i += clock(170, 150, 0.55)
    return svg(240, 240, i, "Kühlschrank-Wasserfilter" if kind == "wasser" else "Luftreiniger-Filter")

if __name__ == "__main__":
    out = (sys.argv[1] if len(sys.argv) > 1 else "v3") + "/img/ill"
    os.makedirs(out, exist_ok=True)
    for n, f in {"hero": hero, "cat-wasser": cat_wasser, "cat-luft": cat_luft}.items():
        open(f"{out}/{n}.svg", "w").write(f())
    open(f"{out}/head-wasser.svg", "w").write(head("wasser"))
    open(f"{out}/head-luft.svg", "w").write(head("luft"))
    print("ok", os.listdir(out))
