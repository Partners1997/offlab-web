#!/usr/bin/env python3
"""Zostaví web OFF. Lab do priečinka public/.  Spusti: python3 src/build.py"""
import json
import re
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from data import RUBY_SPECS, RUBY_COMMON, REALIZACIE, REALIZACIE_KAT, RUBY_ITEMS, SITE, PRODUCTS, FROSTBOX_MODELS, ORDER_OPTIONS, art, LINE_ART, SHOP, VAT_RATE  # noqa: E402
from legal import terms_html, complaints_html, withdrawal_html  # noqa: E402
from blog import load_posts, blog_index, blog_post  # noqa: E402
from wavelengths import wavelength_chart  # noqa: E402
from layout import (clean_path, _v, page, cta_band, insta, dot, ARROW, PLUS, ICON_CHECK, ICON_PIN, ICON_CLOCK)  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "public")



def photo(name, alt, sizes="(max-width: 760px) 100vw, 50vw", cls="photo", eager=False, priority=False):
    return (f'<picture class="{cls}"><source type="image/webp" srcset="assets/img/{name}-700.webp 700w, assets/img/{name}-1200.webp 1200w" sizes="{sizes}">'
            f'<img src="assets/img/{name}-1200.jpg" srcset="assets/img/{name}-700.jpg 700w, assets/img/{name}-1200.jpg 1200w" sizes="{sizes}" alt="{alt}" width="1200" height="1200"'
            f'{" fetchpriority=\"high\"" if priority else ""}{"" if eager else " loading=\"lazy\""} decoding="async"></picture>')


def gallery_tiles(items, n=4):
    """Dlaždice pod hlavnou fotkou produktu, doplnené prázdnymi do párneho počtu (min. n)."""
    out = ""
    for name, alt in items:
        try:
            from PIL import Image as _I
            _w, _h = _I.open(f"public/assets/img/{name}-700.jpg").size
        except Exception:
            _w, _h = 3, 4
        land = " land" if _w > _h else ""
        out += (f'<a class="ph g{land}" href="assets/img/{name}-1200.jpg" data-lightbox aria-label="Zväčšiť: {alt}">'
                f'<picture><source type="image/webp" srcset="assets/img/{name}-700.webp"><img src="assets/img/{name}-700.jpg" alt="{alt}" width="{_w}" height="{_h}" loading="lazy" decoding="async"></picture></a>')
    pad = max(n, len(items) + len(items) % 2) - len(items)
    return out + '<div class="ph" aria-hidden="true"></div>' * pad


DELIVERY_DAYS = {"parcel": ((0, 2), (1, 3)), "install": ((1, 14), (1, 3))}


def _delivery_time(dlv):
    """Čas vybavenia a prepravy v pracovných dňoch pre Google (shippingDetails.deliveryTime)."""
    (h0, h1), (t0, t1) = DELIVERY_DAYS.get(dlv, DELIVERY_DAYS["parcel"])
    return {"@type": "ShippingDeliveryTime",
            "handlingTime": {"@type": "QuantitativeValue", "minValue": h0, "maxValue": h1, "unitCode": "DAY"},
            "transitTime": {"@type": "QuantitativeValue", "minValue": t0, "maxValue": t1, "unitCode": "DAY"}}


def eur(cents):
    s = f"{cents / 100:,.2f}".replace(",", " ").replace(".", ",")
    return (s[:-3] if s.endswith(",00") else s) + " €"


def pts(x, cls="pts"):
    """Popis produktu v bodoch. Zoznam reťazcov, **text** = tučné. Reťazec vráti bez zmeny."""
    if isinstance(x, str):
        return x
    nb = lambda t: re.sub(r"(?<=[\s>(])([aAiIkKoOsSuUvVzZ]) ", r"\1&nbsp;", " " + t)[1:]
    b = lambda t: nb(re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t))
    return f'<ul class="{cls}">' + "".join(f"<li>{b(i)}</li>" for i in x) + "</ul>"


def buy_block(sku=None, choices=None, label="Do košíka", choice_label="Model"):
    """Výber variantu + tlačidlo Do košíka. sku = jeden produkt, choices = zoznam SKU na výber."""
    sel = ""
    if choices:
        opts = "".join(f'<option value="{c}">{SHOP["products"][c]["name"].replace("ruby. ", "")} · {eur(SHOP["products"][c]["price"])}</option>' for c in choices)
        sel += f'<label class="field buy-field"><span class="label">{choice_label}</span><select data-sku>{opts}</select></label>'
        prod = SHOP["products"][choices[0]]
    else:
        prod = SHOP["products"][sku]
    for oname, values in prod.get("options", {}).items():
        o = "".join(f'<option value="{v}">{v}</option>' for v in values)
        sel += f'<label class="field buy-field"><span class="label">{oname.capitalize()}</span><select data-opt="{oname}">{o}</select></label>'
    attr = f' data-sku="{sku}"' if sku else ""
    return f'''<div class="buy" data-buy{attr}>
        {('<div class="buy-fields">' + sel + '</div>') if sel else ''}
        <div class="actions"><button class="btn btn-white" type="button" data-add>{label}</button><a class="btn btn-outline" href="{SITE["studio_url"]}">Vyskúšať v štúdiu</a></div>
        <p class="buy-msg" role="status" aria-live="polite" data-buy-msg></p>
      </div>'''


def shop_data():
    """Jeden zdroj cien pre web (shop-data.js) aj pre platobnú funkciu (catalog.mjs)."""
    data = {
        "vat_rate": VAT_RATE,
        "products": {k: {kk: vv for kk, vv in v.items()} for k, v in SHOP["products"].items()},
        "shipping": SHOP["shipping"],
        "pickup_address": SHOP["pickup_address"],
        "packeta_api_key": SHOP["packeta_api_key"],
        "seller": {"company": SITE["company"], "address": SITE["address"], "ids": SITE["ids"], "register": SITE["register"], "phone": SITE["phone"]},
    }
    js = json.dumps(data, ensure_ascii=False)
    write("assets/js/shop-data.js", "window.OFFLAB_SHOP=" + js + ";\n")
    fn_dir = os.path.join(ROOT, "netlify", "functions", "checkout")
    os.makedirs(fn_dir, exist_ok=True)
    with open(os.path.join(fn_dir, "catalog.mjs"), "w", encoding="utf-8") as f:
        f.write("// Generované zo src/data.py – needitovať ručne.\nexport default " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n")


_HREF = re.compile(r'href="(?!https?:|mailto:|tel:|#|/|assets/|dokumenty/)([a-z0-9-]+)\.html([?#][^"]*)?"')


def clean_links(html):
    def sub(m):
        name, rest = m.group(1), m.group(2) or ""
        return f'href="{"/" if name == "index" else name}{rest}"'
    return _HREF.sub(sub, html)


_IMG_V = {}


def _img_ver(m):
    """K obrázkom pridá odtlačok obsahu (?v=), aby sa po výmene fotky nenačítala stará z pamäte prehliadača."""
    f = m.group(1)
    if f not in _IMG_V:
        try:
            _IMG_V[f] = _v("img/" + f)
        except OSError:
            _IMG_V[f] = ""
    return f"assets/img/{f}" + (f"?v={_IMG_V[f]}" if _IMG_V[f] else "")


def write(name, html):
    if name.endswith(".html"):
        html = clean_links(html)
        html = re.sub(r"(?<![/\w])assets/img/([\w.\-]+\.(?:jpg|jpeg|png|webp))(?![?\w])", _img_ver, html)
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(html)
    print("  ", name)


def fill(name, alt, small=700, big=1200, w=1200, h=900):
    """Fotka, ktorá vyplní celý rámček (object-fit: cover)."""
    return (f'<picture><source type="image/webp" srcset="assets/img/{name}-{small}.webp {small}w, assets/img/{name}-{big}.webp {big}w" sizes="(max-width: 900px) 100vw, 50vw">'
            f'<img src="assets/img/{name}-{big}.jpg" srcset="assets/img/{name}-{small}.jpg {small}w, assets/img/{name}-{big}.jpg {big}w" sizes="(max-width: 900px) 100vw, 50vw" alt="{alt}" width="{w}" height="{h}" loading="lazy" decoding="async"></picture>')


def feature(photo, icon, title, text):
    return f'''<div class="feature">
        <div class="ph has-img">{photo}</div>
        <div class="feature-row"><div class="icon-ring">{icon}</div><div style="flex:1;min-width:0"><h3>{title}</h3><p>{text}</p></div></div>
      </div>'''


def line_cards():
    return f'''<section class="lines-grid" aria-label="Produktové rady">
  <a class="line-card lc-white" href="frostbox.html">
    {LINE_ART["tub"]}
    <div class="top"><span class="name">frostbox<span class="dot">.</span></span><span class="meta"><span>Chlad</span><span style="color:#5C5C5C">Ochladzovacie vane · 4 modely</span></span></div>
    <span class="round">{ARROW}</span>
  </a>
  <a class="line-card lc-beige" href="ruby.html">
    {LINE_ART["panel"]}
    <div class="top"><span class="name">ruby.</span><span class="meta"><span>Svetlo</span><span style="font-weight:500">Red light panely a maska</span></span></div>
    <span class="round">{ARROW}</span>
  </a>
  <a class="line-card lc-dark" href="tempo.html">
    {LINE_ART["pants"]}
    <div class="top"><span class="name">tempo<span class="dot">.</span></span><span class="meta"><span style="color:#C9B39E">Kompresia</span><span style="color:#BDBDBD">Kompresné nohavice a masážne pištole</span></span></div>
    <span class="round">{ARROW}</span>
  </a>
</section>
'''


# ---------------------------------------------------------------- domov
IG_POSTS = [
    {"img": "ig-sfz-reel", "url": "https://www.instagram.com/reel/DeEgiEgIIN9/", "kind": "Reel",
     "date": "4. októbra 2026", "quote": "S regeneráciou nám počas celého reprezentačného zrazu pomáha @off.studiosk",
     "alt": "Ochladzovacia vaňa s logom OFF. Contrast Therapy Studio na reprezentačnom zraze, záber z reelu SFZ"},
    {"img": "ig-szlh-u17", "url": "https://www.instagram.com/reel/DfUiQrPFUO2/", "kind": "Reel",
     "acc": "hockeyslovakia.mladez", "org": "Slovenský mládežnícky hokej",
     "date": "4. novembra 2026", "quote": "K ešte lepším výkonom počas celej akcie sedemnástke pomáha aj vybavenie od OFF. Contrast Therapy Studio @off.studiosk",
     "alt": "Hráč reprezentácie do 17 rokov v tričku Slovenský hokej, záber z reelu SZĽH"},
    {"img": "ig-sfz-astana", "url": "https://www.instagram.com/p/Dfy92oGHASV/", "kind": "Príspevok",
     "date": "16. novembra 2026", "quote": "Regenerácia je dôležitá aj po dlhej ceste do Astany @off.studiosk",
     "alt": "Reprezentant v ochladzovacej vani OFF. po ceste do Astany, foto SFZ"},
    {"img": "ig-hkm-zvolen", "url": "https://www.instagram.com/p/DfZV5-hCNyk/", "kind": "Príspevok",
     "acc": "hkmzvolen", "org": "HKM Zvolen",
     "date": "6. novembra 2026", "quote": "Partner HKM Zvolen v regenerácii. Ďakujeme @off.studiosk, že ste súčasťou našej cesty.",
     "alt": "Hráč HKM Zvolen v kompresných nohaviciach po zápase, foto HKM Zvolen"},
]


def ig_proof(title="Nehovoríme to len my"):
    """Karty príspevkov SFZ z Instagramu s odkazom na originál (bez embedu Meta, bez cookies)."""
    cards = "".join(f'''<a class="ig-card" href="{p["url"]}" target="_blank" rel="noopener">
      <div class="ig-media"><picture><source type="image/webp" srcset="assets/img/{p["img"]}-700.webp"><img src="assets/img/{p["img"]}-700.jpg" alt="{p["alt"]}" width="800" height="1000" loading="lazy" decoding="async"></picture>{'<span class="ig-play" aria-hidden="true"></span>' if p["kind"] == "Reel" else ""}</div>
      <div class="ig-body">
        <div class="ig-head"><b>{p.get("acc", "sfzofficial")}</b><span>{p.get("org", "Slovenský futbalový zväz")} · {p["kind"]} · <i style="font-style:normal;white-space:nowrap">{p["date"]}</i></span></div>
        <p>„{p["quote"]}“</p>
        <span class="ig-link">Pozrieť na Instagrame ↗</span>
      </div>
    </a>''' for p in IG_POSTS)
    return f'''<section class="ig-proof">
  <span class="label">Z Instagramu reprezentácií a klubov</span>
  <h2 class="h2">{title}<span class="dot">.</span></h2>
  <div class="ig-grid">{cards}</div>
</section>'''


def account_page():
    body = '''<section class="shop-wrap uc-wrap"><div id="ucet" class="ph-no-capture"><p class="muted">Načítavam…</p></div></section>
<noscript><p style="padding:0 var(--pad) 60px">Klientska zóna potrebuje zapnutý JavaScript.</p></noscript>
'''
    extra = f'<meta name="robots" content="noindex, nofollow">\n<script src="assets/js/ucet.js?v={_v("js/ucet.js")}" defer></script>\n'
    return page("Klientska zóna | OFF. Lab", "Tvoj účet v OFF. Lab: objednávky, faktúry, sledovanie zásielky, záruka a nastavenie e-mailov.", "ucet.html", "ucet", body, extra)


def signup_cta():
    """Výzva na registráciu s 5 % zľavou (úvodná stránka)."""
    return '''<section class="signup" id="ucet-zlava">
  <div class="signup-txt">
    <span class="label">Klientska zóna</span>
    <h2 class="h2">5 % na prvú objednávku<span class="dot">.</span></h2>
    <p>Zaregistruj sa e-mailom, klikni na odkaz, ktorý ti pošleme, a zľavu máš v účte. Platí aj na vane a panely. V účte potom nájdeš objednávky, faktúry aj záruku.</p>
  </div>
  <form class="form signup-form" novalidate data-signup>
    <label class="field"><span class="label">E-mail</span><input type="email" name="email" autocomplete="email" required></label>
    <input name="web" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px;width:1px;height:1px;opacity:0">
    <label class="consent"><input type="checkbox" name="consent" required><span>Súhlasím so zasielaním noviniek a ponúk OFF. Lab e-mailom. Súhlas viem kedykoľvek zrušiť v účte. <a href="ochrana-sukromia.html">Ochrana súkromia</a></span></label>
    <p class="form-error" role="alert" data-signup-err hidden></p>
    <button class="btn btn-white btn-lg" type="submit" style="align-self:flex-start">Chcem 5 % zľavu</button>
    <p class="signup-ok ph-no-capture" role="status" data-signup-ok hidden></p>
  </form>
</section>'''


def home():
    body = f'''<section class="hero-split">
  <div class="hero-txt">
    <h1 class="h1">Buď OFF<span class="dot">.</span><br><span style="color:var(--beige)">aj doma.</span></h1>
    <p>Ľadové vane, červené svetlo a&nbsp;kompresia. Vyskúšaj si vybavenie v&nbsp;OFF. Studio a&nbsp;vyber si ho domov.</p>
    <div class="hero-actions"><a class="btn btn-white btn-lg" href="produkty.html">Pozrieť produkty</a><a class="btn btn-outline btn-lg" href="{SITE["studio_url"]}">Vyskúšať v OFF. Studio</a></div>
    <div class="hero-proof">
      <span class="hero-proof-lead">OFF<span class="dot">.</span> Lab spolupracuje s</span>
      <div class="hero-proof-names"><span>Slovenskou futbalovou reprezentáciou</span><span>Slovenskou hokejovou reprezentáciou</span></div>
    </div>
  </div>
  <div class="hero-vis" data-hero-rotator>
    <a class="hero-slide is-on has-photo hero-fit" href="ruby-rl-pro-2000.html" aria-label="ruby. RL PRO 2000 red light panel">
      {photo("ruby-rl-pro-2000", "ruby. RL PRO 2000, čierny red light panel na celé telo", sizes="(max-width: 900px) 100vw, 55vw", eager=True, priority=True)}
      <div class="temp"><b>8</b><span>vlnových dĺžok</span></div>
      <div class="cap"><b>ruby<span class="dot">.</span> RL PRO 2000</b><span>Red light panel na celé telo</span></div>
    </a>
    <a class="hero-slide has-photo hero-fit" href="frostbox-pro.html" aria-label="frostbox. pro ochladzovacia vaňa" tabindex="-1" aria-hidden="true">
      {photo("frostbox-pro", "frostbox. pro, biela ochladzovacia vaňa s integrovaným chladičom", sizes="(max-width: 900px) 100vw, 55vw")}
      <div class="temp"><b>3&nbsp;°C</b><span>aj v lete</span></div>
      <div class="cap"><b>frostbox<span class="dot">.</span> pro</b><span>Ochladzovacia vaňa s integrovaným chladičom</span></div>
    </a>
    <a class="hero-slide has-photo hero-fit" href="tempo-air.html" aria-label="tempo. air kompresné nohavice" tabindex="-1" aria-hidden="true">
      {photo("tempo-air", "tempo. air, bezdrôtové kompresné nohavice s ovládačom", sizes="(max-width: 900px) 100vw, 55vw")}
      <div class="temp"><b>Bez</b><span>káblov</span></div>
      <div class="cap"><b>tempo<span class="dot">.</span> air</b><span>Bezdrôtové kompresné nohavice</span></div>
    </a>
    <div class="hero-dots" role="tablist" aria-label="Produkty">
      <button type="button" class="is-on" aria-label="ruby." aria-selected="true"></button>
      <button type="button" aria-label="frostbox." aria-selected="false"></button>
      <button type="button" aria-label="tempo." aria-selected="false"></button>
    </div>
    <div class="hero-arrows">
      <button type="button" data-hero-prev aria-label="Predchádzajúca fotka"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 18l-6-6 6-6"/></svg></button>
      <button type="button" data-hero-next aria-label="Ďalšia fotka"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 18l6-6-6-6"/></svg></button>
    </div>
  </div>
</section>

<section class="intro">
  <p class="statement"><span class="tag">OFF. LAB</span>Svet je stále ON. Tvoje telo potrebuje chvíľu OFF<span class="dot">.</span> <span class="grey">Chlad, svetlo a kompresia sú tri jednoduché podnety, ktoré v štúdiu používame každý deň. OFF. Lab ich prináša k tebe.</span></p>
</section>

{line_cards()}

<section class="big-line">
  <p>Najprv v štúdiu.<br><span style="color:#8A8A8A">Potom doma</span><span class="dot">.</span></p>
</section>

<section class="helper">
  <div class="helper-box" style="min-height:0;padding:clamp(16px,4vw,64px)">
    <div class="helper-card">
      <div class="txt">
        <div style="display:flex;flex-direction:column;gap:20px">
          <h2 class="h2">Čo je pre mňa?</h2>
          <p>Nemusíš mať všetko. Začni tým, kedy chceš byť OFF: ráno, po tréningu alebo večer. Ukážeme ti, čo k tomu sedí.</p>
        </div>
        <div style="display:flex;flex-wrap:wrap;gap:12px">
          <a class="btn btn-black" href="co-je-pre-mna.html">Nájsť, čo je pre mňa</a>
        </div>
      </div>
      <div class="ph ph-light" style="min-height:380px;justify-content:center;align-items:center;gap:8px;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));padding:32px">{art("tub")}{art("panel")}{art("pants")}</div>
    </div>
  </div>
</section>

<section class="duo" id="firmy" style="padding-top:120px">
  <a class="duo-card dark" href="{SITE["studio_url"]}">
    <span class="label" style="color:#C9B39E">OFF. Studio</span>
    <div class="bottom">
      <div style="display:flex;flex-direction:column;gap:8px"><span class="t">Vyskúšaj predtým, než kúpiš<span class="dot">.</span></span><span style="color:#BDBDBD">Banská Bystrica · Bratislava čoskoro</span></div>
      <span class="round">{ARROW}</span>
    </div>
  </a>
  <a class="duo-card light" href="pre-firmy.html">
    <span class="label" style="color:#5C5C5C">Pre firmy</span>
    <div class="bottom">
      <div style="display:flex;flex-direction:column;gap:8px"><span class="t">Fitness centrá, športové kluby, hotely a wellness<span class="dot">.</span></span><span style="color:#5C5C5C">Recovery zóna na kľúč: návrh, dovoz, inštalácia a servis</span></div>
      <span class="round">{ARROW}</span>
    </div>
  </a>
</section>

<section class="proof">
  <h2 class="h2">Kde nás už nájdeš<span class="dot">.</span></h2>
  <div class="proof-list">
    <div><b>Slovenská futbalová reprezentácia</b><span>A mužstvo</span></div>
    <div><b>Slovenská hokejová reprezentácia</b><span>Do 20 rokov · majstrovstvá sveta v Kanade</span></div>
    <div><b>Slovenská hokejová reprezentácia</b><span>Do 17 rokov</span></div>
    <div><b>HKM Zvolen</b><span>Hokej</span></div>
    <div><b>OFF. Studio</b><span>Banská Bystrica</span></div>
    <div><b>Gulliver Longevity</b><span>Longevity centrum</span></div>
    <div><b>BB GYM 11</b><span>Fitness centrum</span></div>
    <div><b>Dracula Gym</b><span>Fitness centrum</span></div>
    <div><b>Adrián Guľa</b><span>Domáce wellness</span></div>
    <div><b>Dalibor Dvorský</b><span>Domáce wellness</span></div>
  </div>
  <a class="btn btn-outline" href="realizacie.html">Pozrieť realizácie</a>
</section>

{ig_proof()}

{signup_cta()}

<section class="story">
  <div class="txt">
    <h2 class="h2">Začalo to v štúdiu<span class="dot">.</span></h2>
    <p>OFF. je prvé štúdio kontrastnej terapie na Slovensku. V jednej súkromnej miestnosti spájame chlad, teplo a červené svetlo. Všetko, čo predávame, najprv prešlo prevádzkou štúdia.</p>
    <a class="btn btn-outline" href="{SITE["studio_url"]}">Spoznať OFF. Studio</a>
  </div>
  <div class="story-photo"><picture><source type="image/webp" srcset="assets/img/studio-900.webp 900w, assets/img/studio-1600.webp 1600w" sizes="(max-width: 900px) 100vw, 50vw"><img src="assets/img/studio-1600.jpg" srcset="assets/img/studio-900.jpg 900w, assets/img/studio-1600.jpg 1600w" sizes="(max-width: 900px) 100vw, 50vw" alt="OFF. Studio v Banskej Bystrici: ochladzovacia vaňa frostbox. a infrasauna v červenom svetle" width="1600" height="1067" loading="lazy" decoding="async"></picture></div>
</section>

{cta_band()}
'''
    return page("Ochladzovacie vane, red light a regenerácia | OFF. Lab",
                "Ochladzovacie vane, red light panely a maska, kompresné nohavice a masážne pištole. Vybavenie z OFF. Studio pre domov, fitness centrá, kluby a hotely.",
                "index.html", "home", body, JSONLD)



def esc(s):
    import html
    return html.escape(s, quote=True)


def bdot(s):
    return re.sub(r"\b(frostbox|ruby|tempo|drops|OFF)\.", r'\1<span class="dot">.</span>', esc(s))


def _ref_media(r, sizes, eager=False):
    if r.get("photo"):
        n = r["photo"]
        lazy = "" if eager else ' loading="lazy"'
        return (f'<picture class="ref-photo"><source type="image/webp" srcset="assets/img/{n}-900.webp 900w, assets/img/{n}-1600.webp 1600w" sizes="{sizes}">'
                f'<img src="assets/img/{n}-1600.jpg" srcset="assets/img/{n}-900.jpg 900w, assets/img/{n}-1600.jpg 1600w" sizes="{sizes}" '
                f'alt="{esc(r["pre"])}: {esc(r["co"])}" width="{768 if r.get("portrait") else 1600}" height="{1024 if r.get("portrait") else 1067}"{lazy} decoding="async"></picture>')
    if r.get("mono"):
        return f'<div class="ref-ph" aria-hidden="true"><span class="ref-mono">{esc(r["mono"])}</span></div>'
    words = [w for w in re.sub(r"[^\wÁ-ž ]", " ", r["pre"]).split() if w[0].isupper() or w[0].isdigit()]
    mono = "".join(w[0] for w in words[:3]) or r["pre"][:2]
    return f'<div class="ref-ph" aria-hidden="true"><span class="ref-mono">{esc(mono)}</span></div>'


def realizacie():
    kat = dict(REALIZACIE_KAT)
    feat = next(r for r in REALIZACIE if r.get("featured"))
    rest = sorted((r for r in REALIZACIE if r is not feat), key=lambda r: not r.get("photo"))
    chips = '<button type="button" class="chip" aria-pressed="true" data-ref-filter="all">Všetko <small>' + str(len(REALIZACIE)) + '</small></button>' + "".join(
        f'<button type="button" class="chip" aria-pressed="false" data-ref-filter="{k}">{v} <small>{sum(1 for r in REALIZACIE if r["kat"] == k)}</small></button>'
        for k, v in REALIZACIE_KAT if any(r["kat"] == k for r in REALIZACIE))
    cards = ""
    for i, r in enumerate(rest):
        cards += f'''<article class="ref-card{" ref-wide" if i % 5 == 1 and not r.get("portrait") else ""}{" ref-portrait" if r.get("portrait") else ""}" id="{r["id"]}" data-kat="{r["kat"]}">
  <a class="ref-media" href="{r["href"]}" tabindex="-1" aria-hidden="true">{_ref_media(r, "(max-width: 760px) 100vw, 50vw")}</a>
  <div class="ref-body">
    <span class="label">{kat[r["kat"]]} · {esc(r["kde"])}</span>
    <h3 class="ref-title"><a href="{r["href"]}">{esc(r["pre"])}</a></h3>
    <p>{bdot(r["text"])}</p>
    <dl class="ref-meta"><div><dt>Čo</dt><dd>{bdot(r["co"])}</dd></div></dl>
    {f'<a class="ig-link" href="{r["ig"]}" target="_blank" rel="noopener">Pozrieť príspevok na Instagrame ↗</a>' if r.get("ig") else ""}
    {f'<a class="ref-extra" href="assets/img/{r["extra"][0]}-1600.jpg" data-lightbox aria-label="Zväčšiť: {esc(r["extra"][1])}"><picture><source type="image/webp" srcset="assets/img/{r["extra"][0]}-900.webp"><img src="assets/img/{r["extra"][0]}-900.jpg" alt="{esc(r["extra"][1])}" width="768" height="1024" loading="lazy" decoding="async"></picture></a>' if r.get("extra") else ""}
  </div>
</article>
'''
    body = f'''<section class="ref-hero">
  <div class="ref-hero-txt">
    <span class="label" style="color:var(--beige-light)">Realizácie</span>
    <h1 class="h1">Kde nás už nájdeš<span class="dot">.</span></h1>
    <p>Reprezentácie, kluby, fitká, štúdiá aj domáce wellness. Miesta, kde naše vybavenie funguje každý deň.</p>
    <p class="ref-who">Naše vane, red light panely aj kompresné nohavice používajú <b>slovenská futbalová a hokejová reprezentácia</b> aj <b>hráči NHL</b>, napríklad <b>Dalibor Dvorský</b> zo St. Louis Blues.</p>
  </div>
</section>

{ig_proof("Reprezentácia o nás")}

<section class="ref-feature" data-ref-kat="{feat["kat"]}">
  <a class="ref-feature-media" href="{feat["href"]}" tabindex="-1" aria-hidden="true">{_ref_media(feat, "100vw", eager=True)}</a>
  <div class="ref-feature-card">
    <span class="label">{kat[feat["kat"]]} · {esc(feat["kde"])}</span>
    <h2 class="h2">{esc(feat["pre"])}<span class="dot">.</span></h2>
    <p>{bdot(feat["text"])}</p>
    <dl class="ref-meta"><div><dt>Čo</dt><dd>{bdot(feat["co"])}</dd></div><div><dt>Kde</dt><dd>{esc(feat["kde"])}</dd></div></dl>
    <a class="btn btn-white" href="{SITE["studio_url"]}">Spoznať OFF. Studio</a>
  </div>
</section>

{"" if not feat.get("gallery") else '<section class="ref-gallery" data-ref-kat="' + feat["kat"] + '">' + "".join(
    f'<figure class="ref-g{" ref-g-tall" if h > w else ""}"><picture><source type="image/webp" srcset="assets/img/{n}-900.webp"><img src="assets/img/{n}-900.jpg" alt="{esc(alt)}" width="{w}" height="{h}" loading="lazy" decoding="async"></picture></figure>'
    for n, alt, w, h in feat["gallery"]) + '</section>'}

<section class="ref-list">
  <div class="ref-filter" role="group" aria-label="Filtrovať realizácie">{chips}</div>
  <div class="ref-grid" data-ref-grid>
{cards}  </div>
</section>

<section class="ref-cta">
  <div>
    <h2 class="h2-xl">Ďalšia realizácia môže byť tvoja<span class="dot">.</span></h2>
    <p>Pre klub, fitko, hotel aj domov. Povedz nám, čo plánuješ, a navrhneme riešenie aj s dovozom a inštaláciou.</p>
  </div>
  <a class="btn btn-white btn-lg" href="objednavka.html">Povedz nám svoju predstavu</a>
</section>
'''
    return page("Realizácie: reprezentácie, kluby a domácnosti | OFF. Lab",
                "Kde stoja ochladzovacie vane frostbox. a red light ruby.: slovenská futbalová a hokejová reprezentácia, kluby, fitness centrá, OFF. Studio aj domáce wellness.",
                "realizacie.html", "realizacie", body)

def _abs(url):
    base = SITE["url"].rstrip("/")
    p, frag = (url.split("#", 1) + [""])[:2]
    q = ""
    if "?" in p:
        p, q = p.split("?", 1)
        q = "?" + q
    return base + "/" + clean_path(p) + q + (("#" + frag) if frag else "")


FEED = {}


def _product(name, desc, price=None, url="", photo=None, sku=None):
    d = {"@type": "Product", "name": name, "description": desc, "brand": {"@type": "Brand", "name": "OFF. Lab"}}
    if url:
        d["url"] = _abs(url)
    if photo:
        d["image"] = SITE["url"].rstrip("/") + f"/assets/img/{photo}-1200.jpg"
    if sku:
        d["sku"] = sku
    if price:
        dlv = SHOP["products"].get(sku, {}).get("delivery", "parcel")
        ship_price = "0.00" if dlv == "install" else f'{SHOP["shipping"]["packeta-point"]["price"] / 100:.2f}'
        d["offers"] = {"@type": "Offer", "price": price, "priceCurrency": "EUR", "availability": "https://schema.org/InStock",
                       "itemCondition": "https://schema.org/NewCondition", "url": _abs(url),
                       "seller": {"@type": "Organization", "name": SITE.get("company", "OFF. Lab")},
                       "shippingDetails": {"@type": "OfferShippingDetails",
                                           "shippingRate": {"@type": "MonetaryAmount", "value": ship_price, "currency": "EUR"},
                                           "shippingDestination": {"@type": "DefinedRegion", "addressCountry": "SK"},
                                           "deliveryTime": _delivery_time(dlv)},
                       "hasMerchantReturnPolicy": {"@type": "MerchantReturnPolicy", "applicableCountry": "SK",
                                                   "returnPolicyCategory": "https://schema.org/MerchantReturnFiniteReturnWindow",
                                                   "merchantReturnDays": 14, "returnMethod": "https://schema.org/ReturnByMail",
                                                   "returnFees": "https://schema.org/ReturnFeesCustomerResponsibility"}}
    if sku and sku not in FEED:
        FEED[sku] = {"name": name, "desc": desc, "price": price, "url": _abs(url), "image": d.get("image"),
                     "delivery": SHOP["products"].get(sku, {}).get("delivery", "parcel")}
    return d


def breadcrumb(items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": _abs(u)} for i, (n, u) in enumerate(items)]}


TEMPO_LD_ITEMS = [
    _product("tempo. pro", "Kompresné nohavice s jednou riadiacou jednotkou a 8 komorami, tlak 30 až 260 mmHg, 6 programov, ovládanie cez displej a appku", "619.00", "tempo-pro.html", photo="tempo-pro", sku="tempo-pro"),
    _product("tempo. air", "Bezdrôtové kompresné nohavice s dvoma samostatnými jednotkami, 4 komory na každej nohe, tlak 30 až 240 mmHg, 5 programov", "549.00", "tempo-air.html", photo="tempo-air", sku="tempo-air"),
    _product("tempo. beat", "Masážna pištoľ s hot & cold hlavicou: chlad 10 až 20 °C, teplo 42 až 50 °C, 5 rýchlostí, 5 nadstavcov, nabíjanie USB-C", "219.00", "tempo-beat.html", photo="tempo-beat", sku="tempo-beat"),
    _product("tempo. beat mini", "Kompaktná masážna pištoľ s bezuhlíkovým motorom, 4 rýchlosťami a 4 nadstavcami, amplitúda 6 mm, batéria až na 8 hodín, nabíjanie cez USB-C, 840 g", "119.00", "tempo-beat-mini.html", photo="tempo-beat-mini", sku="tempo-beat-mini"),
]
TEMPO_LD = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": TEMPO_LD_ITEMS}, ensure_ascii=False) + '</script>\n'

FROSTBOX_LD = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": [
    _product("frostbox.", "Kompozitná ochladzovacia vaňa s chladičom Chiller Ultra", "4290.00", "frostbox.html", photo="frostbox", sku="frostbox"),
    _product("frostbox. pro", "Kompozitná ochladzovacia vaňa s integrovaným chladičom", "7390.00", "frostbox-pro.html", photo="frostbox-pro", sku="frostbox-pro"),
    _product("frostbox. steel", "Nerezová ochladzovacia vaňa s chladičom Chiller Ultra", "4890.00", "frostbox-steel.html", photo="frostbox-steel", sku="frostbox-steel"),
    _product("frostbox. steel pro", "Nerezová ochladzovacia vaňa s integrovaným chladičom", "6090.00", "frostbox-steel-pro.html", photo="frostbox-steel-pro", sku="frostbox-steel-pro"),
    _product("podložka drops.", "Protišmyková podložka pod vaňu alebo saunu", "309.00", "frostbox.html#prislusenstvo", photo="drops", sku="drops"),
]}, ensure_ascii=False) + '</script>\n'

RUBY_LD = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": [
    _product("ruby. RL PRO 100", "Red light panel 32 × 23 cm", "296.00", "ruby-rl-pro-100.html", photo="ruby-rl-pro-100", sku="rl-pro-100"),
    _product("ruby. RL PRO 600", "Red light panel 92 × 42 cm", "1590.00", "ruby-rl-pro-600.html", photo="ruby-rl-pro-600", sku="rl-pro-600"),
    _product("ruby. RL PRO 2000", "Red light panel na celé telo 189 × 58 cm", "3329.00", "ruby-rl-pro-2000.html", photo="ruby-rl-pro-2000", sku="rl-pro-2000"),
    _product("ruby. glow", "Red light maska na tvár", "299.00", "ruby-glow.html", photo="ruby-glow", sku="ruby-glow"),
]}, ensure_ascii=False) + '</script>\n'

JSONLD = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": [
    {"@type": "Organization", "@id": SITE["url"].rstrip("/") + "/#org", "name": "OFF. Lab", "foundingDate": "2023", "legalName": SITE["company"],
     "url": SITE["url"].rstrip("/") + "/", "logo": {"@type": "ImageObject", "url": SITE["url"].rstrip("/") + "/assets/img/og-image.png"},
     "telephone": "+" + SITE["phone_href"].lstrip("+"),
     "address": {"@type": "PostalAddress", "streetAddress": "Sládkovičova 14016/27A", "postalCode": "974 05", "addressLocality": "Banská Bystrica", "addressRegion": "Banskobystrický kraj", "addressCountry": "SK"},
     "email": SITE["email"], "vatID": "SK2123020306", "sameAs": [SITE["studio_url"]] + ([SITE["instagram"]] if SITE["instagram"] else [])},
    {"@type": "WebSite", "@id": SITE["url"].rstrip("/") + "/#web", "url": SITE["url"].rstrip("/") + "/", "name": "OFF. Lab", "inLanguage": "sk-SK", "publisher": {"@id": SITE["url"].rstrip("/") + "/#org"}},
]}, ensure_ascii=False) + '</script>\n'



# ---------------------------------------------------------------- všetky produkty
def catalog():
    counts = {"frostbox": 0, "ruby": 0, "tempo": 0}
    for p in PRODUCTS:
        counts[p["line"]] += 1
    cards = ""
    for p in PRODUCTS:
        cards += f'''<a class="p-card" href="{p["href"]}" data-line="{p["line"]}">
      <div class="img{' has-photo' if p.get('photo') else ''}">{photo(p["photo"], p["name"].replace('<span class="dot">.</span>', '.') + " " + (lambda d: d if d[:1].isupper() and d.split(" ")[0] in ("Chiller",) else d[:1].lower() + d[1:])(p["desc"].split(" · ")[0]), sizes="(max-width: 760px) 100vw, 33vw") if p.get("photo") else art(p["art"])}</div>
      <div style="display:flex;flex-direction:column;gap:2px"><span class="n">{p["name"]}</span><span class="d">{p["desc"]}</span><span class="pr">{p["price"]}</span></div>
    </a>
    '''
    body = f'''<section class="catalog-head">
  <h1 class="sr-only">Všetky produkty</h1>
  <div class="filter" role="group" aria-label="Filter produktov" data-filter>
    <button type="button" data-value="all" aria-pressed="true">Všetko<sup>{len(PRODUCTS)}</sup></button>
    <button type="button" data-value="frostbox" aria-pressed="false">frostbox.<sup>{counts["frostbox"]}</sup></button>
    <button type="button" data-value="ruby" aria-pressed="false">ruby.<sup>{counts["ruby"]}</sup></button>
    <button type="button" data-value="tempo" aria-pressed="false">tempo.<sup>{counts["tempo"]}</sup></button>
  </div>
  <div class="catalog-meta label"><span data-count aria-live="polite">{len(PRODUCTS)} produktov</span><span>Čo je pre mňa? <a href="co-je-pre-mna.html">Začni tu</a></span></div>
</section>

<section class="grid-products">
    {cards}
    <div class="promo" style="background:#9C7759;color:#000">
      <span class="label">Sprievodca</span>
      <div style="display:flex;flex-direction:column;align-items:flex-start;gap:22px"><span class="t">Nevieš, čo je pre teba?</span><a class="btn btn-black" href="co-je-pre-mna.html">Porovnať produkty</a></div>
    </div>
    <div class="promo" style="background:#1A1A1A">
      <span class="label" style="color:#C9B39E">Pre firmy</span>
      <div style="display:flex;flex-direction:column;align-items:flex-start;gap:22px"><span class="t">Fitness centrá, športové kluby, hotely a wellness<span class="dot">.</span></span><span class="muted" style="max-width:320px">Navrhneme recovery zónu, dovezieme ju, nainštalujeme a postaráme sa o servis.</span><a class="btn btn-outline" href="objednavka.html?produkt=firma">Dopyt pre firmu</a></div>
    </div>
</section>
{cta_band()}
'''
    return page("Produkty: vane, red light, kompresia | OFF. Lab",
                "frostbox., ruby. a tempo. Ochladzovacie vane, red light panely a maska, kompresné nohavice a masážne pištole. Vane a veľké panely s dovozom v cene.",
                "produkty.html", "", body)


# ---------------------------------------------------------------- frostbox.
def from_blog(product):
    ps = [x for x in POSTS if x.get("product") == product][:2]
    if not ps: return ""
    links = "".join(f'<a class="post-card" href="{x["file"]}"><span class="label muted">{x.get("category","")}</span><h2>{x["title"]}</h2><p>{x["description"]}</p></a>' for x in ps)
    return f'<section class="from-blog"><div style="padding:0 var(--pad)"><span class="label muted">Z blogu</span></div><div class="post-list">{links}</div></section>\n'


FAQ_FROSTBOX_LD = '<script type="application/ld+json">' + '{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": "Ako vybrať ochladzovaciu vaňu domov?", "acceptedAnswer": {"@type": "Answer", "text": "Rozhodujú tri veci: chladič, filtrácia a miesto. Vaňa bez chladiča je len sud, do ktorého musíš nosiť ľad a v lete sa ti ohreje. Všetky modely frostbox. majú chladič, ktorý drží vodu od 3 do 40 °C, a filtráciu s ozónom, takže vodu nemeníš po každom použití."}}, {"@type": "Question", "name": "Aký je rozdiel medzi modelmi frostbox.?", "acceptedAnswer": {"@type": "Answer", "text": "frostbox. a frostbox. steel majú samostatný chladič Chiller Ultra vedľa vane. frostbox. pro a frostbox. steel pro majú chladič zabudovaný. Kompozitné modely sú biele alebo čierne, steel modely sú z nerezu. Rozmery a cenu každého modelu nájdeš vyššie v porovnaní."}}, {"@type": "Question", "name": "Potrebujem na vaňu niečo špeciálne?", "acceptedAnswer": {"@type": "Answer", "text": "Stačí rovná plocha a bežná zásuvka. Vaňu dovezieme, zapojíme a ukážeme ti, ako ju používať. Dovoz a inštalácia sú v cene."}}, {"@type": "Question", "name": "Aká teplota je na otužovanie najlepšia?", "acceptedAnswer": {"@type": "Answer", "text": "Začiatočníkom odporúčame 12 až 15 °C na 1 až 2 minúty a postupne pridávať. Podrobný postup na prvý mesiac nájdeš v článku Ako začať s ľadovou vaňou."}}, {"@type": "Question", "name": "Aká je záruka a dá sa vaňa vyskúšať?", "acceptedAnswer": {"@type": "Answer", "text": "Záruka je 2 roky. Vaňu si môžeš vyskúšať v OFF. Studio, kde ju používame každý deň."}}]}' + '</script>\n'

FB_META = {
    "frostbox": ("Ochladzovacia vaňa s chladičom frostbox. | OFF. Lab", "frostbox. drží 3 °C aj v lete. Ochladzovacia vaňa s chladičom, filtráciou a ozónom. 4 pevné modely a nafukovacia air. Používa ju OFF. Studio aj slovenská futbalová reprezentácia.", "Ochladzovacia vaňa s chladičom"),
    "frostbox-pro": ("Ochladzovacia vaňa frostbox. pro s integrovaným chladičom | OFF. Lab", "frostbox. pro: kompozitná ochladzovacia vaňa s chladičom zabudovaným vo vani, 3 až 40 °C, biela alebo čierna. 7 390 € s DPH s dovozom a inštaláciou.", "Vaňa s integrovaným chladičom"),
    "frostbox-steel": ("Nerezová ochladzovacia vaňa frostbox. steel | OFF. Lab", "frostbox. steel: nerezová ochladzovacia vaňa s chladičom Chiller Ultra, 3 až 40 °C, filtrácia a ozón. 4 890 € s DPH s dovozom a inštaláciou.", "Nerezová vaňa s chladičom Chiller Ultra"),
    "frostbox-steel-pro": ("Nerezová vaňa frostbox. steel pro s integrovaným chladičom | OFF. Lab", "frostbox. steel pro: nerezová ochladzovacia vaňa s integrovaným chladičom a najmenším pôdorysom, do interiéru. 6 090 € s DPH s dovozom a inštaláciou.", "Nerezová vaňa s integrovaným chladičom"),
}


def frostbox(mid="frostbox"):
    models_js = []
    for m in FROSTBOX_MODELS:
        d = dict(m)
        d["nameHtml"] = dot(m["name"].split(" ")[0]) + ("" if " " not in m["name"] else " " + m["name"].split(" ", 1)[1])
        d["artSvg"] = photo(m["photo"], m["name"] + " ochladzovacia vaňa", cls="photo", eager=True, priority=True) if m.get("photo") else art(m["art"])
        d["galleryHtml"] = gallery_tiles(m.get("gallery", []))
        d.pop("gallery", None)
        models_js.append(d)
    m0 = next(m for m in FROSTBOX_MODELS if m["id"] == mid)
    models_js.sort(key=lambda d: d["id"] != mid)
    models_js = sorted(models_js, key=lambda d: [x["id"] for x in FROSTBOX_MODELS].index(d["id"]))
    m0js = next(d for d in models_js if d["id"] == mid)
    model_btns = ""
    for i, m in enumerate(FROSTBOX_MODELS):
        model_btns += f'''<button type="button" class="model-btn" data-model="{m["id"]}" aria-pressed="{"true" if m["id"] == mid else "false"}"><span class="box{" has-thumb" if m.get("photo") else ""}">{('<img src="assets/img/' + m["photo"] + '-700.webp" alt="" width="96" height="96" loading="lazy" decoding="async">') if m.get("photo") else art(m["art"], width="7")}</span>{m["short"]}</button>'''
    data_script = f'<script>window.OFFLAB_MODELS={json.dumps(models_js, ensure_ascii=False)};window.OFFLAB_MODEL_DEFAULT="{mid}";</script>\n'
    body = f'''<section class="pdp">
  <div class="pdp-gallery">
    <div class="pdp-main{' has-photo' if m0.get('photo') else ''}">
      <div data-m-art style="width:54%">{m0js["artSvg"]}</div>
    </div>
    <div class="pdp-thumbs" data-m-gallery>{m0js["galleryHtml"]}</div>
  </div>

  <div class="pdp-info" data-sticky="frostbox." data-sticky-name-from="[data-m-name]" data-sticky-action="cart-try">
    <div style="display:flex;flex-direction:column;gap:14px">
      <div class="label crumbs"><a href="produkty.html">Produkty</a> / <a href="produkty.html?rad=frostbox">Chlad</a></div>
      <h1 class="pdp-title"><span data-m-name>{m0js["nameHtml"]}</span><span class="h1-kw">{FB_META[mid][2]}</span></h1>
      <div class="pdp-tags label"><span>3 až 40 °C</span><span aria-hidden="true">•</span><span>s chladičom</span></div>
      <div class="price-row"><span class="price" data-m-price data-sticky-price>{m0["price"]}</span><span class="muted" style="font-size:14px" data-m-price-note>{m0["price_note"]}</span></div>
      {delivery_note("frostbox")}
    </div>
    <fieldset>
      <legend class="label">Rad frostbox. · 4 pevné modely + nafukovacia air</legend>
      <div class="swatches">{model_btns}<a class="model-btn model-link" href="frostbox-air.html"><span class="box has-thumb"><img src="assets/img/frostbox-air-700.webp" alt="" width="96" height="96" loading="lazy" decoding="async"></span>air <small>od 699 €</small></a></div>
    </fieldset>
    <fieldset data-color-field>
      <legend class="label">Farba: <span data-color-name>Biela</span></legend>
      <div class="swatches" style="gap:8px">
        <button type="button" class="chip" data-color="biela" aria-pressed="true"><span class="sw" style="background:#fff;color:#000" aria-hidden="true"></span>Biela</button>
        <button type="button" class="chip" data-color="cierna" aria-pressed="false"><span class="sw" style="background:#000" aria-hidden="true"></span>Čierna</button>
      </div>
    </fieldset>
    <div style="display:flex;flex-direction:column;gap:10px">
      <div class="buy" data-buy data-sku="{mid}" data-frostbox-buy style="display:flex;flex-direction:column;gap:10px">
        <button class="btn btn-white btn-lg btn-block" type="button" data-add>Do košíka</button>
        <p class="buy-msg" role="status" aria-live="polite" data-buy-msg></p>
      </div>
      <a class="btn btn-beige btn-lg btn-block" href="https://offstudio.sk/prva-navsteva?utm_source=offlab&amp;utm_medium=web&amp;utm_campaign=frostbox" target="_blank" rel="noopener">Najprv si ju vyskúšaj v OFF. Studio</a>
      <ul class="trust">
        <li>{ICON_PIN}<span><b>Doprava a inštalácia</b> v cene</span></li>
        <li>{ICON_CHECK}<span><b>Záruka</b> 2 roky</span></li>
        <li>{ICON_PIN}<span><b>Servis</b> zo Slovenska</span></li>
        <li>{ICON_CHECK}<span><b>Overené</b> v OFF. Studio</span></li>
      </ul>
      {refs_for("frostbox-pro.html", "frostbox-steel-pro.html", "frostbox-steel.html", label="Kde ich nájdeš")}
    </div>
    <div style="display:flex;flex-direction:column;gap:14px" class="pdp-about">
      <p style="font-size:17px">Tri minúty vo vode s teplotou 3 °C. Chladič drží 3 °C aj v lete, takže nepotrebuješ ľad a vaňa je pripravená, kedykoľvek prídeš. Používa ju OFF. Studio aj slovenská futbalová reprezentácia.</p>
      <div class="muted" data-m-desc>{m0["desc"]}</div>
    </div>
    <div class="spec-tiles">
      <div class="spec-tile"><b>3 °C</b><span>Najnižšia teplota</span></div>
      <div class="spec-tile"><b data-m-cool_val>{m0["cool_val"]}</b><span data-m-cool_lbl>{m0["cool_lbl"]}</span></div>
      <div class="spec-tile"><b>20 µm + ozón</b><span>Filtrácia</span></div>
      <div class="spec-tile"><b data-m-dims>{m0["dims"]}</b><span>Rozmery v cm</span></div>
    </div>
    <div class="acc">
      <details open><summary>Teplota<span class="pm">{PLUS}</span></summary><div data-m-temp_text>{m0["temp_text"]}</div></details>
      <details><summary>Materiál a farba<span class="pm">{PLUS}</span></summary><p><span data-m-material>{m0["material"]}</span>. <span data-m-color_text>{m0["color_text"]}</span>.</p></details>
      <details><summary>Filtrácia<span class="pm">{PLUS}</span></summary><p>Papierový filter 20 µm, nerezový predfilter, ktorý chráni čerpadlo, a ozón.</p></details>
      <details><summary>Doručenie a inštalácia<span class="pm">{PLUS}</span></summary><p>Vaňu dovezieme, zapojíme a ukážeme ti, ako ju používať. Termín dohodneme pri objednávke podľa toho, či je model skladom.</p></details>
    </div>
  </div>
</section>

<section class="fb-cmp" id="porovnanie">
  <div class="prep-top">
    <span class="label muted">Porovnanie</span>
    <h2 class="h2">Ktorú vaňu vybrať<span class="dot">.</span></h2>
    <p>Základná frostbox. stojí 4&nbsp;290 €, frostbox. pro 7&nbsp;390 €. Rozdiel robí hlavne chladič: samostatný Chiller Ultra stojí vedľa vane, integrovaný je schovaný v&nbsp;nej, takže zaberie menej miesta a&nbsp;nemáš hadice.</p>
  </div>
  <div class="fb-table" role="table" aria-label="Porovnanie modelov frostbox.">
    <div class="fb-row fb-head" role="row"><span role="columnheader">Model</span><span role="columnheader">Chladič</span><span role="columnheader">Materiál</span><span role="columnheader">Rozmery vane (cm)</span><span role="columnheader">Miesto okolo</span><span role="columnheader">Cena s DPH</span></div>
    <a class="fb-row" role="row" href="frostbox.html"><b role="cell">frostbox<span class="dot">.</span></b><span role="cell" data-l="Chladič">Chiller Ultra vedľa vane, 71&nbsp;×&nbsp;40&nbsp;cm</span><span role="cell" data-l="Materiál">kompozit, biela alebo čierna</span><span role="cell" data-l="Rozmery">200&nbsp;×&nbsp;80&nbsp;×&nbsp;66</span><span role="cell" data-l="Miesto okolo">chladič 50&nbsp;cm vpredu a&nbsp;vzadu, 20&nbsp;cm po bokoch</span><b role="cell" data-l="Cena">4&nbsp;290 €</b></a>
    <a class="fb-row" role="row" href="frostbox-steel.html"><b role="cell">frostbox<span class="dot">.</span> steel</b><span role="cell" data-l="Chladič">Chiller Ultra vedľa vane, 71&nbsp;×&nbsp;40&nbsp;cm</span><span role="cell" data-l="Materiál">nerez 304</span><span role="cell" data-l="Rozmery">150&nbsp;×&nbsp;77&nbsp;×&nbsp;61</span><span role="cell" data-l="Miesto okolo">chladič 50&nbsp;cm vpredu a&nbsp;vzadu, 20&nbsp;cm po bokoch</span><b role="cell" data-l="Cena">4&nbsp;890 €</b></a>
    <a class="fb-row" role="row" href="frostbox-steel-pro.html"><b role="cell">frostbox<span class="dot">.</span> steel pro</b><span role="cell" data-l="Chladič">integrovaný vo vani</span><span role="cell" data-l="Materiál">nerez 304</span><span role="cell" data-l="Rozmery">113&nbsp;×&nbsp;78&nbsp;×&nbsp;183</span><span role="cell" data-l="Miesto okolo">100&nbsp;cm vpredu, 20&nbsp;cm po bokoch, len do interiéru</span><b role="cell" data-l="Cena">6&nbsp;090 €</b></a>
    <a class="fb-row" role="row" href="frostbox-pro.html"><b role="cell">frostbox<span class="dot">.</span> pro</b><span role="cell" data-l="Chladič">integrovaný vo vani</span><span role="cell" data-l="Materiál">kompozit, biela alebo čierna</span><span role="cell" data-l="Rozmery">195&nbsp;×&nbsp;80&nbsp;×&nbsp;71</span><span role="cell" data-l="Miesto okolo">upresníme podľa miesta</span><b role="cell" data-l="Cena">7&nbsp;390 €</b></a>
    <a class="fb-row" role="row" href="frostbox-air.html"><b role="cell">frostbox<span class="dot">.</span> air</b><span role="cell" data-l="Chladič">bez chladiča, alebo set s Chiller Ultra</span><span role="cell" data-l="Materiál">drop-stitch PVC, nafukovacia</span><span role="cell" data-l="Rozmery">160&nbsp;×&nbsp;80&nbsp;×&nbsp;70</span><span role="cell" data-l="Miesto okolo">po použití ju zbalíš do tašky</span><b role="cell" data-l="Cena">699 € / set 2&nbsp;990 €</b></a>
  </div>
  <p class="cost-note">Všetky pevné modely: doprava, inštalácia, termokryt a&nbsp;logo na mieru, 12 filtrov a&nbsp;2 roky záruka v&nbsp;cene.</p>
</section>

<section class="detail-band">
  <div class="l">
    <p class="warn">Pri ochoreniach srdca, vysokom tlaku alebo v tehotenstve sa pred použitím poraď s lekárom. Produkty nie sú zdravotnícke pomôcky.</p>
  </div>
  <div class="r">
    <div class="fact"><span>Materiál</span><b data-m-material>{m0["material"]}</b></div>
    <div class="fact"><span>Farba</span><b data-m-color_text>{m0["color_text"]}</b></div>
    <div class="fact"><span>Ovládanie</span><b>Displej a mobilná appka</b></div>
    <div class="fact"><span>Inštalácia</span><b>Dovezieme a zapojíme</b></div>
  </div>
</section>

<section class="prep" id="pred-kupou">
  <div class="prep-top">
    <span class="label muted">Pred kúpou</span>
    <h2 class="h2">Kam ju postavíš<span class="dot">.</span></h2>
    <p>Skontroluj si týchto päť vecí. Ak si nie si istý, <a href="mailto:daniel@offlab.sk?subject=Miesto%20pre%20frostbox.">pošli nám fotku miesta</a> a&nbsp;povieme ti, či to pôjde.</p>
  </div>
  <div class="prep-grid">
    <div class="prep-c"><span class="prep-n">01</span><h3>Zásuvka</h3><p><b>230&nbsp;V, 16&nbsp;A&nbsp;s&nbsp;uzemnením</b> a&nbsp;prúdovým chráničom. Ideálne samostatný okruh, ktorý nezdieľa s&nbsp;rýchlovarnou kanvicou ani práčkou.</p></div>
    <div class="prep-c"><span class="prep-n">02</span><h3>Vzduch okolo chladiča</h3><p>Chladič potrebuje dýchať. <b>Chiller Ultra:</b> aspoň 50&nbsp;cm vpredu a&nbsp;vzadu, 20&nbsp;cm po bokoch. <b>frostbox. steel pro:</b> 100&nbsp;cm vpredu, 20&nbsp;cm po bokoch. Nezakrývaj ho.</p></div>
    <div class="prep-c"><span class="prep-n">03</span><h3>Vnútri alebo vonku</h3><p><b>Chiller Ultra</b> má krytie IPX5 a&nbsp;beží aj pri −10&nbsp;°C, takže môže stáť vonku. <b>frostbox. steel pro</b> patrí do interiéru alebo vykúreného priestoru, pri mraze treba vodu vypustiť.</p></div>
    <div class="prep-c"><span class="prep-n">04</span><h3>Podlaha a&nbsp;cesta</h3><p>Liter vody váži kilogram, plná vaňa má <b>niekoľko stoviek kilogramov</b>. Potrebuje rovnú a&nbsp;pevnú plochu. Zmeraj aj dvere a&nbsp;chodbu, vaňa musí prejsť najužšou stranou.</p></div>
    <div class="prep-c"><span class="prep-n">05</span><h3>Hluk</h3><p>Chiller Ultra má <b>50&nbsp;dB</b>, ako tichý rozhovor. Do spálne ho nedávaj, na terasu, do garáže alebo technickej miestnosti áno. Koľko ťa vaňa stojí mesačne, nájdeš nižšie.</p></div>
  </div>
  <div class="prep-dims">
    <span class="label muted">Najužšia strana, ktorou vaňa prejde dverami</span>
    <ul>
      <li><b>frostbox.</b><span>66&nbsp;cm</span></li>
      <li><b>frostbox. pro</b><span>71&nbsp;cm</span></li>
      <li><b>frostbox. steel</b><span>61&nbsp;cm</span></li>
      <li><b>frostbox. steel pro</b><span>78&nbsp;cm</span></li>
      <li><b>frostbox. air</b><span>zbalená v&nbsp;taške</span></li>
    </ul>
  </div>
</section>

<section class="incl" id="v-cene">
  <div class="incl-l">
    <span class="label muted">V cene každej frostbox.</span>
    <h2 class="h2">Čo dostaneš<span class="dot">.</span></h2>
    <ul class="incl-list">
      <li><b>Vaňa s chladičom</b><span>Chiller Ultra alebo integrovaný chladič podľa modelu</span></li>
      <li><b>12 filtrov</b><span>Zásoba na 6 až 12 mesiacov</span></li>
      <li><b>Termokryt na mieru</b><span>Drží chlad, nečistoty a lístie mimo vody</span></li>
      <li><b>Logo na mieru</b><span>Tvoje meno, logo firmy alebo klubu na vani</span></li>
      <li><b>Doprava a inštalácia</b><span>Dovezieme, zapojíme a ukážeme ti, ako ju používať</span></li>
      <li><b>Záruka 2 roky</b><span>Servis zo Slovenska</span></li>
    </ul>
  </div>
  <div class="cost" data-cost>
    <span class="label muted">Elektrina a filtre</span>
    <h2 class="h2">Mesačná prevádzka<span class="dot">.</span></h2>
    <div class="cost-sum"><b data-cost-total>48 €</b><span>mesačne</span></div><p class="cost-first" data-cost-first>Kým minieš 12 filtrov z balenia, len 32 € mesačne za elektrinu.</p>
    <ul class="cost-rows">
      <li><span>Čerpadlo a filtrácia</span><span class="cost-k">120 W nonstop · 86 kWh</span><b data-cost-pump>17 €</b></li>
      <li><span>Chladenie</span><span class="cost-k">1 kWh za hodinu · <output data-cost-h>2 až 3</output> h denne</span><b data-cost-cool>12 až 18 €</b></li>
      <li><span>Filtre</span><span class="cost-k">15,90 € · <output data-cost-f>1 až 2</output>× mesačne</span><b data-cost-filt>16 až 32 €</b></li>
    </ul>
    <div class="cost-ctrl">
      <label>Chladenie denne <input type="range" min="1" max="5" step="0.5" value="2.5" data-in-h><output data-out-h>2,5 h</output></label>
      <label>Výmena filtra <input type="range" min="1" max="2" step="1" value="1" data-in-f><output data-out-f>1× mesačne</output></label>
      <label>Cena elektriny <input type="number" min="0.05" max="0.6" step="0.01" value="0.20" data-in-p inputmode="decimal"> € za kWh</label>
    </div>
    <p class="cost-note">Prvých 6 až 12 mesiacov filtre neplatíš, 12 ich je v cene. Potom stojí výmena 15,90 € s DPH. Čerpadlo beží nonstop, chladič len kým vodu schladí, v lete dlhšie, v zime kratšie.</p>
  </div>
</section>

<section class="features" style="padding-top:0">
  <div class="ph sticky has-img">{fill("frostbox-pro-g1", "frostbox. pro na terase", w=900, h=1200)}</div>
  <div class="list" style="padding-top:0">
    <h2 class="h2" style="width:100%;max-width:500px">Stavaný na každý deň<span class="dot">.</span></h2>
    {feature(fill("studio", "Ochladzovacia vaňa frostbox. a infrasauna v OFF. Studio", 900, 1600, 1600, 1067), ICON_CHECK, "Overené v štúdiu", "To isté vybavenie používame v OFF. Studio každý deň.")}
    {feature(fill("frostbox-g3", "frostbox. s termokrytom nainštalovaná v záhradnom domčeku"), ICON_PIN, "Dovezieme a nainštalujeme", "Vaňu privezieme, zapojíme a ukážeme ti nastavenie. Servis máš zo Slovenska.")}
  </div>
</section>

<section id="prislusenstvo" style="padding:24px var(--pad) 0;display:flex;flex-direction:column;gap:28px">
  <h2 class="label muted" style="margin:0">Príslušenstvo k frostbox.</h2>
  <div class="grid-products" style="padding:0">
    <div class="p-card"><div class="img has-photo">{photo("drops", "Podložka drops. pod vaňu", sizes="(max-width: 760px) 100vw, 33vw")}</div><div style="display:flex;flex-direction:column;gap:2px"><span class="n">Podložka drops<span class="dot">.</span></span><span class="d">Protišmyková, voda z nej rýchlo odteká · 126 × 56 cm</span><span class="pr">309 € s DPH</span></div><div class="buy buy-card" data-buy data-sku="drops"><button class="btn btn-outline" type="button" data-add>Do košíka</button><p class="buy-msg" role="status" aria-live="polite" data-buy-msg></p></div></div>
    <a class="p-card" href="ruby-rl-pro-1000.html"><div class="img has-photo">{photo("ruby-rl-pro-1000", "Red light panel ruby. RL PRO 1000", sizes="(max-width: 760px) 100vw, 33vw")}</div><div style="display:flex;flex-direction:column;gap:2px"><span class="n">ruby<span class="dot">.</span> RL PRO 1000</span><span class="d">Red light panel na celé telo · 153 × 42 cm</span><span class="pr">2 690 € s DPH</span></div></a>
  </div>
</section>
<section class="seo-block">
  <div class="seo-intro">
    <span class="label muted">Ochladzovacia vaňa</span>
    <h2 class="h2-xl">Ochladzovacia vaňa s chladičom domov<span class="dot">.</span></h2>
    <p>Ochladzovacia vaňa je vaňa na otužovanie, v ktorej sa ponoríš po krk do studenej vody. Rozdiel medzi lacným sudom a vaňou na roky robí chladič. Bez neho voda v lete hreje a v zime zamŕza a ty nosíš ľad. frostbox. drží nastavenú teplotu od 3 do 40 °C celý rok, vodu čistí filter a ozón a vaňa je pripravená vždy, keď prídeš. Rovnaké vane používame v OFF. Studio a stoja aj pri slovenskej futbalovej a hokejovej reprezentácii.</p>
  </div>
  <div class="acc"><details><summary>Ako vybrať ochladzovaciu vaňu domov?<span class="pm">{PLUS}</span></summary><p>Rozhodujú tri veci: chladič, filtrácia a miesto. Vaňa bez chladiča je len sud, do ktorého musíš nosiť ľad a v lete sa ti ohreje. Všetky modely frostbox. majú chladič, ktorý drží vodu od 3 do 40 °C, a filtráciu s ozónom, takže vodu nemeníš po každom použití.</p></details><details><summary>Aký je rozdiel medzi modelmi frostbox.?<span class="pm">{PLUS}</span></summary><p>frostbox. a frostbox. steel majú samostatný chladič Chiller Ultra vedľa vane. frostbox. pro a frostbox. steel pro majú chladič zabudovaný. Kompozitné modely sú biele alebo čierne, steel modely sú z nerezu. Rozmery a cenu každého modelu nájdeš vyššie v porovnaní.</p></details><details><summary>Potrebujem na vaňu niečo špeciálne?<span class="pm">{PLUS}</span></summary><p>Rovnú a pevnú plochu a zásuvku 230 V, 16 A s uzemnením a prúdovým chráničom. Ostatné nájdeš vyššie v časti Kam ju postavíš. Dovoz a inštalácia sú v cene.</p></details><details><summary>Aká teplota je na otužovanie najlepšia?<span class="pm">{PLUS}</span></summary><p>Začiatočníkom odporúčame 12 až 15 °C na 1 až 2 minúty a postupne pridávať. Podrobný postup na prvý mesiac nájdeš v článku <a href="ako-zacat-s-ladovou-vanou.html">Ako začať s ľadovou vaňou</a>.</p></details><details><summary>Aká je záruka a dá sa vaňa vyskúšať?<span class="pm">{PLUS}</span></summary><p>Záruka je 2 roky. Vaňu si môžeš vyskúšať v OFF. Studio v Banskej Bystrici.</p></details></div>
</section>
{from_blog("frostbox")}{cta_band()}
'''
    return page(FB_META[mid][0], FB_META[mid][1], f"{mid}.html", "frostbox", body, data_script + FROSTBOX_LD + (FAQ_FROSTBOX_LD if mid == "frostbox" else ""))


# ---------------------------------------------------------------- rad (ruby., tempo.)
def stock_badge(sku):
    from data import STOCK
    st = STOCK.get(sku)
    if not st:
        return ""
    txt = " · ".join(f"{k}&nbsp;{v}&nbsp;ks" for k, v in st.items()) if isinstance(st, dict) else f"{st}&nbsp;ks"
    return f'<span class="stock"><i></i>Skladom: {txt}</span>'


def delivery_note(sku):
    """Krátky riadok o dodaní pod cenou."""
    from data import STOCK
    pr = SHOP["products"].get(sku or "", {})
    if pr.get("delivery") == "install":
        return '<p class="dlv">Dovoz a&nbsp;inštalácia v&nbsp;cene. Termín dohodneme po objednávke.</p>'
    if STOCK.get(sku):
        return '<p class="dlv">Odosielame do 2 pracovných dní. Packeta, kuriér alebo osobný odber v&nbsp;Banskej Bystrici.</p>'
    return '<p class="dlv">Packeta, kuriér alebo osobný odber v&nbsp;Banskej Bystrici. Termín ti potvrdíme e-mailom.</p>'


def refs_for(*hrefs, label="Používa"):
    """Krátky riadok s realizáciami, ktoré majú presne tento model."""
    rs = [r for r in REALIZACIE if any(h in hrefs for h in r.get("hrefs", [r.get("href")]))]
    if not rs:
        return ""
    items = ", ".join(f'<a href="realizacie.html#{r["id"]}">{esc(r["pre"])}</a>' + (f' <span>({bdot(r["co"])})</span>' if len(hrefs) > 1 else "") for r in rs)
    return f'<p class="ref-mini"><b>{label}:</b> {items}</p>'


def variant(vid, kind, name, tag, text, rows, price, order_key, dark_img=False, extra="", choices=None, img_photo=None, h="h2", sticky_action="cart", crumbs="", h_kw="", refs=""):
    rows = [(k, v) for k, v in rows if "[" not in v]
    lis = "".join(f"<li><span>{k}</span><span>{v}</span></li>" for k, v in rows)
    if "[" in price:
        price = "Cena na dopyt"
    img = f'<div class="img">{art(kind)}</div>' if not dark_img else f'<div class="img" style="background:#1A1A1A">{art(kind, stroke="#FFFFFF", fill="#1A1A1A")}</div>'
    if img_photo:
        img = f'<div class="img has-photo">{photo(img_photo, re.sub("<[^>]+>", "", name) + " " + tag[:1].lower() + tag[1:], sizes="(max-width: 900px) 100vw, 60vw")}</div>'
    plain = re.sub("<[^>]+>", "", name)
    return f'''<section class="variant" id="{vid}" data-sticky="{plain}" data-sticky-action="{sticky_action}">
  <div class="variant-in">
    {img}
    <div class="variant-txt">
      {f'<div class="label crumbs">{crumbs}</div>' if crumbs else ''}
      <span class="label" style="color:#C9B39E">{tag}</span>
      <{h} class="n">{name}{f'<span class="h1-kw">{h_kw}</span>' if h_kw else ''}</{h}>
      <div class="price-row"><span class="price" data-sticky-price>{price}</span>{stock_badge(order_key)}</div>
      {delivery_note(None if choices else order_key)}
      {buy_block(sku=None if choices else order_key, choices=choices)}
      {refs}
      {pts(text) if not isinstance(text, str) else f'<p style="margin:0;color:#D6D6D6">{text}</p>'}
      {extra}
      {"<ul>" + lis + "</ul>" if lis else ""}
    </div>
  </div>
</section>
'''


def _ruby_name(it):
    return ('ruby<span class="dot">.</span> ' + it["name"]) if it["kind"] == "panel" else it["name"]


def ruby_cards(kind):
    out = ""
    for it in RUBY_ITEMS:
        if it["kind"] != kind:
            continue
        d = ("Red light panel · " if kind == "panel" else "") + it["size"]
        img = photo(it["photo"], ("ruby. " + it["name"] + (" stojan na red light panel" if it["kind"] == "stand" else " red light panel")), sizes="(max-width: 760px) 100vw, 33vw") if it.get("photo") else art(it["kind"])
        out += f'''<a class="p-card" href="{it["slug"]}">
      <div class="img{' has-photo' if it.get('photo') else ''}">{img}</div>
      <div style="display:flex;flex-direction:column;gap:2px"><span class="n">{_ruby_name(it)}</span><span class="d">{d}</span><span class="pr">{it["price"]} s DPH</span></div>
    </a>
    '''
    return out


def panel_details(it):
    sp = RUBY_SPECS[it["sku"]]
    leds = f'{sp["leds"]:,}'.replace(",", " ")
    rows = [("Model", "RL PRO " + it["name"].split()[-1]), ("Rozmery (v × š × h)", sp["dims"]), ("Počet LED", leds),
            ("Intenzita svetla", f'≥ {sp["irr"]} mW/cm² na 15 cm (údaj výrobcu, celé spektrum)'), ("Skutočný príkon", f'{sp["watt"]} W'),
            ("Hmotnosť", f'približne {sp["kg"]} kg')] + RUBY_COMMON + [("Záruka", "2 roky")]
    trs = "".join(f"<tr><th>{k}</th><td>{v}</td></tr>" for k, v in rows)
    return f'''<section class="panel-more">
  <div class="pm-text">
    <h2 class="h2">Pre koho je {it["name"]}<span class="dot">.</span></h2>
    {pts(sp["for"])}
    <h3>Ako ho používať</h3>
    {pts(sp["how"] + ["**Časovač** panel vypne sám", "**3 až 5-krát do týždňa**, pravidelnosť je dôležitejšia než dĺžka sedenia"])}
    <h3>Prečo práve tento</h3>
    {pts(sp["why"])}
    <h3>8 vlnových dĺžok v jednom paneli</h3>
    {pts(["**Červené svetlo (630 až 670 nm)** pôsobí hlavne v koži", "**Blízke infračervené (810 až 1060 nm)** preniká hlbšie, do svalov a kĺbov", "**Každú vlnovú dĺžku** zapneš, vypneš alebo stlmíš zvlášť", '**Čo robí ktorá** nájdeš v grafe nižšie a v článku <a href="red-light-terapia-ako-funguje.html">Red light terapia: ako funguje</a>'])}
  </div>
  <div class="pm-spec">
    <h3>Technické parametre</h3>
    <table class="spec-table">{trs}</table>
    <p class="muted" style="font-size:13px;margin:12px 0 0">Intenzita je údaj výrobcu pri meraní celého spektra vo vzdialenosti 15 cm. Pri väčšej vzdialenosti klesá.</p>
  </div>
</section>
'''


def ruby_item(it):
    sku = it["sku"]
    install = SHOP["products"][sku]["delivery"] == "install"
    delivery = "Dovoz a inštalácia v cene" if install else "Packeta alebo osobný odber v Banskej Bystrici"
    if it["kind"] == "panel":
        sp = RUBY_SPECS[sku]
        rows = [("Rozmer", sp["dims"]), ("Počet LED", f'{sp["leds"]:,}'.replace(",", " ")), ("Intenzita", f'≥ {sp["irr"]} mW/cm² na 15 cm'), ("Vlnové dĺžky", "8, od 630 do 1060 nm"), ("Ovládanie", "displej, appka, ovládač"), ("Záruka", "2 roky")]
        st = next(x for x in RUBY_ITEMS if x["sku"] == it["stand"])
        both = eur(SHOP["products"][sku]["price"] + SHOP["products"][st["sku"]]["price"])
        extra = f'''<div class="combo"><p style="margin:0;color:#BDBDBD">Panel so stojanom <a href="{st["slug"]}">{st["name"].replace("Stojan ", "")}</a> ({st["price"]}) spolu <b style="color:#fff">{both} s DPH</b>.</p>
      <div class="buy buy-card" data-buy data-sku="{st["sku"]}"><button class="btn btn-outline" type="button" data-add>Pridať aj stojan {st["name"].replace("Stojan ", "")}</button><p class="buy-msg" role="status" aria-live="polite" data-buy-msg></p></div></div>'''
        tag = "Red light panel"
    else:
        rows = [("Určený", it["size"]), ("Poloha panelu", "zvislo aj vodorovne, otáčanie o 360°"), ("Výška", "elektricky, ovládačom" if sku == "ms-300-pro" else "nastaviteľná ručne"), ("Doručenie", delivery)]
        extra = ""
        tag = "Stojan na panel"
    cur = ' aria-current="page"'
    others = "".join(f'<a class="chip" href="{x["slug"]}"{cur if x is it else ""}>{x["name"]}</a>' for x in RUBY_ITEMS)
    body = f'''{variant("detail", it["kind"], _ruby_name(it), tag, it.get("long", it["use"]), rows, it["price"] + " s DPH", sku, extra=extra, img_photo=it.get("photo"), h="h1", refs=refs_for(it["slug"]), crumbs=f'<a href="produkty.html">Produkty</a> / <a href="ruby.html">Svetlo</a> / {it["name"]}')}
{panel_details(it) if it["kind"] == "panel" else ""}
{wavelength_chart() if it["kind"] == "panel" else ""}
<section class="variant"><div class="ruby-chips"><span class="label muted">Ďalšie veľkosti</span><div>{others}</div></div></section>
<section class="detail-band" style="padding-bottom:0">
  <div class="l"><p class="warn">Produkty nie sú zdravotnícke pomôcky. Pri citlivosti na svetlo, užívaní liekov, ktoré ju zvyšujú, alebo v tehotenstve sa pred použitím poraď s lekárom.</p></div>
</section>
{cta_band()}
'''
    ld = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": [_product(("ruby. " + it["name"]) if it["kind"] == "panel" else it["name"], tag + " " + it["size"], f'{SHOP["products"][sku]["price"]/100:.2f}', it["slug"], photo=it.get("photo"), sku=sku),
        breadcrumb([("Domov", "index.html"), ("Svetlo", "ruby.html"), (it["name"], it["slug"])])]}, ensure_ascii=False) + '</script>\n'
    plain = ("ruby. " + it["name"]) if it["kind"] == "panel" else it["name"]
    title = (f'Red light panel {plain} · {it["size"]} | OFF. Lab' if it["kind"] == "panel" else f'{it["name"]} na red light panel ruby. | OFF. Lab')
    if it["kind"] == "panel":
        desc = f'{tag} ruby. {it["name"]}, {it["size"]}, {RUBY_SPECS[sku]["leds"]} LED, 8 vlnových dĺžok. {it["use"]} Cena {it["price"]} s DPH.'
    else:
        desc = f'{it["name"]}, {it["size"]}. {it["use"]} Cena {it["price"]} s DPH.'
    return page(title, desc, it["slug"], "ruby", body, ld)


GLOW_MODES = '''<div class="modes">
        <div class="mode"><b>Glow Boost</b><span class="label muted">červené + blízke infračervené svetlo</span><p>Na rozjasnenie pleti a jej odpočinutý, pevnejší vzhľad. Hodí sa ako večerná rutina, keď chceš vypnúť.</p></div>
        <div class="mode"><b>Clear Skin</b><span class="label muted">modré + blízke infračervené svetlo</span><p>Pre pleť so sklonom k nečistotám a mastnote. Pomáha jej k čistejšiemu a vyrovnanejšiemu vzhľadu.</p></div>
      </div>'''


def ruby():
    panels = [("RL PRO 100", "32 × 23 cm", "296 €"), ("RL PRO 300", "92 × 23 cm", "959 €"),
              ("RL PRO 600", "92 × 42 cm", "1 590 €"), ("RL PRO 1000", "153 × 42 cm", "2 690 €"), ("RL PRO 1200", "184 × 42 cm", "2 990 €"),
              ("RL PRO 2000", "189 × 58 cm", "3 329 €"), ("Stojan MS 300", "pre 100 až 600", "289 €"), ("Stojan MS 300 PRO", "pre 1000 až 2000, elektrická výška", "739 €")]
    plist = "".join(f'<li><span>{n} <span style="color:#8A8A8A">· {s}</span></span><span style="white-space:nowrap">{p}</span></li>' for n, s, p in panels)
    sizes = '<p class="size-note" style="margin:0">Sedem veľkostí, od panelu na stenu po panel na celé telo. Ceny s DPH.</p><ul>' + plist + '</ul>'
    body = f'''<section class="line-hero">
  <div style="display:flex;flex-direction:column;gap:16px">
    <div class="label crumbs"><a href="produkty.html">Produkty</a> / Svetlo</div>
    <h1 class="h1">ruby<span class="dot">.</span><span class="h1-kw">Red light panely, posteľ a maska</span></h1>
  </div>
  <p>Červené svetlo ako súčasť tvojej dennej rutiny. Ráno pri káve, po tréningu alebo večer pri čítaní. To isté svetlo, aké poznáš z OFF. Studio.</p>
</section>
<section class="variant" id="panely" style="padding-bottom:56px">
  <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-end;gap:24px;margin-bottom:28px">
    <h2 class="h2">ruby<span class="dot">.</span> panely</h2>
    <p style="margin:0;max-width:520px;color:#D6D6D6">Panel na stenu alebo stojan. Postavíš sa pred neho a necháš svetlo pracovať, časovač ho vypne sám. Panely majú 8 vlnových dĺžok od 630 do 1060 nm, dotykový displej, mobilnú appku a 2 roky záruku. Pre tvár je maska glow, pre štúdiá posteľ bed.</p>
  </div>
  <div class="grid-products" style="padding:0">
    {ruby_cards("panel")}
    <a class="p-card" href="ruby-glow.html" id="glow">
      <div class="img has-photo">{photo("ruby-glow", "ruby. glow red light maska na tvár", sizes="(max-width: 760px) 100vw, 33vw")}</div>
      <div style="display:flex;flex-direction:column;gap:2px"><span class="n">ruby<span class="dot">.</span> glow</span><span class="d">Red light maska na tvár · 4 vlnové dĺžky</span><span class="pr">299 € s DPH</span></div>
    </a>
    <a class="p-card" href="ruby-bed.html" id="bed">
      <div class="img has-photo">{photo("ruby-bed", "ruby. bed red light posteľ na celé telo", sizes="(max-width: 760px) 100vw, 33vw")}</div>
      <div style="display:flex;flex-direction:column;gap:2px"><span class="n">ruby<span class="dot">.</span> bed</span><span class="d">Posteľ s horným panelom · pre štúdiá</span><span class="pr">14 990 € s DPH</span></div>
    </a>
  </div>
  <h3 class="label muted" style="margin:48px 0 28px">Stojany</h3>
  <div class="grid-products" style="padding:0">
    {ruby_cards("stand")}
  </div>
</section>
{wavelength_chart()}<section class="detail-band" style="padding-bottom:0">
  <div class="l"><p class="statement">Desať minút párkrát do týždňa<span class="dot">.</span> <span class="grey">Toľko zvládneš aj v najnabitejšom týždni.</span></p></div>
  <div class="l"><p class="warn">Produkty nie sú zdravotnícke pomôcky. Pri citlivosti na svetlo, užívaní liekov, ktoré ju zvyšujú, alebo v tehotenstve sa pred použitím poraď s lekárom.</p></div>
</section>
{from_blog("ruby")}{cta_band()}
'''
    return page("ruby. red light panel a maska na tvár | OFF. Lab",
                "ruby. red light panely a maska ruby. glow. Červené svetlo ako súčasť dennej rutiny, rovnaké ako v OFF. Studio.",
                "ruby.html", "ruby", body, RUBY_LD)


AIR_ROWS = [("Rozmery", "160 × 80 × 70 cm nafúknutá"), ("Objem vody", "380 až 570 l"),
            ("Materiál", "5-vrstvové drop-stitch PVC, odolné voči UV"), ("Tvar", "šikmá strana na opretie chrbta"),
            ("Pre koho", "1 osoba v polosede"), ("Nafúknutie", "do 8 minút ručnou pumpou"),
            ("V balení", "taška, obojsmerná pumpa, súprava na opravu"),
            ("Chladenie", "ľad, alebo chladič Chiller Ultra v sete"),
            ("Doručenie", "kuriérom, set s chladičom dovezieme a nainštalujeme")]


def air_page():
    gal = gallery_tiles([("frostbox-air-g1", "frostbox. air v Recovery Room by OFF. na evente"),
                         ("frostbox-air-g2", "frostbox. air s krytom, pohľad zboku"),
                         ("frostbox-air-g3", "Vane frostbox. air v sprchách OFF. Studio"),
                         ("frostbox-air-set", "frostbox. air spolu s chladičom Chiller Ultra")])
    choose = buy_block(choices=["frostbox-air", "frostbox-air-set"], choice_label="Varianta")
    body = f'''<section class="variant" id="air" data-sticky="frostbox. air" data-sticky-action="cart">
  <div class="variant-in">
    <div class="img has-photo sq">{photo("frostbox-air", "Nafukovacia ochladzovacia vaňa frostbox. air", sizes="(max-width: 900px) 100vw, 60vw", eager=True, priority=True)}</div>
    <div class="variant-txt">
      <div class="label crumbs"><a href="produkty.html">Produkty</a> / <a href="frostbox.html">Chlad</a> / frostbox. air</div>
      <span class="label" style="color:#C9B39E">Nafukovacia vaňa</span>
      <h1 class="n">frostbox<span class="dot">.</span> air<span class="h1-kw">Nafukovacia ochladzovacia vaňa</span></h1>
      <div class="price-row"><span class="price" data-sticky-price>699 € s DPH</span></div>
      <p style="margin:0;color:#D6D6D6">Samotná vaňa 699 €, chladíš ľadom. Set s chladičom <a href="chiller-ultra.html">Chiller Ultra</a> za <b style="color:#fff">2 990 €</b> drží vodu od 3 °C sám, oproti kúpe zvlášť ušetríš 199 €.</p>
      {delivery_note("frostbox-air")}
      {choose}
      {pts(["**Nafúkneš ju do 8 minút** ručnou pumpou, po použití ju zbalíš do tašky", "**Pevné steny z drop-stitch materiálu**, dá sa o ne oprieť a vodu izolujú", "**Šikmá strana** slúži ako opierka chrbta", "**Do bytu, na chatu, do šatne aj na event**", "**Overená v Recovery Room by OFF.** na pretekoch a firemných akciách", "**S chladičom Chiller Ultra drží vodu od 3 °C sama**, inak chladíš ľadom"])}
      <ul>{"".join(f"<li><span>{k}</span><span>{v}</span></li>" for k, v in AIR_ROWS)}</ul>
    </div>
  </div>
</section>
<section class="air-gal"><div class="pdp-thumbs">{gal}</div></section>
<section class="detail-band" style="padding-bottom:0">
  <div class="l"><p class="statement">Ľad sa minie<span class="dot">.</span> <span class="grey">Chladič nie. Ak chceš ľadovú vodu 24/7, odporúčame set s Chiller Ultra.</span></p></div>
</section>
{cta_band()}
'''
    ld = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": [
        _product("frostbox. air", "Nafukovacia ochladzovacia vaňa 160 × 80 × 70 cm z drop-stitch PVC, s taškou, pumpou a súpravou na opravu", "699.00", "frostbox-air.html", photo="frostbox-air", sku="frostbox-air"),
        _product("frostbox. air + Chiller Ultra", "Set nafukovacej ochladzovacej vane frostbox. air a chladiča Chiller Ultra", "2990.00", "frostbox-air.html", photo="frostbox-air-set", sku="frostbox-air-set"),
        breadcrumb([("Domov", "index.html"), ("Chlad", "frostbox.html"), ("frostbox. air", "frostbox-air.html")])]}, ensure_ascii=False) + '</script>\n'
    return page("Nafukovacia ľadová vaňa frostbox. air | OFF. Lab",
                "Nafukovacia ochladzovacia vaňa frostbox. air za 699 € s taškou, pumpou a súpravou na opravu. Set s chladičom Chiller Ultra za 2 990 € s DPH.",
                "frostbox-air.html", "frostbox", body, ld)


CHILLER_ROWS = [("Chladenie", "3 kW, kompresor 1 HP"), ("Ohrev", "4 kW"), ("Teplota vody", "3 až 40 °C"),
                ("Vychladenie", "300 l z 20 na 3 °C za 3,5 h"), ("Filtrácia", "filter 20 µm a ozón"),
                ("Čerpadlo", "24 V DC, 150 W"), ("Krytie", "IPX5, odolný voči UV"), ("Hlučnosť", "50 dB"),
                ("Príkon", "1,19 kW"), ("Rozmery", "71 × 40 × 45 cm"), ("Hmotnosť", "45 kg"), ("Farba", "biela"),
                ("Doručenie", "Dovoz a inštalácia v cene")]


def chiller_page():
    sizes = '<p class="size-note" style="margin:0">Hodí sa k vaniam frostbox., frostbox. steel a frostbox. air. K vlastnej vani nie je určený. Pripojíš ho hadicami, ktoré dodávame, do 5 minút.</p>'
    body = f'''{variant("detail", "chiller", "Chiller Ultra", "Chladič a ohrev vody", ["**Pripojíš ho do 5 minút** hadicami, ktoré dodávame", "**Ľad už nosiť nemusíš**, vodu schladí sám", "**300 l vody z 20 na 3 °C za 3,5 hodiny**, potom teplotu drží sám", "**Vie aj ohrievať**, až na 40 °C", "**Filter a ozón** čistia vodu", "**Môže stáť vonku**: krytie IPX5, znesie slnko aj mráz do −10 °C", "**Dotykový displej** na nastavenie teploty"], CHILLER_ROWS, "2 490 € s DPH", "chiller-ultra", extra=sizes, img_photo="chiller-ultra", h="h1", crumbs='<a href="produkty.html">Produkty</a> / <a href="frostbox.html">Chlad</a> / Chiller Ultra')}
<section class="detail-band" style="padding-bottom:0">
  <div class="l"><p class="statement">Už máš vaňu<span class="dot">?</span> <span class="grey">Chladič k nej dovezieme, zapojíme a ukážeme ti, ako ho nastaviť.</span></p></div>
</section>
{cta_band()}
'''
    ld = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": [
        _product("Chiller Ultra", "Chladič a ohrev vody k ochladzovacej vani, 3 kW chladenie, 4 kW ohrev, 3 až 40 °C, filter a ozón, IPX5", "2490.00", "chiller-ultra.html", photo="chiller-ultra", sku="chiller-ultra"),
        breadcrumb([("Domov", "index.html"), ("Chlad", "frostbox.html"), ("Chiller Ultra", "chiller-ultra.html")])]}, ensure_ascii=False) + '</script>\n'
    return page("Chladič Chiller Ultra k ľadovej vani | OFF. Lab",
                "Chladič Chiller Ultra k ochladzovacej vani: 300 l vody z 20 na 3 °C za 3,5 h, ohrev do 40 °C, filter a ozón, IPX5 aj do exteriéru. 2 490 € s DPH s dovozom.",
                "chiller-ultra.html", "frostbox", body, ld)

BED_ROWS = [("V&nbsp;sete", "posteľ RL PRO 2000 L-B a horný panel RL PRO 2000 L na stojane"),
            ("Posteľ", "190 × 70,5 × 68 cm, 1 152 LED, 183,9 mW/cm² na povrchu"),
            ("Horný panel", "192 × 64 cm, 1 152 LED, 135,2 mW/cm² na 15 cm"),
            ("Výška panela", "108 až 156 cm nad zemou, nastaviteľná"),
            ("Vlnové dĺžky", "9: 480, 590, 630, 660, 670, 810, 830, 850 a 1060 nm"),
            ("Nastavenie", "každá vlnová dĺžka 0 až 100 %, pulz 1 až 10 000 Hz"),
            ("Ovládanie", "dotykový displej, appka cez Bluetooth, diaľkový ovládač"),
            ("Časovač", "1 až 30 minút, prednastavené scény"),
            ("Nosnosť postele", "do 200 kg"), ("Hmotnosť", "posteľ 160 kg, panel so stojanom 127 kg, oboje na kolieskach"),
            ("Príkon", "2 × 1 650 W, každý kus na samostatnom 16 A okruhu"),
            ("Farba", "čierna alebo biela"),
            ("V&nbsp;balení", "opierka hlavy v tvare U, 2 mäkké podušky, ochranné okuliare, 2 diaľkové ovládače, káble, návod"),
            ("Doručenie", "dovezieme, zložíme, zapojíme a zaškolíme personál"),
            ("Záruka", "2 roky")]


def bed_page():
    gal = gallery_tiles([("ruby-bed-g1", "ruby. bed s horným panelom v recovery štúdiu"),
                         ("ruby-bed-g2", "Klient leží medzi posteľou a horným panelom ruby. bed"),
                         ("ruby-bed-g3", "Samotná posteľ ruby. bed bez horného panela"),
                         ("ruby-bed-g4", "ruby. bed s horným panelom, pohľad spredu")])
    rows = "".join(f"<li><span>{k}</span><span>{re.sub(r'(?<=\s)([aAiIkKoOsSuUvVzZ]) ', r'\1&nbsp;', v)}</span></li>" for k, v in BED_ROWS)
    body = f'''<section class="variant" id="bed" data-sticky="ruby. bed" data-sticky-action="offer">
  <div class="variant-in">
    <div class="img has-photo sq">{photo("ruby-bed", "Red light posteľ ruby. bed s horným panelom", sizes="(max-width: 900px) 100vw, 60vw", eager=True, priority=True)}</div>
    <div class="variant-txt">
      <div class="label crumbs"><a href="produkty.html">Produkty</a> / <a href="ruby.html">Svetlo</a> / ruby. bed</div>
      <span class="label" style="color:#C9B39E">Pre štúdiá, fitness a wellness</span>
      <h1 class="n">ruby<span class="dot">.</span> bed<span class="h1-kw">Red light posteľ s horným panelom</span></h1>
      <div class="price-row"><span class="price" data-sticky-price>14 990 € s DPH</span><span class="muted" style="font-size:14px">bez DPH 12 186,99 €</span></div>
      {delivery_note("ruby-bed")}
      <a class="btn btn-white btn-lg btn-block" href="pre-firmy.html?produkt=ruby-bed&amp;farba=čierna#dopyt" data-offer-link>Vyžiadať ponuku pre firmu</a>
      {buy_block(sku="ruby-bed")}
      <p style="margin:0;color:#8A8A8A;font-size:14px">Ponuka na mieru: pôdorys miesta, doprava, montáž, zaškolenie personálu a&nbsp;servis.</p>
      {pts(["**Svetlo zospodu aj zhora**: posteľ svieti na chrbát, horný panel na hruď a nohy", "**Klient si ľahne a nič nedrží**, za jedno sedenie má svetlo na celom tele", "**9 vlnových dĺžok** od modrej 480&nbsp;nm po blízke infračervené 1060&nbsp;nm", "**Každú vlnovú dĺžku a pulz** nastavíš zvlášť, alebo zvolíš hotovú scénu", "**183,9 mW/cm² na povrchu postele**, najvyššia intenzita v rade ruby.", "**Posteľ aj panel spustíš naraz** z displeja, appky alebo diaľkovým ovládačom", "**Horný panel na stojane s kolieskami** odsunieš, keď posteľ používaš samostatne"])}
      <ul>{rows}</ul>
    </div>
  </div>
</section>
<section class="incl roi" id="navratnost" data-roi data-roi-price="14990">
  <div class="incl-l">
    <span class="label muted">Pre štúdiá a fitness</span>
    <h2 class="h2">Kedy sa ti investícia vráti<span class="dot">.</span></h2>
    <p style="margin:0;color:#D6D6D6;max-width:520px">Nastav si dĺžku a cenu sedenia a počet klientov za deň. Hneď uvidíš, koľko posteľ zarobí a za koľko mesiacov zaplatí sama seba.</p>
    <ul class="incl-list roi-stats">
      <li><span>Tržba za deň</span><b data-roi-day>150 €</b></li>
      <li><span>Tržba za mesiac</span><b data-roi-month>3 900 €</b></li>
      <li><span>Sedení na zaplatenie postele</span><b data-roi-n>1 000</b></li>
      <li><span>Posteľ svieti denne</span><b data-roi-h>3 h 20 min</b></li>
    </ul>
  </div>
  <div class="cost">
    <span class="label muted">Návratnosť</span>
    <div class="cost-sum"><b data-roi-months>3,8</b><span data-roi-unit>mesiaca</span></div>
    <p class="cost-first" data-roi-first>Po 1 000 sedeniach, to je 100 dní prevádzky.</p>
    <div class="cost-ctrl">
      <label>Dĺžka sedenia <input type="range" min="10" max="30" step="5" value="20" data-roi-in-len><output data-roi-out-len>20 min</output></label>
      <label>Cena sedenia <input type="range" min="5" max="50" step="1" value="15" data-roi-in-price><output data-roi-out-price>15 €</output></label>
      <label>Sedení za deň <input type="range" min="1" max="30" step="1" value="10" data-roi-in-n><output data-roi-out-n>10</output></label>
      <label>Otvorené dní v mesiaci <input type="range" min="10" max="31" step="1" value="26" data-roi-in-d><output data-roi-out-d>26</output></label>
    </div>
    <p class="cost-warn" data-roi-warn hidden></p>
    <p class="cost-note">Orientačný výpočet: tržba za sedenia proti cene postele 14 990 € s DPH. Nepočíta nájom, energiu ani personál. Ak si platiteľ DPH, pomer vychádza rovnako aj bez DPH.</p>
  </div>
</section>
<section class="air-gal"><div class="pdp-thumbs">{gal}</div></section>
<section class="detail-band" style="padding-bottom:0">
  <div class="l"><p class="statement">Služba, na ktorú sa klienti vracajú<span class="dot">.</span> <span class="grey">Jedno sedenie trvá 10 až 20 minút, klient pri ňom len leží a svetlo má zospodu aj zhora. Posteľ zvládne desiatky sedení denne bez obsluhy navyše.</span></p></div>
  <div class="l"><p class="warn">Produkty nie sú zdravotnícke pomôcky. Pri citlivosti na svetlo, užívaní liekov, ktoré ju zvyšujú, alebo v tehotenstve sa pred použitím poraď s lekárom. Pri modrom svetle vždy používaj ochranné okuliare.</p></div>
</section>
<section class="variant"><div class="ruby-chips"><span class="label muted">Panely ruby.</span><div>{"".join(f'<a class="chip" href="{x["slug"]}">{x["name"]}</a>' for x in RUBY_ITEMS if x["kind"] == "panel")}</div></div></section>
{from_blog("ruby")}{cta_band()}
'''
    ld = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": [
        _product("ruby. bed", "Red light posteľ s horným panelom, 9 vlnových dĺžok, 2 × 1 152 LED", "14990.00", "ruby-bed.html", photo="ruby-bed", sku="ruby-bed"),
        breadcrumb([("Domov", "index.html"), ("Svetlo", "ruby.html"), ("ruby. bed", "ruby-bed.html")])]}, ensure_ascii=False) + '</script>\n'
    return page("ruby. bed red light posteľ pre štúdiá | OFF. Lab",
                "Red light posteľ ruby. bed s horným panelom pre štúdiá, fitness a wellness: svetlo zospodu aj zhora, 9 vlnových dĺžok, displej aj appka. 14 990 € s DPH s dovozom a inštaláciou.",
                "ruby-bed.html", "ruby", body, ld)


def glow_page():
    body = f'''{variant("detail", "mask", 'ruby<span class="dot">.</span> glow', "Red light maska na tvár", ["**Nasadíš, zapneš a oddychuješ**, ruky máš voľné", "**10 minút štyrikrát do týždňa**, podľa výrobcu", "**Bez kábla**, batéria na 40 minút"], [("Vlnové dĺžky", "460, 665, 850 a 1064 nm"), ("Diódy", "236"), ("Režimy", "Glow Boost · Clear Skin"), ("Batéria", "40 min, nabíjanie cez USB 3,5 h"), ("Hmotnosť", "408 g, potravinársky silikón"), ("Ovládanie", "aj na diaľkovom ovládači")], "299 € s DPH", "ruby-glow", extra=GLOW_MODES, img_photo="ruby-glow", h="h1", crumbs='<a href="produkty.html">Produkty</a> / <a href="ruby.html">Svetlo</a> / ruby. glow')}
<section class="variant"><div class="ruby-chips"><span class="label muted">Panely ruby.</span><div>{"".join(f'<a class="chip" href="{x["slug"]}">{x["name"]}</a>' for x in RUBY_ITEMS if x["kind"] == "panel")}</div></div></section>
<section class="detail-band" style="padding-bottom:0">
  <div class="l"><p class="statement">Desať minút párkrát do týždňa<span class="dot">.</span> <span class="grey">Toľko zvládneš aj v najnabitejšom týždni.</span></p></div>
  <div class="l"><p class="warn">Produkty nie sú zdravotnícke pomôcky. Pri citlivosti na svetlo, užívaní liekov, ktoré ju zvyšujú, alebo v tehotenstve sa pred použitím poraď s lekárom.</p></div>
</section>
{from_blog("ruby")}{cta_band()}
'''
    ld = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": [
        _product("ruby. glow", "Red light maska na tvár so 4 vlnovými dĺžkami", "299.00", "ruby-glow.html", photo="ruby-glow", sku="ruby-glow"),
        breadcrumb([("Domov", "index.html"), ("Svetlo", "ruby.html"), ("ruby. glow", "ruby-glow.html")])]}, ensure_ascii=False) + '</script>\n'
    return page("ruby. glow red light maska na tvár | OFF. Lab",
                "Red light maska ruby. glow: 236 diód, 4 vlnové dĺžky, režimy Glow Boost a Clear Skin, batéria na 40 minút. Cena 299 € s DPH.",
                "ruby-glow.html", "ruby", body, ld)


TEMPO_SIZES = '<p class="size-note" style="margin:0">Veľkosti: M do 180 cm · L nad 180 cm. V balení taška na prenášanie. <a href="tempo.html#velkost">Ako vybrať veľkosť</a></p>'
TEMPO_NAMES = {"pro": "tempo. pro", "air": "tempo. air", "beat": "tempo. beat", "beat-mini": "tempo. beat mini"}


def tempo_variant(key, detail=False):
    sizes = TEMPO_SIZES
    kw = dict(h="h1", crumbs=f'<a href="produkty.html">Produkty</a> / <a href="tempo.html">Kompresia</a> / {TEMPO_NAMES[key]}') if detail else {}
    if key == "pro":
        return variant("pro", "pants", 'tempo<span class="dot">.</span> pro', "Kompresné nohavice", ["**8 komôr**, ktoré sa postupne stláčajú od chodidla nahor", "**Jedna riadiaca jednotka** pre obe nohy, ľahneš si a zapneš program", "**Tlak 30 až 260 mmHg**, jednotlivé komory vypneš alebo zosilníš", "**6 programov** a čas od 10 do 90 minút", "**Dotykový displej aj appka** na ovládanie"], [("Komory", "8"), ("Tlak", "30 až 260 mmHg"), ("Programy", "6, čas 10 až 90 min"), ("Ovládanie", "jedna jednotka pre obe nohy, displej a appka"), ("Batéria", "8 a viac sedení po 15 min"), ("Veľkosti", "M · L")], "619 € s DPH", "tempo-pro", dark_img=True, extra=sizes, img_photo="tempo-pro", refs=refs_for("tempo-pro.html"), **kw)
    if key == "air":
        return variant("air", "pants_air", 'tempo<span class="dot">.</span> air', "Kompresné nohavice · bezdrôtové", ["**Bez hadíc a káblov**, voľne sa hýbeš, aj na gauči alebo na cestách", "**Vlastná jednotka na každej nohe** so 4 komorami, nastavíš ich zvlášť", "**Tlak 30 až 240 mmHg** a 5 programov", "**Tichý chod pod 45 dB**, pri nich pokojne pozeráš film", "**Farebný displej aj appka** na ovládanie"], [("Komory", "4 na každej nohe"), ("Tlak", "30 až 240 mmHg"), ("Programy", "5"), ("Ovládanie", "dve samostatné jednotky, displej a appka"), ("Hlučnosť", "pod 45 dB"), ("Batéria", "4 a viac sedení po 15 min"), ("Veľkosti", "M · L")], "549 € s DPH", "tempo-air", dark_img=True, extra=sizes, img_photo="tempo-air", refs=refs_for("tempo-air.html"), **kw)
    if key == "beat":
        return variant("beat", "gun", 'tempo<span class="dot">.</span> beat', "Masážna pištoľ · hot &amp; cold", ["**Hot &amp; cold hlavica**: teplo pred tréningom na rozohriatie, chlad po ňom na upokojenie svalu", "**Chlad 20, 15 alebo 10 °C**, modré svetlo na hlavici", "**Teplo 42, 46 alebo 50 °C**, červené svetlo na hlavici", "**Teplo, chlad aj vibrácie zapneš zvlášť** alebo spolu, každé sa po 15 minútach samo vypne", "**5 rýchlostí a 5 nadstavcov** na lýtka, stehná, chrbát aj chodidlá"], [("Chlad", "20 / 15 / 10 °C"), ("Teplo", "42 / 46 / 50 °C"), ("Rýchlosti", "5, 1 800 až 3 000 ot./min"), ("Nadstavce", "5 vrátane hot &amp; cold hlavice"), ("Výkon", "35 W, bezuhlíkový motor"), ("Batéria", "2 400 mAh: masáž 3 až 4 h, chlad 3 až 4 h, teplo 8 až 9 h"), ("Nabíjanie", "USB-C, 4 až 6 h"), ("Hmotnosť", "776 g"), ("Rozmery", "202 × 169 × 52 mm")], "219 € s DPH", "tempo-beat", dark_img=True, img_photo="tempo-beat", refs=refs_for("tempo-beat.html"), **kw)
    if key == "beat-mini":
        return variant("beat-mini", "gun_mini", 'tempo<span class="dot">.</span> beat mini', "Masážna pištoľ · na cesty", ["**Kompaktná a bez kábla**, zmestí sa do tašky na tréning aj do kufra", "**Batéria až na 8 hodín** masáže, dva články po 2&nbsp;000&nbsp;mAh", "**Nabíjaš ju cez USB-C** ako telefón, netreba vlastnú nabíjačku", "**4 rýchlosti a 4 nadstavce** na lýtka, stehná, chrbát aj plecia", "**Bezuhlíkový motor** s amplitúdou 6&nbsp;mm"], [("Rýchlosti", "4"), ("Nadstavce", "4"), ("Amplitúda", "6 mm"), ("Motor", "bezuhlíkový"), ("Batéria", "2 × 2 000 mAh, 7,4 V, až 8 h"), ("Nabíjanie", "USB-C"), ("Hmotnosť", "840 g"), ("Farba", "čierna")], "119 € s DPH", "tempo-beat-mini", dark_img=True, img_photo="tempo-beat-mini", refs=refs_for("tempo-beat-mini.html"), **kw)


TEMPO_CMP = {
    "pants": ("tempo. pro alebo tempo. air", "Rozdiel 70 €. pro má jednu riadiacu jednotku s hadicami a 8 komôr, air má na každej nohe vlastnú bezdrôtovú jednotku. Doma na gauči stačia obe, pro dáva viac tlaku a dlhšiu výdrž, air ťa nedrží pri jednotke.",
              ["tempo-pro.html", "tempo-air.html"], ["tempo. pro", "tempo. air"],
              [("Cena s DPH", "619 €", "549 €"), ("Riadenie", "jedna jednotka pre obe nohy, hadice", "vlastná jednotka na každej nohe, bez hadíc"),
               ("Komory", "8 na nohu", "4 na nohu"), ("Tlak", "30 až 260 mmHg", "30 až 240 mmHg"), ("Programy", "6, čas 10 až 90 min", "5"),
               ("Batéria", "8 a viac sedení po 15 min", "4 a viac sedení po 15 min"), ("Prenosnosť", "na doma a do šatne", "aj na cesty, voľne sa hýbeš"),
               ("V balení", "nohavice, jednotka, taška", "nohavice, 2 jednotky, taška"), ("Veľkosti", "M · L", "M · L")]),
    "guns": ("tempo. beat alebo tempo. beat mini", "beat má hot &amp; cold hlavicu, ktorá hreje aj chladí. beat mini je čistá masážna pištoľ na cesty s dlhšou výdržou.",
             ["tempo-beat.html", "tempo-beat-mini.html"], ["tempo. beat", "tempo. beat mini"],
             [("Cena s DPH", "219 €", "119 €"), ("Funkcie", "masáž, chlad 10 až 20 °C, teplo 42 až 50 °C", "masáž"),
              ("Rýchlosti", "5", "4"), ("Nadstavce", "5 vrátane hot &amp; cold hlavice", "4"),
              ("Výdrž", "masáž 3 až 4 h", "až 8 h"), ("Nabíjanie", "USB-C, 4 až 6 h", "USB-C"), ("Hmotnosť", "776 g", "840 g")]),
}


def tempo_cmp(kind, current=None):
    title, lead, hrefs, names, rows = TEMPO_CMP[kind]
    head = "".join(f'<th scope="col"><a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{n}</a></th>' for h, n in zip(hrefs, names))
    trs = "".join(f'<tr><th scope="row">{k}</th><td>{a}</td><td>{b}</td></tr>' for k, a, b in rows)
    return f'''<section class="t-cmp" id="porovnanie-{kind}">
  <div class="prep-top"><span class="label muted">Porovnanie</span><h2 class="h2">{title}<span class="dot">?</span></h2><p>{lead}</p></div>
  <table class="spec-table t-cmp-table"><thead><tr><th scope="col"><span class="sr">Parameter</span></th>{head}</tr></thead><tbody>{trs}</tbody></table>
</section>'''


TEMPO_SIZE_GUIDE = '''<section class="t-size" id="velkost">
  <div class="prep-top"><span class="label muted">Veľkosť nohavíc</span><h2 class="h2">M alebo L<span class="dot">?</span></h2>
  <p>Pri tempo. pro aj tempo. air rozhoduje výška. <b>M</b> je do 180&nbsp;cm, <b>L</b> nad 180&nbsp;cm. Nohavicu si natiahni až po slabiny, komory majú sedieť od chodidla po stehno.</p>
  <p>Si na hranici 180&nbsp;cm, máš dlhšie nohy než trup alebo silné stehná? Napíš nám výšku a&nbsp;obvod stehna, poradíme. Alebo si obe veľkosti vyskúšaj v&nbsp;OFF. Studio.</p>
  <div style="display:flex;flex-wrap:wrap;gap:10px"><a class="btn btn-outline" href="objednavka.html?produkt=tempo-air#dopyt">Poradiť s veľkosťou</a></div></div>
</section>'''

TEMPO_WARN = '''<section class="detail-band" style="padding-bottom:0">
  <div class="l"><p class="warn">Produkty nie sú zdravotnícke pomôcky. Pri problémoch s cievami, trombóze, zraneniach alebo v tehotenstve sa pred použitím poraď s lekárom.</p></div>
</section>'''


def tempo():
    body = f'''<section class="line-hero">
  <div style="display:flex;flex-direction:column;gap:16px">
    <div class="label crumbs"><a href="produkty.html">Produkty</a> / Kompresia</div>
    <h1 class="h1">tempo<span class="dot">.</span><span class="h1-kw">Kompresné nohavice a masážne pištole</span></h1>
  </div>
  <p>Kompresné nohavice a masážne pištole na doma. Keď máš po tréningu, zápase alebo dlhej ceste ťažké nohy a stuhnuté svaly.</p>
</section>
<section class="variant" style="padding-bottom:0"><div class="grid-products" style="padding:0">
  {"".join(f'<a class="p-card" href="tempo-{k}.html"><div class="img has-photo">{photo("tempo-" + k, TEMPO_NAMES[k], sizes="(max-width: 760px) 50vw, 25vw")}</div><div style="display:flex;flex-direction:column;gap:2px"><span class="n">{bdot(TEMPO_NAMES[k])}</span><span class="d">{d}</span><span class="pr">{pr} s DPH</span></div></a>' for k, d, pr in [("pro", "Kompresné nohavice · 8 komôr", "619 €"), ("air", "Kompresné nohavice · bezdrôtové", "549 €"), ("beat", "Masážna pištoľ · hot &amp; cold", "219 €"), ("beat-mini", "Masážna pištoľ · na cesty", "119 €")])}
</div></section>
{tempo_cmp("pants")}
{tempo_cmp("guns")}
{TEMPO_SIZE_GUIDE}
{tempo_variant("pro")}
{tempo_variant("air")}
{tempo_variant("beat")}
{tempo_variant("beat-mini")}
<section class="detail-band" style="padding-bottom:0">
  <div class="l"><p class="statement">Ťažké nohy po zápase<span class="dot">?</span> <span class="grey">Pol hodina v nohaviciach a na druhý deň sa budeš cítiť ako nový.</span></p></div>
  <div class="l"><p class="warn">Produkty nie sú zdravotnícke pomôcky. Pri problémoch s cievami, trombóze, zraneniach alebo v tehotenstve sa pred použitím poraď s lekárom.</p></div>
</section>
{from_blog("tempo")}{cta_band()}
'''
    return page("Kompresné nohavice a masážne pištole tempo. | OFF. Lab",
                "Kompresné nohavice tempo. pro (619 €) a tempo. air (549 €), masážne pištole tempo. beat od 119 €. Porovnanie, veľkosti a regenerácia po tréningu doma.",
                "tempo.html", "tempo", body, TEMPO_LD)


TEMPO_PAGES = {
    "pro": ("Kompresné nohavice tempo. pro · 8 komôr | OFF. Lab", "Kompresné nohavice tempo. pro: 8 komôr, tlak 30 až 260 mmHg, 6 programov, displej aj appka. 619 € s DPH, taška v balení.", "pants"),
    "air": ("Bezdrôtové kompresné nohavice tempo. air | OFF. Lab", "Bezdrôtové kompresné nohavice tempo. air: vlastná jednotka na každej nohe, 4 komory, tlak 30 až 240 mmHg, 5 programov. 549 € s DPH.", "pants"),
    "beat": ("Masážna pištoľ tempo. beat · hot &amp; cold | OFF. Lab", "Masážna pištoľ tempo. beat s hlavicou, ktorá chladí na 10 °C a hreje na 50 °C. 5 rýchlostí, 5 nadstavcov, USB-C. 219 € s DPH.", "guns"),
    "beat-mini": ("Malá masážna pištoľ tempo. beat mini | OFF. Lab", "Kompaktná masážna pištoľ tempo. beat mini: 4 rýchlosti, 4 nadstavce, batéria až 8 hodín, nabíjanie USB-C. 119 € s DPH.", "guns"),
}


def tempo_detail(key):
    title, desc, kind = TEMPO_PAGES[key]
    others = "".join(f'<a class="chip" href="tempo-{k}.html"{" aria-current=\"page\"" if k == key else ""}>{n}</a>' for k, n in TEMPO_NAMES.items())
    body = f'''{tempo_variant(key, detail=True)}
{tempo_cmp(kind, current=f"tempo-{key}.html")}
{TEMPO_SIZE_GUIDE if kind == "pants" else ""}
<section class="variant"><div class="ruby-chips"><span class="label muted">Ďalšie z tempo.</span><div>{others}<a class="chip" href="tempo.html">Porovnať všetky</a></div></div></section>
{TEMPO_WARN}
{from_blog("tempo")}{cta_band()}
'''
    ld_item = [x for x in TEMPO_LD_ITEMS if x["sku"] == "tempo-" + key]
    ld = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": ld_item + [breadcrumb([("Domov", "index.html"), ("Kompresia", "tempo.html"), (TEMPO_NAMES[key], f"tempo-{key}.html")])]}, ensure_ascii=False) + '</script>\n'
    return page(title, desc, f"tempo-{key}.html", "tempo", body, ld)


# ---------------------------------------------------------------- čo je pre mňa
def compare():
    def a(href, t):
        return f'<a href="{href}">{t}</a>'
    rows = [
        ("Ráno, naštartovať deň", [a("frostbox.html", "frostbox."), a("ruby.html#panely", "ruby.")], None),
        ("Po tréningu", [a("frostbox.html", "frostbox."), "–", a("tempo-pro.html", "tempo. pro") + a("tempo-beat.html", "tempo. beat")], None),
        ("Večer, vypnúť", ["–", a("ruby.html#panely", "ruby.") + a("ruby-glow.html", "ruby. glow"), a("tempo-pro.html", "tempo. pro")], None),
        ("Na cestách", ["–", a("ruby-glow.html", "ruby. glow"), a("tempo-air.html", "tempo. air") + a("tempo-beat-mini.html", "tempo. beat mini")], None),
        ("Málo miesta doma", ["–", a("ruby.html#panely", "ruby.") + a("ruby-glow.html", "ruby. glow"), a("tempo-air.html", "tempo. air") + a("tempo-beat.html", "tempo. beat")], None),
    ]
    trs = ""
    for label, cells, _ in rows:
        if len(cells) == 2:
            cells = cells + ["–"]
        tds = "".join(f"<td>{c}</td>" for c in cells)
        trs += f'<tr><th scope="row">{label}</th>{tds}</tr>'
    trs += f'<tr><th scope="row">Fitness centrá, športové kluby, hotely a wellness</th><td colspan="3" class="zone">{a("pre-firmy.html", "Zóna na mieru")} Navrhneme ju, dovezieme a nainštalujeme.</td></tr>'
    body = f'''<section class="compare">
  <div class="compare-head">
    <h1 class="h2-xl">Čo je pre mňa?</h1>
    <p>Vyber si moment, miesto a rozpočet. Ukážeme ti najviac tri veci, ktoré k tomu sedia. Odpoveď môžeš kedykoľvek zmeniť.</p>
  </div>
  <div class="table-wrap cmp-desktop">
    <table class="cmp">
      <thead><tr>
        <th scope="col"><span class="label">Kedy</span></th>
        <th scope="col"><span class="label">Chlad</span><span class="display">frostbox<span class="dot">.</span></span></th>
        <th scope="col"><span class="label">Svetlo</span><span class="display">ruby<span class="dot">.</span></span></th>
        <th scope="col"><span class="label">Kompresia</span><span class="display">tempo<span class="dot">.</span></span></th>
      </tr></thead>
      <tbody>{trs}</tbody>
    </table>
  </div>
  <div class="adv" data-adv>
    <div class="adv-q"><span class="label">1. Kedy chceš byť OFF<span class="dot">?</span></span><div class="adv-c" data-q="sit">
      <button type="button" class="chip" data-v="trening" aria-pressed="true">Po tréningu</button><button type="button" class="chip" data-v="rano" aria-pressed="false">Ráno</button><button type="button" class="chip" data-v="vecer" aria-pressed="false">Večer, vypnúť</button><button type="button" class="chip" data-v="cesty" aria-pressed="false">Na cestách</button><button type="button" class="chip" data-v="firma" aria-pressed="false">Pre firmu alebo klub</button></div></div>
    <div class="adv-q"><span class="label">2. Kde to bude<span class="dot">?</span></span><div class="adv-c" data-q="space">
      <button type="button" class="chip" data-v="byt" aria-pressed="false">Byt, málo miesta</button><button type="button" class="chip" data-v="dom" aria-pressed="true">Dom, terasa, garáž</button><button type="button" class="chip" data-v="firma" aria-pressed="false">Fitko, štúdio, klub</button></div></div>
    <div class="adv-q"><span class="label">3. Rozpočet<span class="dot">?</span></span><div class="adv-c" data-q="budget">
      <button type="button" class="chip" data-v="300" aria-pressed="false">do 300 €</button><button type="button" class="chip" data-v="1000" aria-pressed="false">do 1 000 €</button><button type="button" class="chip" data-v="5000" aria-pressed="false">do 5 000 €</button><button type="button" class="chip" data-v="99999" aria-pressed="true">nerozhoduje</button></div></div>
    <div class="adv-out" aria-live="polite"><span class="label muted" data-adv-title>Hodí sa ti</span><div class="adv-res" data-adv-res></div></div>
  </div>
  <div style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:16px">
    <p class="muted" style="margin:0;font-size:14px">Nevieš sa rozhodnúť? Vyskúšaj si to v štúdiu.</p>
    <a class="btn btn-beige" href="{SITE["studio_url"]}">Vyskúšať v OFF. Studio</a>
  </div>
</section>
{cta_band()}
'''
    adv_data = [
        ("frostbox.html", "frostbox", "frostbox.", 4290, ["trening", "rano"], ["dom", "firma"], "Ľadová voda 3 °C kedykoľvek, chladič Chiller Ultra stojí vedľa vane."),
        ("frostbox-steel-pro.html", "frostbox-steel-pro", "frostbox. steel pro", 6090, ["trening", "firma"], ["dom", "firma"], "Nerez a integrovaný chladič, najmenší pôdorys z pevných vaní."),
        ("frostbox-pro.html", "frostbox-pro", "frostbox. pro", 7390, ["trening", "rano", "firma"], ["dom", "firma"], "Chladič zabudovaný vo vani, stačí zásuvka. Používa ju futbalová reprezentácia."),
        ("frostbox-air.html", "frostbox-air", "frostbox. air", 699, ["trening", "rano", "cesty"], ["byt", "dom", "firma"], "Nafukovacia, po použití ju zbalíš do tašky. S chladičom v sete za 2 990 €."),
        ("ruby-rl-pro-300.html", "ruby-rl-pro-300", "ruby. RL PRO 300", 959, ["rano", "vecer"], ["byt", "dom"], "Úzky panel na stenu, svetlo na trup alebo tvár za 10 minút."),
        ("ruby-rl-pro-1000.html", "ruby-rl-pro-1000", "ruby. RL PRO 1000", 2690, ["rano", "vecer", "trening"], ["dom", "firma"], "Panel na celé telo. So stojanom ho postavíš vedľa postele aj masážneho stola."),
        ("ruby-rl-pro-2000.html", "ruby-rl-pro-2000", "ruby. RL PRO 2000", 3329, ["trening", "firma"], ["dom", "firma"], "Najväčší panel, svetlo na celé telo naraz."),
        ("ruby-glow.html", "ruby-glow", "ruby. glow", 299, ["vecer", "cesty"], ["byt", "dom"], "Maska na tvár bez kábla, ruky máš voľné."),
        ("ruby-bed.html", "ruby-bed", "ruby. bed", 14990, ["firma"], ["firma"], "Posteľ so svetlom zospodu aj zhora, služba pre štúdiá a fitká."),
        ("tempo-pro.html", "tempo-pro", "tempo. pro", 619, ["trening", "vecer", "firma"], ["byt", "dom", "firma"], "8 komôr a najvyšší tlak, ľahneš si po tréningu a zapneš program."),
        ("tempo-air.html", "tempo-air", "tempo. air", 549, ["trening", "cesty", "vecer"], ["byt", "dom", "firma"], "Bez hadíc a káblov, voľne sa v nich hýbeš aj na cestách."),
        ("tempo-beat.html", "tempo-beat", "tempo. beat", 219, ["trening", "rano"], ["byt", "dom", "firma"], "Masážna pištoľ, ktorá hreje pred tréningom a chladí po ňom."),
        ("tempo-beat-mini.html", "tempo-beat-mini", "tempo. beat mini", 119, ["cesty", "trening"], ["byt", "dom", "firma"], "Malá pištoľ do tašky, batéria až na 8 hodín."),
    ]
    adv_js = '<script>window.OFFLAB_ADV=' + json.dumps([{"href": h, "img": f"assets/img/{img}-700.webp", "name": n, "price": pr, "sit": si, "space": sp, "why": w} for h, img, n, pr, si, sp, w in adv_data], ensure_ascii=False) + ';</script>\n'
    return page("Čo je pre mňa? Porovnanie produktov | OFF. Lab",
                "Ľadová vaňa, red light panel alebo kompresné nohavice? Porovnaj produkty OFF. Lab podľa toho, kedy regeneruješ: ráno, po tréningu, večer aj na cestách.",
                "co-je-pre-mna.html", "", body, adv_js)


def firm_form(title="Vyžiadať ponuku", lead="Stačí kontakt, mesto a typ prevádzky. Ozveme sa čo najskôr s návrhom zostavy a cenou."):
    return f'''<section class="firm-form" id="dopyt">
  <div class="order-l">
    <span class="label" style="color:#C9B39E">Nezáväzný dopyt</span>
    <h2 class="h2-xl">{title}<span class="dot">.</span></h2>
    <p class="lead">{lead} Nič neplatíš vopred.</p>
    <form class="form" name="firmy" method="POST" action="dakujeme.html" enctype="multipart/form-data" data-netlify="true" netlify-honeypot="firma-web" data-order-form data-phone="{SITE["phone"]}" novalidate>
      <input type="hidden" name="form-name" value="firmy">
      <input type="hidden" name="produkt" value="" data-prefill-product>
      <p hidden><label>Nevypĺňaj: <input name="firma-web"></label></p>
      <p class="prefill" data-prefill-show hidden></p>
      <div class="grid">
        <label class="field"><span class="label">Meno</span><input type="text" name="meno" autocomplete="name"></label>
        <label class="field"><span class="label">E-mail</span><input type="email" name="email" autocomplete="email" inputmode="email"></label>
        <label class="field"><span class="label">Telefón</span><input type="tel" name="telefon" autocomplete="tel" inputmode="tel"></label>
        <label class="field"><span class="label">Mesto</span><input type="text" name="mesto" autocomplete="address-level2"></label>
      </div>
      <label class="field"><span class="label">Typ prevádzky</span><select name="typ" required data-prefill-typ>
        <option value="">Vyber</option><option value="klub">Športový klub</option><option value="fitness">Fitness centrum</option><option value="hotel">Hotel alebo wellness</option><option value="studio">Štúdio, fyzioterapia</option><option value="firma">Firma, kancelária</option><option value="domacnost">Domácnosť</option></select></label>
      <details class="opt-fields"><summary>Doplniť plochu, fotku, termín a rozpočet <span class="opt">nepovinné</span></summary>
        <div class="grid">
          <label class="field"><span class="label">Plocha miestnosti</span><input type="text" name="plocha" placeholder="napríklad 20 m²"></label>
          <label class="field"><span class="label">Termín</span><input type="text" name="termin" placeholder="napríklad marec 2027"></label>
          <label class="field"><span class="label">Rozpočet</span><input type="text" name="rozpocet" placeholder="napríklad do 10 000 €"></label>
          <label class="field"><span class="label">Fotka priestoru</span><input type="file" name="fotka" accept="image/*"></label>
        </div>
      </details>
      <label class="field"><span class="label">Poznámka <span class="opt">čo chceš ponúkať, koľko ľudí denne</span></span><textarea name="poznamka" rows="3"></textarea></label>
      <label class="consent"><input type="checkbox" name="suhlas" value="ano" required><span>Súhlasím so spracovaním údajov na účel odpovede na dopyt. <a href="ochrana-sukromia.html">Ochrana súkromia</a></span></label>
      <p class="form-error" role="alert" hidden data-form-error></p>
      <button class="btn btn-white btn-lg" type="submit" style="align-self:flex-start">Odoslať nezáväzný dopyt</button>
      <p class="size-note" style="margin:0">Radšej e-mail alebo telefón? <a href="mailto:{SITE["email"]}">{SITE["email"]}</a> · <a href="tel:{SITE["phone_href"]}">{SITE["phone"]}</a></p>
    </form>
  </div>
</section>'''


FIRM_SETS = [
    ("Malá regenerácia", "Šatňa klubu alebo fitko", [("2×", "tempo. pro", "tempo-pro.html", 61900), ("2×", "tempo. beat", "tempo-beat.html", 21900)]),
    ("Chlad, svetlo, kompresia", "Fitko alebo menšie štúdio", [("1×", "frostbox. air + Chiller Ultra", "frostbox-air.html", 299000), ("1×", "tempo. pro", "tempo-pro.html", 61900), ("1×", "ruby. RL PRO 600", "ruby-rl-pro-600.html", 159000)]),
    ("Regeneračná zóna", "Klub, hotel, wellness", [("1×", "frostbox. steel pro", "frostbox-steel-pro.html", 609000), ("1×", "ruby. RL PRO 1200", "ruby-rl-pro-1200.html", 299000), ("1×", "stojan MS 300 PRO", "ruby-stojan-ms-300-pro.html", 73900), ("2×", "tempo. pro", "tempo-pro.html", 61900)]),
]


def pre_firmy():
    sets = ""
    for name, who, items in FIRM_SETS:
        total = sum(int(q[0]) * c for q, n, h, c in items)
        lis = "".join(f'<li><span>{q} <a href="{h}">{bdot(n)}</a></span><span>{eur(int(q[0]) * c)}</span></li>' for q, n, h, c in items)
        sets += f'<div class="fset"><span class="label muted">{who}</span><h3>{name}</h3><ul>{lis}</ul><div class="fset-sum"><span>Spolu s DPH</span><b>{eur(total)}</b></div></div>'
    case_items = [("1×", "frostbox. pro", 739000), ("1×", "ruby. bed", 1499000), ("4×", "tempo. pro", 61900)]
    case_total = sum(int(q[0]) * c for q, n, c in case_items)
    case_lis = "".join(f'<li><span>{q} {bdot(n)}</span><span>{eur(int(q[0]) * c)}</span></li>' for q, n, c in case_items)
    kat_map = {"klub": ["sport"], "fitness": ["fitness"], "hotel": ["studio"], "firma": ["sport", "studio"]}
    refs = "".join(f'<a class="fref" href="realizacie.html#{r["id"]}" data-fkat="{r["kat"]}">{_ref_media(r, "(max-width: 760px) 50vw, 25vw")}<span><b>{esc(r["pre"])}</b><small>{bdot(r["co"])}</small></span></a>' for r in REALIZACIE if r["kat"] != "domov" and r.get("photo"))
    body = f'''<section class="line-hero">
  <div style="display:flex;flex-direction:column;gap:16px">
    <div class="label crumbs"><a href="index.html">Domov</a> / Pre firmy</div>
    <h1 class="h2-xl" style="max-width:900px">Vytvoríme vám vlastnú regeneračnú zónu<span class="dot">.</span></h1>
  </div>
  <p>Pre športové kluby, fitness centrá, hotely, wellness aj firmy. Navrhneme zostavu podľa priestoru a počtu ľudí, dovezieme ju, zapojíme, zaškolíme personál a postaráme sa o servis.</p>
  <div style="display:flex;flex-wrap:wrap;gap:10px"><a class="btn btn-white btn-lg" href="#dopyt">Vyžiadať ponuku</a><a class="btn btn-outline btn-lg" href="#zostavy">Pozrieť zostavy</a></div>
</section>
<section class="fsteps">
  <div><span class="prep-n">01</span><h3>Návrh</h3><p>Z fotky a rozmerov priestoru navrhneme zostavu a rozloženie. Povieme, čo treba na elektrinu a podlahu.</p></div>
  <div><span class="prep-n">02</span><h3>Dodanie</h3><p>Vane a postele dovezieme sami, menšie produkty pošleme. Termín dohodneme podľa skladu.</p></div>
  <div><span class="prep-n">03</span><h3>Inštalácia a zaškolenie</h3><p>Zapojíme, nastavíme a ukážeme personálu, ako s vybavením pracovať a čo hovoriť klientom.</p></div>
  <div><span class="prep-n">04</span><h3>Servis</h3><p>Záruka 2 roky a servis zo Slovenska. Filtre a spotrebný materiál doobjednáš u nás.</p></div>
</section>
<section class="fpick" data-fpick>
  <span class="label muted">Kde nás už nájdeš</span>
  <h2 class="h2">Aká je vaša prevádzka<span class="dot">?</span></h2>
  <div class="adv-c"><button type="button" class="chip" aria-pressed="true" data-f="all">Všetko</button><button type="button" class="chip" aria-pressed="false" data-f="sport" data-typ="klub">Klub</button><button type="button" class="chip" aria-pressed="false" data-f="fitness" data-typ="fitness">Fitness centrum</button><button type="button" class="chip" aria-pressed="false" data-f="studio" data-typ="hotel">Hotel, wellness, štúdio</button></div>
  <div class="frefs">{refs}</div>
</section>
<section class="fsets" id="zostavy">
  <div class="prep-top"><span class="label muted">Príklady zostáv</span><h2 class="h2">S čím začať<span class="dot">.</span></h2><p>Súčet katalógových cien s DPH. Pre firmy pripravíme ponuku na mieru podľa priestoru a počtu kusov.</p></div>
  <div class="fset-grid">{sets}</div>
</section>
<section class="fcase">
  <div class="prep-top"><span class="label muted">Príkladová zostava</span><h2 class="h2">Recovery štúdio na kľúč<span class="dot">.</span></h2>
  <p>Ľadová vaňa, red light posteľ a štyri kompresné nohavice. Klienti sa striedajú a jeden človek obslúži celú miestnosť. Koľko zarobí samotná posteľ, si spočítaš na <a href="ruby-bed.html#navratnost">stránke ruby. bed</a>.</p></div>
  <div class="fset"><ul>{case_lis}</ul><div class="fset-sum"><span>Vybavenie spolu s DPH</span><b>{eur(case_total)}</b></div>
  <p class="cost-note">Bez stavebných úprav a elektroinštalácie. Tie zabezpečuje prevádzka, rozsah ti povieme pri návrhu.</p></div>
</section>
{firm_form()}
{cta_band()}
'''
    return page("Regeneračná zóna pre firmy, kluby a fitness | OFF. Lab",
                "Regeneračná zóna na kľúč pre športové kluby, fitness centrá, hotely a wellness: ľadové vane, red light a kompresia. Návrh, dodanie, inštalácia a servis.",
                "pre-firmy.html", "firmy", body)


# ---------------------------------------------------------------- objednávka
def order():
    checks = "".join(f'<label class="check"><input type="checkbox" name="zaujem" value="{v}"><span>{t}</span></label>' for v, t in ORDER_OPTIONS)
    body = f'''<section class="order">
  <div class="order-l">
    <span class="label" style="color:#C9B39E" id="dopyt">Nezáväzný dopyt</span>
    <h1 class="h2-xl">Povedz nám svoju predstavu<span class="dot">.</span></h1>
    <p class="lead">Vyplň formulár a ozveme sa čo najskôr. Spolu dohodneme model, termín a doručenie. Nič neplatíš vopred.</p>
    <form class="form" name="objednavka" method="POST" action="dakujeme.html" data-netlify="true" netlify-honeypot="firma-web" data-order-form data-phone="{SITE["phone"]}" novalidate>
      <input type="hidden" name="form-name" value="objednavka">
      <p hidden><label>Nevypĺňaj: <input name="firma-web"></label></p>
      <fieldset>
        <legend class="label" style="color:#fff;margin-bottom:12px">Mám záujem o</legend>
        <div class="checks">{checks}</div>
      </fieldset>
      <div class="grid">
        <label class="field"><span class="label">Meno</span><input type="text" name="meno" autocomplete="name"></label>
        <label class="field"><span class="label">E-mail</span><input type="email" name="email" autocomplete="email" inputmode="email"></label>
        <label class="field"><span class="label">Telefón</span><input type="tel" name="telefon" autocomplete="tel" inputmode="tel"></label>
        <label class="field"><span class="label">Mesto</span><input type="text" name="mesto" autocomplete="address-level2"></label>
      </div>
      <label class="field"><span class="label">Poznámka <span class="opt">napríklad model, farba, kam to bude</span></span><textarea name="poznamka" rows="3"></textarea></label>
      <label class="consent"><input type="checkbox" name="suhlas" value="ano" required><span>Súhlasím so spracovaním údajov na účel odpovede na dopyt. <a href="ochrana-sukromia.html">Ochrana súkromia</a></span></label>
      <p class="form-error" role="alert" hidden data-form-error></p>
      <button class="btn btn-white btn-lg" type="submit" style="align-self:flex-start">Chcem nezáväznú ponuku</button>
    </form>
  </div>
  <div class="contact-card" id="kontakt">
    <span class="label" style="color:#5C5C5C">Kontakt</span>
    <picture class="contact-photo"><source srcset="assets/img/david-daniel-postava.webp" type="image/webp"><img src="assets/img/david-daniel-postava.jpg" width="280" height="419" alt="Dávid Daniel, spoluzakladateľ OFF. Lab, opretý o frostbox" loading="lazy" decoding="async"></picture>
    <div style="display:flex;flex-direction:column;gap:4px">
      <span class="display" style="font-weight:700;font-size:32px;line-height:1.1">{SITE["owner"]}</span>
      <span style="color:#5C5C5C">Spoluzakladateľ OFF. Lab a OFF. Studio</span>
    </div>
    <div style="display:flex;flex-direction:column;gap:4px;font-size:18px;font-weight:500">
      {f'<a href="mailto:{SITE["email"]}">{SITE["email"]}</a>' if SITE["email"] else ""}
      <a href="tel:{SITE["phone_href"]}">{SITE["phone"]}</a>
    </div>
    <div class="co">{SITE["company"]}<br>{SITE["address"]}<br>{SITE["ids"]}<br>{SITE["register"]}</div>
  </div>
</section>
'''
    return page("Nezáväzný dopyt a kontakt | OFF. Lab",
                "Napíš nám, o čo máš záujem. Ozveme sa a dohodneme model, termín, doručenie a inštaláciu. Firmám pripravíme ponuku na mieru.",
                "objednavka.html", "", body)


def thanks():
    body = '''<section class="prose" style="padding-bottom:40px">
  <span class="label" style="color:#C9B39E">Odoslané</span>
  <h1 class="h2-xl" style="margin-top:20px">Ďakujeme. Ozveme sa<span class="dot">.</span></h1>
  <p style="font-size:17px">Tvoj dopyt máme. Ozveme sa čo najskôr a dohodneme ďalší postup.</p>
  <p style="display:flex;flex-wrap:wrap;gap:10px;margin-top:32px"><a class="btn btn-white" href="index.html">Späť na úvod</a><a class="btn btn-outline" href="https://www.offstudio.sk">Medzitým do OFF. Studio</a></p>
</section>
'''
    return page("Ďakujeme | OFF. Lab", "Dopyt sme prijali.", "dakujeme.html", "", body, '<meta name="robots" content="noindex">\n')


def not_found():
    body = '''<section class="prose" style="padding-bottom:40px">
  <span class="label" style="color:#C9B39E">404</span>
  <h1 class="h2-xl" style="margin-top:20px">Táto stránka je OFF<span class="dot">.</span></h1>
  <p style="font-size:17px">Nenašli sme ju. Skús začať odznova.</p>
  <p style="margin-top:32px"><a class="btn btn-white" href="index.html">Na úvod</a></p>
</section>
'''
    return page("Stránka nenájdená | OFF. Lab", "Stránka neexistuje.", "404.html", "", body, '<meta name="robots" content="noindex">\n')


def privacy():
    body = f'''<section class="prose">
  <p class="note-box">Návrh textu. Pred spustením predaja ho skontroluje právnik.</p>
  <h1 class="h2-xl">Ochrana súkromia<span class="dot">.</span></h1>
  <p>Tu vysvetľujeme, ako spracúvame osobné údaje, ktoré nám dáš pri nákupe, v klientskej zóne alebo cez formulár na tomto webe.</p>
  <h2>Kto údaje spracúva</h2>
  <p>{SITE["company"]}, {SITE["address"]}, {SITE["ids"]}, {SITE["register"][0].lower() + SITE["register"][1:]}. Kontakt: {SITE["email"]}, {SITE["phone"]}.</p>
  <h2>Nákup v e-shope</h2>
  <p>Meno, e-mail, telefón, adresa, prípadne údaje firmy a poznámka k objednávke. Potrebujeme ich na vybavenie objednávky, doručenie, faktúru a reklamácie. Právny základ je plnenie zmluvy (čl. 6 ods. 1 písm. b) GDPR) a plnenie zákonných povinností (písm. c). Účtovné doklady uchovávame 10 rokov, ako to vyžaduje zákon o účtovníctve.</p>
  <p>Pri kúpe darčekového poukazu spracúvame meno, e-mail a telefón kupujúceho a nepovinne meno obdarovaného a venovanie, ktoré vytlačíme na poukaz. Kód poukazu posielame e-mailom cez Brevo. Právny základ a doba uchovávania sú rovnaké ako pri objednávke.</p>
  <h2>Klientska zóna</h2>
  <p>Ak si založíš účet, spracúvame tvoj e-mail a údaje, ktoré si doň uložíš (meno, telefón, adresa, údaje firmy). V účte ti zobrazujeme objednávky, faktúry a poukazy spojené s tvojím e-mailom. Prihlasuješ sa odkazom, ktorý ti pošleme e-mailom, heslo neukladáme. Právny základ je plnenie zmluvy o účte (čl. 6 ods. 1 písm. b) GDPR). Účet si môžeš kedykoľvek zmazať priamo v klientskej zóne. Zmažeme prihlásenie, uložené údaje aj súhlas s e-mailami. Objednávky a faktúry uchovávame ďalej podľa zákona.</p>
  <h2>Novinky e-mailom</h2>
  <p>Novinky a ponuky ti posielame len vtedy, keď nám na to dáš súhlas (čl. 6 ods. 1 písm. a) GDPR), napríklad pri registrácii. Evidujeme e-mail, krstné meno (ak ho uvedieš), dátum a znenie súhlasu. Súhlas zrušíš kedykoľvek v klientskej zóne v časti „E-maily a súkromie“ alebo odkazom v každom e-maile. Po zrušení ti marketingové e-maily prestaneme posielať. E-maily k objednávke ti chodia aj bez súhlasu.</p>
  <h2>Dopyt cez formulár</h2>
  <p>Meno, e-mail, telefón, mesto a text poznámky. Používame ich len na odpoveď na tvoj dopyt. Ak sa nedohodneme na kúpe, údaje vymažeme najneskôr do 12 mesiacov.</p>
  <h2>Kto sa k údajom dostane</h2>
  <ul>
    <li>Stripe Payments Europe, Limited (Írsko): spracúva platby a posiela potvrdenia a faktúry. Údaje o karte vidí len Stripe, my nie.</li>
    <li>Packeta Slovakia s. r. o.: ak zvolíš doručenie cez Packetu, dostane meno, telefón, e-mail a adresu alebo výdajné miesto.</li>
    <li>Sendinblue SAS / Brevo (Francúzsko): posiela e-maily k objednávke (potvrdenie, zmena stavu, odoslanie), kódy darčekových poukazov, potvrdenie o odstúpení od zmluvy, prihlasovacie odkazy do klientskej zóny a novinky tým, ktorí s nimi súhlasili.</li>
    <li>PostHog Cloud EU (servery v Nemecku): anonymné meranie návštevnosti webu bez cookies. Nezbiera meno, e-mail ani telefón a IP adresu neukladá.</li>
    <li>Netlify, Inc. (USA): prevádzkuje web a ukladá záznamy objednávok, dopytov a odstúpení od zmluvy. Prenos do USA prebieha na základe rámca ochrany osobných údajov EÚ – USA a štandardných zmluvných doložiek.</li>
  </ul>
  <p>Údaje nepredávame a nepoužívame na reklamu.</p>
  <h2>Tvoje práva</h2>
  <p>Máš právo na prístup k údajom, ich opravu, vymazanie, obmedzenie spracúvania, prenosnosť a právo namietať. Napíš nám na {SITE["email"]}. Sťažnosť môžeš podať na Úrad na ochranu osobných údajov SR, Hraničná 12, 820 07 Bratislava.</p>
  <h2>Cookies a košík</h2>
  <p>Obsah košíka si web pamätá v tvojom prehliadači (local storage), aby si o neho neprišiel pri prechode medzi stránkami. Nepoužívame analytické ani reklamné cookies. Návštevnosť meriame anonymne cez PostHog bez cookies, takže nevieme, kto si, a nevieme ťa sledovať medzi dňami. Ak sa prihlásiš do klientskej zóny, uložíme nevyhnutnú cookie, ktorá ťa drží prihláseného 60 dní. Platobná stránka Stripe používa vlastné nevyhnutné cookies na bezpečnosť platby. Ak v budúcnosti pridáme reklamné meranie (napríklad Meta pixel), najprv ťa požiadame o súhlas.</p>
</section>
'''
    return page("Ochrana súkromia | OFF. Lab", "Ako OFF. Lab spracúva osobné údaje pri nákupe, platbe a z kontaktného formulára. Tvoje práva a kontakt.", "ochrana-sukromia.html", "", body)


NOINDEX = '<meta name="robots" content="noindex">\n'


def cart_page():
    body = '''<section class="shop-wrap">
  <div class="label crumbs"><a href="produkty.html">Produkty</a> / Košík</div>
  <h1 class="h2-xl">Košík<span class="dot">.</span></h1>
  <div class="cart" data-cart-page>
    <p class="muted" data-cart-empty hidden>Košík je prázdny. <a href="produkty.html">Pozri si produkty</a>.</p>
    <ul class="cart-list" data-cart-list></ul>
    <div class="cart-sum" data-cart-sum hidden>
      <div class="sum-row"><span>Medzisúčet s DPH</span><b data-cart-subtotal></b></div>
      <p class="muted" style="margin:0;font-size:14px" data-cart-ship-note></p>
      <a class="btn btn-white btn-lg" href="pokladna.html">Pokračovať k pokladni</a>
    </div>
  </div>
</section>
'''
    return page("Košík | OFF. Lab", "Tvoj košík v OFF. Lab.", "kosik.html", "", body, NOINDEX)


def checkout_page():
    pk = SHOP["packeta_api_key"]
    packeta_js = '<script src="https://widget.packeta.com/v6/www/js/library.js" defer></script>\n' if pk else ""
    body = f'''<section class="shop-wrap">
  <div class="label crumbs"><a href="kosik.html">Košík</a> / Pokladňa</div>
  <h1 class="h2-xl">Pokladňa<span class="dot">.</span></h1>
  <p class="form-error" role="alert" data-cancel-msg hidden>Platba nebola dokončená. Objednávka zostala v košíku, môžeš to skúsiť znova.</p>
  <div class="checkout" data-checkout>
    <form class="form checkout-form ph-no-capture" novalidate data-checkout-form>
      <div class="acct-box ph-no-capture" data-acct-box hidden></div>
      <fieldset class="co-step">
        <legend class="label">1. Kontakt</legend>
        <div class="grid">
          <label class="field"><span class="label">Meno a priezvisko</span><input name="name" autocomplete="name" required></label>
          <label class="field"><span class="label">E-mail</span><input type="email" name="email" autocomplete="email" required></label>
          <label class="field"><span class="label">Telefón</span><input type="tel" name="phone" autocomplete="tel" required></label>
        </div>
      </fieldset>
      <fieldset class="co-step">
        <legend class="label">2. Adresa</legend>
        <div class="grid">
          <label class="field"><span class="label">Ulica a číslo</span><input name="street" autocomplete="street-address" required></label>
          <label class="field"><span class="label">Mesto</span><input name="city" autocomplete="address-level2" required></label>
          <label class="field"><span class="label">PSČ</span><input name="zip" autocomplete="postal-code" inputmode="numeric" required></label>
        </div>
        <p class="size-note" style="margin:0">Doručujeme na Slovensko. Na túto adresu vystavíme faktúru a pri dovoze a inštalácii k tebe prídeme.</p>
        <label class="consent"><input type="checkbox" data-company-toggle><span>Nakupujem na firmu</span></label>
        <div class="grid" data-company hidden>
          <label class="field"><span class="label">Názov firmy</span><input name="company" autocomplete="organization"></label>
          <label class="field"><span class="label">IČO</span><input name="ico" inputmode="numeric"></label>
          <label class="field"><span class="label">DIČ</span><input name="dic"></label>
          <label class="field"><span class="label">IČ DPH <span class="opt">ak si platiteľ</span></span><input name="icdph"></label>
        </div>
      </fieldset>
      <fieldset class="co-step">
        <legend class="label">3. Doručenie</legend>
        <div class="radio-list" data-ship-options></div>
        <div class="packeta-pick" data-packeta hidden>
          <button class="btn btn-outline" type="button" data-packeta-btn>Vybrať výdajné miesto</button>
          <p class="muted" style="margin:0;font-size:14px" data-packeta-name>Výdajné miesto zatiaľ nie je vybrané.</p>
        </div>
      </fieldset>
      <fieldset class="co-step">
        <legend class="label">4. Platba</legend>
        <div class="radio-list">
          <label class="radio-card"><input type="radio" name="method" value="card" checked><span><b>Kartou, Apple Pay alebo Google Pay</b><small>Zaplatíš na zabezpečenej stránke Stripe. Objednávku vybavíme hneď.</small></span></label>
          <label class="radio-card"><input type="radio" name="method" value="transfer"><span><b>Bankovým prevodom</b><small>Stripe ti ukáže a pošle e-mailom údaje na platbu. Tovar odošleme po pripísaní platby, zvyčajne do 1 až 2 pracovných dní.</small></span></label>
        </div>
      </fieldset>
      <fieldset class="co-step">
        <legend class="label">5. Poznámka</legend>
        <label class="field"><span class="label">Poznámka <span class="opt">nepovinné, napríklad kam bude vaňa stáť</span></span><textarea name="note" rows="3"></textarea></label>
      </fieldset>
      <p class="size-note" style="margin:0">Na tovar máš zákonnú zodpovednosť predávajúceho za vady 2 roky. Od zmluvy môžeš ako spotrebiteľ odstúpiť do 14 dní od prevzatia, okrem výnimiek v obchodných podmienkach (tovar s logom na mieru, hygienicky balený tovar po otvorení).</p>
      <label class="consent"><input type="checkbox" name="terms" required><span>Súhlasím s <a href="obchodne-podmienky.html">obchodnými podmienkami</a> a beriem na vedomie <a href="ochrana-sukromia.html">ochranu súkromia</a>.</span></label>
      <p class="form-error" role="alert" data-co-error hidden></p>
      <p class="size-note" style="margin:0">Máš <a href="poukazy.html">darčekový poukaz</a>? Kód zadáš na ďalšej, platobnej stránke cez „Pridať propagačný kód“.</p>
      <button class="btn btn-white btn-lg" type="submit" style="align-self:flex-start" data-co-submit>Objednať s povinnosťou platby</button>
      <p class="size-note" style="margin:0">Po kliknutí ťa presmerujeme na platbu cez Stripe. Údaje o karte nevidíme ani neukladáme.</p>
    </form>
    <aside class="co-summary" aria-label="Zhrnutie objednávky">
      <span class="label muted">Tvoja objednávka</span>
      <ul class="co-items" data-co-items></ul>
      <div class="sum-row"><span>Doprava</span><b data-co-ship>—</b></div>
      <div class="sum-row sum-total"><span>Spolu s DPH</span><b data-co-total></b></div>
      <div class="sum-row muted" style="font-size:13px"><span>z toho DPH {VAT_RATE} %</span><span data-co-vat></span></div>
      <a class="link" href="kosik.html" style="font-size:14px">Upraviť košík</a>
    </aside>
  </div>
</section>
<form name="eshop-objednavka" data-netlify="true" netlify-honeypot="bot-field" hidden>
  <input name="bot-field"><input name="objednavka"><input name="meno"><input name="email"><input name="telefon"><input name="adresa"><input name="firma"><input name="polozky"><input name="doprava"><input name="platba"><input name="spolu"><textarea name="poznamka"></textarea>
</form>
'''
    return page("Pokladňa | OFF. Lab", "Dokončenie objednávky v OFF. Lab.", "pokladna.html", "", body, NOINDEX + packeta_js)


def order_done():
    body = '''<section class="prose" style="padding-bottom:40px" data-order-done>
  <span class="label" style="color:#C9B39E">Objednávka prijatá</span>
  <h1 class="h2-xl" style="margin-top:20px">Ďakujeme<span class="dot">.</span></h1>
  <p style="font-size:17px">Číslo objednávky: <b data-order-no>—</b></p>
  <p>Potvrdenie objednávky ti práve posielame e-mailom spolu s obchodnými podmienkami a formulárom na odstúpenie. Ak platíš prevodom, nájdeš v ňom aj údaje na platbu. Tovar odošleme po pripísaní platby.</p>
  <p>Pri vaniach a veľkých paneloch ti zavoláme a dohodneme termín dovozu a inštalácie.</p>
  <p class="size-note">Od zmluvy môžeš odstúpiť do 14 dní od prevzatia tovaru: <a href="odstupenie-od-zmluvy.html">Odstúpiť od zmluvy tu</a>. Obchodné podmienky platné pre túto objednávku: <a href="obchodne-podmienky.html">obchodné podmienky</a>.</p>
  <p style="display:flex;flex-wrap:wrap;gap:10px;margin-top:32px"><a class="btn btn-white" href="index.html">Späť na úvod</a><a class="btn btn-outline" href="https://www.offstudio.sk">Medzitým do OFF. Studio</a></p>
</section>
'''
    return page("Objednávka prijatá | OFF. Lab", "Objednávku sme prijali.", "dakujeme-objednavka.html", "", body, NOINDEX)



# ---------------------------------------------------------------- darčekové poukazy
VOUCHER_AMOUNTS = [50, 100, 200, 500]


def voucher_card(amount="100", extra=""):
    return f'''<div class="voucher-card" {extra}>
      <div class="vc-top"><img src="assets/img/logo-offlab.png" alt="OFF. Lab" width="750" height="205"><span class="label">Darčekový poukaz</span></div>
      <div class="vc-amount"><b data-vc-amount>{amount}</b><span>€</span></div>
      <div class="vc-for" data-vc-for hidden><span class="label">Pre</span><b data-vc-recipient></b></div>
      <p class="vc-msg" data-vc-msg hidden></p>
      <div class="vc-bottom"><span data-vc-code>Kód dostaneš po zaplatení</span><span data-vc-until>Platí 12 mesiacov</span></div>
    </div>'''


def vouchers():
    chips = "".join(f'<button type="button" class="amt" data-amount="{a}" aria-pressed="{"true" if a == 100 else "false"}">{a} €</button>' for a in VOUCHER_AMOUNTS)
    body = f'''<section class="v-hero">
  <div class="v-hero-txt">
    <span class="label" style="color:#C9B39E">Darčekový poukaz</span>
    <h1 class="h1">Daruj OFF<span class="dot">.</span></h1>
    <p>Chlad, svetlo alebo kompresia. Ty vyberieš hodnotu, obdarovaný si vyberie produkt. Kód dostaneš hneď po zaplatení aj e-mailom, s poukazom na tlač.</p>
    <a class="btn btn-white btn-lg" href="#kupit" style="align-self:flex-start">Vybrať hodnotu</a>
  </div>
  <div class="v-hero-vis">{voucher_card("100", "data-vc")}</div>
</section>

<section class="v-buy" id="kupit">
  <form class="form v-form" novalidate data-voucher-form>
    <p class="form-error" role="alert" data-voucher-cancel hidden>Platba nebola dokončená. Môžeš to skúsiť znova.</p>
    <fieldset class="co-step">
      <legend class="label">1. Hodnota poukazu</legend>
      <div class="amts" role="group" aria-label="Hodnota poukazu">{chips}<button type="button" class="amt" data-amount="custom" aria-pressed="false">Iná suma</button></div>
      <label class="field" data-custom hidden><span class="label">Suma v celých eurách <span class="opt">od 20 do 5 000 €</span></span><input name="custom" type="number" inputmode="numeric" min="20" max="5000" step="1" placeholder="napríklad 300"></label>
    </fieldset>
    <fieldset class="co-step">
      <legend class="label">2. Tvoje údaje</legend>
      <div class="grid">
        <label class="field"><span class="label">Meno a priezvisko</span><input name="name" autocomplete="name" required></label>
        <label class="field"><span class="label">E-mail <span class="opt">sem príde kód</span></span><input type="email" name="email" autocomplete="email" required></label>
        <label class="field"><span class="label">Telefón</span><input type="tel" name="phone" autocomplete="tel" required></label>
      </div>
    </fieldset>
    <fieldset class="co-step">
      <legend class="label">3. Pre koho <span class="opt">nepovinné, objaví sa na poukaze</span></legend>
      <div class="grid">
        <label class="field"><span class="label">Meno obdarovaného</span><input name="recipient" maxlength="60" data-vc-input="recipient"></label>
        <label class="field v-wide"><span class="label">Venovanie <span class="opt">max. 200 znakov</span></span><textarea name="message" rows="2" maxlength="200" data-vc-input="message"></textarea></label>
      </div>
    </fieldset>
    <label class="consent"><input type="checkbox" name="consent" required><span>Súhlasím s <a href="obchodne-podmienky.html#poukazy">obchodnými podmienkami</a> vrátane podmienok poukazov a beriem na vedomie <a href="ochrana-sukromia.html">spracovanie osobných údajov</a>.</span></label>
    <p class="form-error" role="alert" data-voucher-error hidden></p>
    <div class="v-pay">
      <button class="btn btn-white btn-lg" type="submit" data-voucher-submit>Zaplatiť <span data-pay-amount>100</span> €</button>
      <span class="size-note">Kartou, Apple Pay alebo Google Pay. Platbu bezpečne spracuje Stripe.</span>
    </div>
  </form>
  <aside class="v-side" aria-label="Náhľad poukazu">{voucher_card("100", "data-vc")}<p class="size-note">Takto bude vyzerať poukaz na tlač. Kód doplníme po zaplatení.</p></aside>
</section>

<section class="steps v-steps">
  <h2 class="h2-xl">Ako to funguje<span class="dot">.</span></h2>
  <div class="steps-grid">
    <div class="step"><span class="no">1</span><h3>Vyberieš hodnotu</h3><p>Od 20 do 5 000 €. Pridáš meno obdarovaného a venovanie, ak chceš.</p></div>
    <div class="step"><span class="no">2</span><h3>Zaplatíš kartou</h3><p>Kód sa ti ukáže hneď po platbe a príde aj e-mailom s poukazom na tlač. Odovzdáš ho osobne alebo prepošleš.</p></div>
    <div class="step"><span class="no">3</span><h3>Obdarovaný si vyberie</h3><p>Vloží produkty do košíka a na platobnej stránke klikne na „Pridať propagačný kód“. Tam zadá kód.</p></div>
  </div>
</section>

<section class="prose v-know">
  <h2 class="h2">Čo by si mal vedieť<span class="dot">.</span></h2>
  <ul>
    <li>Poukaz platí 12 mesiacov od kúpy. Dátum je na poukaze.</li>
    <li>Je jednorazový a uplatní sa pri jednom nákupe na offlab.sk.</li>
    <li>Ak je nákup drahší, rozdiel doplatíš kartou alebo prevodom. Ak je lacnejší, zvyšok prepadá.</li>
    <li>Použiť ho môže ktokoľvek, kto má kód. Nedá sa vymeniť za hotovosť.</li>
    <li>Nepoužitý poukaz môžeš vrátiť do 14 dní od kúpy a vrátime ti peniaze.</li>
    <li>Platia <a href="obchodne-podmienky.html#poukazy">obchodné podmienky</a>. S otázkami <a href="objednavka.html#kontakt">nám napíš</a>.</li>
  </ul>
</section>
<form name="poukaz" data-netlify="true" netlify-honeypot="bot-field" hidden><input name="bot-field"><input name="objednavka"><input name="hodnota"><input name="meno"><input name="email"><input name="telefon"><input name="pre"><textarea name="venovanie"></textarea></form>
{cta_band()}
'''
    return page("Darčekový poukaz na vane, red light a kompresiu | OFF. Lab", "Daruj OFF. Darčekový poukaz na ochladzovacie vane, červené svetlo a regeneráciu. Hodnotu vyberieš ty, kód príde hneď e-mailom.", "poukazy.html", "poukazy", body)


def voucher_done():
    body = f'''<section class="v-hero" data-voucher-done>
  <div class="v-hero-txt">
    <span class="label" style="color:#C9B39E">Darčekový poukaz</span>
    <h1 class="h2-xl">Ďakujeme<span class="dot">.</span></h1>
    <p data-vd-state>Overujeme platbu…</p>
    <div class="v-code" data-vd-code-box hidden><span class="label">Kód poukazu</span><b data-vd-code></b><button type="button" class="btn btn-outline" data-vd-copy>Kopírovať kód</button></div>
    <p class="size-note" data-vd-note hidden>Kód sme poslali aj na tvoj e-mail spolu s poukazom na tlač. Ak e-mail neprišiel, pozri spam alebo nám zavolaj na <a href="tel:{SITE["phone_href"]}">{SITE["phone"]}</a>.</p>
    <p style="display:flex;flex-wrap:wrap;gap:10px;margin:0"><a class="btn btn-white" href="poukaz.html" data-vd-print hidden>Otvoriť poukaz na tlač</a><a class="btn btn-outline" href="index.html">Späť na úvod</a></p>
  </div>
  <div class="v-hero-vis">{voucher_card("—", "data-vc")}</div>
</section>
'''
    return page("Poukaz zaplatený | OFF. Lab", "Darčekový poukaz OFF. Lab.", "dakujeme-poukaz.html", "", body, NOINDEX)


def voucher_print():
    body = f'''<section class="v-print" data-voucher-print>
  {voucher_card("—", "data-vc")}
  <div class="v-print-how">
    <h2 class="h2">Ako poukaz použiť<span class="dot">.</span></h2>
    <p>Na offlab.sk vlož produkty do košíka a prejdi do pokladne. Na platobnej stránke klikni na „Pridať propagačný kód“ a zadaj kód z poukazu. Poukaz je jednorazový, ak je nákup lacnejší, zvyšok prepadá.</p>
    <p class="size-note">{SITE["company"]} · {SITE["phone"]} · offlab.sk</p>
    <p class="no-print"><button type="button" class="btn btn-white" data-print>Vytlačiť</button></p>
  </div>
</section>
'''
    return page("Darčekový poukaz OFF. Lab", "Darčekový poukaz OFF. Lab na tlač.", "poukaz.html", "", body, NOINDEX)


def admin_page():
    return f'''<!doctype html>
<html lang="sk">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Objednávky — OFF. Lab</title>
<link rel="icon" type="image/png" sizes="32x32" href="assets/img/favicon-32.png">
<link rel="stylesheet" href="assets/css/style.css?v={_v("css/style.css")}">
<link rel="stylesheet" href="assets/css/admin.css?v={_v("css/admin.css")}">
</head>
<body class="adm">
<div id="adm"></div>
<script src="assets/js/admin.js?v={_v("js/admin.js")}"></script>
</body>
</html>
'''


def _legal(title, path, desc, inner, note=True):
    nb = '<p class="note-box">Návrh na kontrolu advokátom.</p>' if note else ''
    body = f'''<section class="prose legal">
  {nb}
  <h1 class="h2-xl">{title}<span class="dot">.</span></h1>
{inner}
</section>
'''
    return page(f"{title} | OFF. Lab", desc, path, "", body)


def seller_line():
    return f'{SITE["company"]}, {SITE["address"]}, {SITE["ids"]}, {SITE["register"][0].lower() + SITE["register"][1:]}'


def terms():
    return _legal("Obchodné podmienky", "obchodne-podmienky.html", "Obchodné podmienky e-shopu OFF. Lab: objednávka, ceny, platba, doprava, záruka 2 roky a odstúpenie do 14 dní.", terms_html())


def complaints():
    return _legal("Reklamačný poriadok", "reklamacny-poriadok.html", "Ako reklamovať tovar z OFF. Lab: lehoty, postup, kontakt a vybavenie reklamácie do 30 dní.", complaints_html())


def withdrawal():
    return _legal("Odstúpenie od zmluvy", "odstupenie-od-zmluvy.html", "Odstúpiť od zmluvy online, poučenie a vzorový formulár OFF. Lab.", withdrawal_html(), note=False)


NETLIFY_TOML = """[build]
  command = "python3 src/build.py"
  publish = "public"
  functions = "netlify/functions"

[functions]
  node_bundler = "esbuild"

[[headers]]
  for = "/assets/*"
  [headers.values]
    Cache-Control = "public, max-age=604800"

[[headers]]
  for = "/admin.html"
  [headers.values]
    X-Robots-Tag = "noindex, nofollow"
    Cache-Control = "no-store"

[[headers]]
  for = "/*"
  [headers.values]
    X-Content-Type-Options = "nosniff"
    Referrer-Policy = "strict-origin-when-cross-origin"
"""



def about():
    team = [
        ("Dávid Daniel", "Spoluzakladateľ", "Bývalý profesionálny futbalista. Vie, aký rozdiel robí regenerácia medzi dvoma zápasmi v týždni."),
        ("Dávid Donoval", "Spoluzakladateľ", "Pochádza z futbalového prostredia. Stará sa o to, aby štúdiá a vybavenie fungovali pre športovcov aj pre ľudí, ktorí s chladom len začínajú."),
        ("Michal Daniel", "Spoluzakladateľ", "Tiež z futbalu. Rieši, aby sa produkt z e-shopu dostal domov, do gymu či klubu a fungoval tam roky."),
    ]
    cards = "".join(f'<div class="team-card"><span class="label muted">{r}</span><h3>{n}</h3><p>{d}</p></div>' for n, r, d in team)
    body = f"""<section class="about-hero">
  <div class="about-text">
    <span class="label muted">O nás</span>
    <h1 class="h2-xl">Najprv štúdio. Potom domov<span class="dot">.</span></h1>
    <p>Na Slovensku sme rozbehli sieť štúdií kontrastnej terapie OFF. Ľudia k nám chodili na chlad, teplo a svetlo a čoraz častejšie sa pýtali, či sa to dá mať aj doma. Chceli to robiť pravidelne, aj v týždňoch, keď do štúdia neprídu.</p>
    <p>Tak vznikol OFF. Lab. Od roku 2023 predávame to isté vybavenie, ktoré používame v štúdiách každý deň: ochladzovacie vane frostbox., red light panely ruby. a regeneráciu tempo. Predávame len to, čo sme vyskúšali na sebe a na klientoch.</p>
  </div>
  <div class="about-photo"><picture class="photo"><source type="image/webp" srcset="assets/img/studio-900.webp 900w, assets/img/studio-1600.webp 1600w" sizes="(max-width: 900px) 100vw, 45vw"><img src="assets/img/studio-1600.jpg" srcset="assets/img/studio-900.jpg 900w, assets/img/studio-1600.jpg 1600w" sizes="(max-width: 900px) 100vw, 45vw" alt="Interiér OFF. Studio" width="1600" height="1067" fetchpriority="high" decoding="async"></picture></div>
</section>
<section class="about-block">
  <span class="label muted">Kto za tým stojí</span>
  <h2 class="h2-xl">Sme športovci<span class="dot">.</span></h2>
  <p class="muted" style="max-width:640px">Všetci traja sme vyrástli vo futbale. Regenerácia bola pre nás súčasť práce dávno predtým, než sa z nej stala móda. Dnes všetci traja pracujeme v štúdiách aj v OFF. Lab.</p>
  <div class="team-grid">{cards}</div>
</section>
<section class="about-block">
  <span class="label muted">Ako pracujeme</span>
  <div class="about-points">
    <div><h3>Overené v štúdiu</h3><p>Každý produkt najprv beží v OFF. Studio pod dennou záťažou. Až potom ho ponúkneme domov.</p></div>
    <div><h3>Vyskúšaj pred kúpou</h3><p>Vaňu aj red light si môžeš vyskúšať v štúdiu. Poradíme ti s modelom, veľkosťou aj miestom.</p></div>
    <div><h3>Pre domov aj kluby</h3><p>Naše vybavenie používajú domácnosti, fitness centrá, kluby aj slovenská futbalová a hokejová reprezentácia. <a href="realizacie.html">Pozri realizácie</a>.</p></div>
    <div><h3>Vysvetľujeme podľa štúdií</h3><p>Na <a href="blog.html">blogu</a> píšeme, čo hovorí výskum a čo vidíme v praxi, a nesľubujeme viac, než štúdie ukazujú.</p></div>
  </div>
</section>
<section class="about-block about-company">
  <span class="label muted">Firma</span>
  <p>{SITE["company"]}<br>{SITE["address"]}<br>{SITE["ids"]}<br>{SITE["register"]}</p>
  <p><a href="tel:{SITE["phone_href"]}">{SITE["phone"]}</a> · <a href="mailto:{SITE["email"]}">{SITE["email"]}</a> · <a href="{SITE["instagram"]}">Instagram @off.labsk</a></p>
</section>
{cta_band()}
"""
    base = SITE["url"].rstrip("/")
    ld = {"@context": "https://schema.org", "@type": "AboutPage", "url": base + "/o-nas", "name": "O nás | OFF. Lab", "inLanguage": "sk-SK",
          "about": {"@id": base + "/#org"}, "dateCreated": "2023",
          "mentions": [{"@type": "Person", "name": n, "jobTitle": r, "worksFor": {"@id": base + "/#org"}} for n, r, _ in team]}
    return page("O nás: kto stojí za OFF. Lab | OFF. Lab",
                "OFF. Lab vznikol v roku 2023 zo siete štúdií kontrastnej terapie OFF. Za značkou stoja bývalí futbalisti Dávid Daniel, Dávid Donoval a Michal Daniel.",
                "o-nas.html", "", body, '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>\n")


def feeds():
    """Produktové feedy: Google Merchant Center (google-feed.xml) a Heureka (heureka.xml)."""
    from xml.sax.saxutils import escape as x
    cat_g = {"frostbox": "Sporting Goods > Exercise & Fitness", "ruby": "Health & Beauty > Personal Care", "tempo": "Health & Beauty > Personal Care > Massage & Relaxation"}
    cat_h = {"frostbox": "Šport | Fitness | Regenerácia", "ruby": "Zdravie a krása | Kozmetické prístroje", "tempo": "Šport | Fitness | Regenerácia"}
    def line(sku): return "frostbox" if sku.startswith(("frostbox", "chiller", "drops")) else "ruby" if sku.startswith(("rl-", "ms-", "ruby")) else "tempo"
    g = ['<?xml version="1.0" encoding="UTF-8"?>', '<rss version="2.0" xmlns:g="http://base.google.com/ns/1.0"><channel>',
         f"<title>OFF. Lab</title><link>{SITE['url']}</link><description>Produkty OFF. Lab</description>"]
    h = ['<?xml version="1.0" encoding="utf-8"?>', "<SHOP>"]
    ship_parcel = SHOP["shipping"]["packeta-point"]["price"] / 100
    for sku, it in FEED.items():
        if not it["image"] or not it["price"]: continue
        ship = 0 if it["delivery"] == "install" else ship_parcel
        ln = line(sku)
        g.append("<item>" + f"<g:id>{x(sku)}</g:id><g:title>{x(it['name'])}</g:title><g:description>{x(it['desc'])}</g:description>"
                 f"<g:link>{x(it['url'])}</g:link><g:image_link>{x(it['image'])}</g:image_link><g:availability>in_stock</g:availability>"
                 f"<g:price>{it['price']} EUR</g:price><g:brand>OFF. Lab</g:brand><g:condition>new</g:condition><g:identifier_exists>no</g:identifier_exists>"
                 f"<g:google_product_category>{x(cat_g[ln])}</g:google_product_category>"
                 f"<g:shipping><g:country>SK</g:country><g:price>{ship:.2f} EUR</g:price></g:shipping></item>")
        h.append("<SHOPITEM>" + f"<ITEM_ID>{x(sku)}</ITEM_ID><PRODUCTNAME>{x(it['name'])}</PRODUCTNAME><PRODUCT>{x(it['name'])}</PRODUCT>"
                 f"<DESCRIPTION>{x(it['desc'])}</DESCRIPTION><URL>{x(it['url'])}</URL><IMGURL>{x(it['image'])}</IMGURL>"
                 f"<PRICE_VAT>{it['price']}</PRICE_VAT><MANUFACTURER>OFF. Lab</MANUFACTURER><CATEGORYTEXT>{x(cat_h[ln])}</CATEGORYTEXT>"
                 f"<DELIVERY_DATE>{0 if it['delivery'] == 'parcel' else 14}</DELIVERY_DATE>"
                 + ("<DELIVERY><DELIVERY_ID>VLASTNA_PREPRAVA</DELIVERY_ID><DELIVERY_PRICE>0</DELIVERY_PRICE></DELIVERY>" if it["delivery"] == "install"
                    else f"<DELIVERY><DELIVERY_ID>ZASIELKOVNA</DELIVERY_ID><DELIVERY_PRICE>{ship_parcel:.2f}</DELIVERY_PRICE></DELIVERY>")
                 + "</SHOPITEM>")
    g.append("</channel></rss>"); h.append("</SHOP>")
    write("google-feed.xml", "\n".join(g) + "\n")
    write("heureka.xml", "\n".join(h) + "\n")


def extras():
    urls = ["", "produkty.html", "frostbox.html", "frostbox-pro.html", "frostbox-steel.html", "frostbox-steel-pro.html", "ruby.html", *[it["slug"] for it in RUBY_ITEMS], "ruby-glow.html", "ruby-bed.html", "chiller-ultra.html", "frostbox-air.html", "tempo.html", "tempo-pro.html", "tempo-air.html", "tempo-beat.html", "tempo-beat-mini.html", "co-je-pre-mna.html", "pre-firmy.html", "realizacie.html", "o-nas.html", "blog.html", *[p["file"] for p in POSTS], "poukazy.html", "objednavka.html", "ochrana-sukromia.html", "obchodne-podmienky.html", "reklamacny-poriadok.html", "odstupenie-od-zmluvy.html"]
    base = SITE["url"].rstrip("/")
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    today = __import__("datetime").date.today().isoformat()
    for u in urls:
        sm += f"  <url><loc>{base}/{clean_path(u)}</loc><lastmod>{today}</lastmod></url>\n"
    sm += "</urlset>\n"
    write("sitemap.xml", sm)
    write("robots.txt", f"User-agent: *\nAllow: /\nDisallow: /admin\nDisallow: /admin.html\nSitemap: {base}/sitemap.xml\n")
    write("_redirects", "/katalog  /produkty.html  301\n/katalog/*  /produkty.html  301\n/ruby-rl-pro-200.html  /ruby.html  301\n")
    if os.path.exists(os.path.join(OUT, "netlify.toml")):
        os.remove(os.path.join(OUT, "netlify.toml"))
    with open(os.path.join(ROOT, "netlify.toml"), "w", encoding="utf-8") as f:
        f.write(NETLIFY_TOML)

POSTS = load_posts()

if __name__ == "__main__":
    print("Zostavujem web do public/")
    shop_data()
    write("index.html", home())
    write("produkty.html", catalog())
    write("frostbox.html", frostbox())
    for _m in ("frostbox-pro", "frostbox-steel", "frostbox-steel-pro"):
        write(f"{_m}.html", frostbox(_m))
    write("ruby.html", ruby())
    for it in RUBY_ITEMS:
        write(it["slug"], ruby_item(it))
    write("ruby-glow.html", glow_page())
    write("ruby-bed.html", bed_page())
    write("chiller-ultra.html", chiller_page())
    write("frostbox-air.html", air_page())
    write("tempo.html", tempo())
    for _k in TEMPO_NAMES:
        write(f"tempo-{_k}.html", tempo_detail(_k))
    write("co-je-pre-mna.html", compare())
    write("objednavka.html", order())
    write("pre-firmy.html", pre_firmy())
    write("dakujeme.html", thanks())
    write("404.html", not_found())
    write("ochrana-sukromia.html", privacy())
    write("kosik.html", cart_page())
    write("pokladna.html", checkout_page())
    write("dakujeme-objednavka.html", order_done())
    write("poukazy.html", vouchers())
    write("realizacie.html", realizacie())
    write("o-nas.html", about())
    write("blog.html", blog_index(POSTS, page))
    for p in POSTS:
        write(p["file"], blog_post(p, POSTS, page, photo))
    write("dakujeme-poukaz.html", voucher_done())
    write("poukaz.html", voucher_print())
    write("admin.html", admin_page())
    write("ucet.html", account_page())
    write("obchodne-podmienky.html", terms())
    write("reklamacny-poriadok.html", complaints())
    write("odstupenie-od-zmluvy.html", withdrawal())
    feeds()
    extras()
    print("Hotovo.")
