"""Vytvorí PDF obchodných podmienok a formulára na odstúpenie (prílohy k potvrdeniu objednávky).
Spúšťa sa samostatne (potrebuje Playwright): python3 src/pdfs.py"""
import os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from legal import terms_html, complaints_html, withdrawal_html  # noqa: E402
from data import SITE  # noqa: E402
from playwright.sync_api import sync_playwright

OUT = os.path.join(os.path.dirname(__file__), "..", "public", "dokumenty")
os.makedirs(OUT, exist_ok=True)
CSS = """@page{size:A4;margin:18mm 18mm 20mm}body{font-family:Helvetica,Arial,sans-serif;font-size:10.5pt;line-height:1.5;color:#111}
h1{font-size:20pt;margin:0 0 4pt}h2{font-size:12pt;margin:16pt 0 6pt}ol,ul{padding-left:18pt}li{margin:3pt 0}a{color:#111}
.head{border-bottom:2pt solid #000;padding-bottom:8pt;margin-bottom:12pt}.muted{color:#555}.note-box,.size-note{color:#555}
form,[hidden],button,.wd,.wd-form{display:none!important}table{border-collapse:collapse;width:100%}td,th{border:1px solid #bbb;padding:6pt;text-align:left;vertical-align:top}
.line{border-bottom:1px solid #999;height:18pt}"""

def doc(title, inner):
    inner = re.sub(r'href="(?!https?:|mailto:|tel:|#)([^"]+)"', lambda m: f'href="{SITE["url"].rstrip("/")}/{m.group(1)}"', inner)
    return f'<!doctype html><html lang="sk"><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="head"><h1>{title}</h1><div class="muted">OFF. Lab · {SITE["company"]}, {SITE["address"]} · {SITE["ids"]}</div></div>{inner}</body></html>'

w = withdrawal_html()
w = w[w.index("<h2>Poučenie o práve na odstúpenie od zmluvy</h2>"):]
docs = {
    "obchodne-podmienky.pdf": doc("Obchodné podmienky", terms_html() + "<h2 style='margin-top:24pt'>Reklamačný poriadok</h2>" + complaints_html()),
    "formular-na-odstupenie-od-zmluvy.pdf": doc("Odstúpenie od zmluvy", w),
}
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page()
    for name, html in docs.items():
        pg.set_content(html)
        pg.pdf(path=os.path.join(OUT, name), format="A4", print_background=True)
        print("  dokumenty/" + name)
    b.close()
