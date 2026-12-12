import hashlib, pathlib
_P=pathlib.Path(__file__).resolve().parent.parent/"public"/"assets"
def _v(f):
    return hashlib.md5((_P/f).read_bytes()).hexdigest()[:8]
from data import SITE, art, LINE_ART

ARROW = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
CHEV = '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>'
CLOSE = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>'
BURGER = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 8h16M4 16h16"/></svg>'
PLUS = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path class="v" d="M12 5v14"/><path d="M5 12h14"/></svg>'

ICON_CHECK = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M8 12l3 3 5-6"/></svg>'
ICON_PIN = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 21s-7-5.6-7-11a7 7 0 0 1 14 0c0 5.4-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/></svg>'
ICON_CLOCK = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>'


def dot(word):
    """'frostbox.' -> frostbox + béžová bodka"""
    if word.endswith('.'):
        return f'{word[:-1]}<span class="dot">.</span>'
    return word


def clean_path(path):
    """frostbox.html -> frostbox, index.html -> '' (kanonické adresy bez .html)"""
    p = path.split("#")[0]
    if p in ("index.html", ""):
        return ""
    return p[:-5] if p.endswith(".html") else p


def _posthog(path):
    """PostHog analytika bez cookies (cookieless_mode always). Na admine sa nenačíta."""
    key = SITE.get("posthog_key")
    if not key or path.startswith("admin"):
        return ""
    # prihlasovací odkaz z e-mailu (?t=) sa z adresy odstráni skôr, než sa načíta analytika
    strip = "<script>(function(){var m=location.search.match(/[?&]t=([^&]+)/);if(m&&/ucet/.test(location.pathname)){window.__olt=decodeURIComponent(m[1]);history.replaceState(null,'',location.pathname);}})();</script>\n"
    return (strip + "<script>!function(t,e){var o,n,p,r;e.__SV||(window.posthog&&window.posthog.__loaded)||(window.posthog=e,e._i=[],e.init=function(i,s,a){function g(t,e){var o=e.split(\".\");2==o.length&&(t=t[o[0]],e=o[1]),t[e]=function(){t.push([e].concat(Array.prototype.slice.call(arguments,0)))}}(p=t.createElement(\"script\")).type=\"text/javascript\",p.crossOrigin=\"anonymous\",p.async=!0,p.src=s.api_host.replace(\".i.posthog.com\",\"-assets.i.posthog.com\")+\"/static/array.js\",(r=t.getElementsByTagName(\"script\")[0]).parentNode.insertBefore(p,r);var u=e;for(void 0!==a?u=e[a]=[]:a=\"posthog\",u.people=u.people||[],u.toString=function(t){var e=\"posthog\";return\"posthog\"!==a&&(e+=\".\"+a),t||(e+=\" (stub)\"),e},u.people.toString=function(){return u.toString(1)+\".people (stub)\"},o=\"init capture register register_once register_for_session unregister unregister_for_session getFeatureFlag isFeatureEnabled reloadFeatureFlags onFeatureFlags onSessionId reset get_distinct_id get_session_id set_config opt_in_capturing opt_out_capturing has_opted_in_capturing has_opted_out_capturing debug\".split(\" \"),n=0;n<o.length;n++)g(u,o[n]);e._i.push([i,s,a])},e.__SV=1)}(document,window.posthog||[]);"
            f"posthog.init('{key}',{{api_host:'{SITE['posthog_host']}',defaults:'2026-08-30',cookieless_mode:'always',"
            "disable_session_recording:true,person_profiles:'identified_only'});</script>\n")


def head(title, desc, path, extra=""):
    url = SITE["url"].rstrip("/") + "/" + clean_path(path)
    return f'''<!doctype html>
<html lang="sk">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="{"article" if "article:published_time" in extra else "product" if path.startswith(("ruby-", "frostbox", "tempo")) else "website"}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE["url"].rstrip("/")}/assets/img/og-image.png">
<meta property="og:locale" content="sk_SK">
<meta name="theme-color" content="#000000">
<link rel="icon" type="image/png" sizes="32x32" href="assets/img/favicon-32.png">
<link rel="apple-touch-icon" href="assets/img/favicon-180.png">
<link rel="preload" href="assets/fonts/league-spartan-latin-800-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/poppins-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/css/style.css?v={_v("css/style.css")}">
{_posthog(path)}{extra}</head>
<body>
<a class="skip" href="#obsah">Preskočiť na obsah</a>
'''


def announce():
    return f'''<aside class="announce label" id="oznam" aria-label="Oznam" data-announce>
  <details class="announce-text">
    <summary><span>Vyskúšaj v OFF. Studio</span><span class="announce-more" aria-hidden="true">Kde?</span></summary>
    <div class="announce-drop"><span>Banská Bystrica: frostbox., ruby. RL PRO 2000, tempo. pro a tempo. air</span><span>Bratislava čoskoro</span><a href="{SITE["studio_url"]}">Rezervovať návštevu</a></div>
  </details>
  <button class="announce-close" type="button" aria-label="Zavrieť oznam" data-announce-close>{CLOSE}</button>
</aside>
'''


def mega_card(href, name, groups, kind, acc=None):
    """groups = [(nadpis, [(text, odkaz), ...]), ...], acc = príslušenstvo v rovnakom tvare ako položky."""
    g = "".join(f'<span class="mega-grp">{t}</span>' + "".join(f'<a href="{h}">{x}</a>' for x, h in items) for t, items in groups)
    if acc:
        g += '<span class="mega-grp mega-acc">Príslušenstvo</span>' + "".join(f'<a class="acc" href="{h}">{x}</a>' for x, h in acc)
    return f'''<div class="mega-card">
        {art(kind).replace('<svg ', '<svg class="art" ', 1)}
        <div style="position:relative;display:flex;flex-direction:column;gap:10px"><a class="name" href="{href}">{name}</a><span class="models">{g}</span></div>
        <a class="round" href="{href}" aria-label="Všetko z {name.split('<')[0]}">{ARROW}</a>
      </div>'''


def header(active=""):
    def cur(k):
        return ' aria-current="page"' if active == k else ""
    return f'''<header class="site-header" data-header>
  <div class="header-in">
    <nav class="nav-main" aria-label="Hlavné menu">
      <a class="nav-home" href="index.html"{cur("home")}>Domov</a>
      <span class="nav-dd" data-mega-wrap="frostbox"><a href="frostbox.html"{' aria-current="page"' if active=="frostbox" else ""}>Ľadové vane</a><button type="button" class="nav-chev" aria-expanded="false" aria-controls="mega" aria-label="Rozbaliť Ľadové vane" data-mega="frostbox">{CHEV}</button></span>
      <span class="nav-dd" data-mega-wrap="ruby"><a href="ruby.html"{' aria-current="page"' if active=="ruby" else ""}>Red light</a><button type="button" class="nav-chev" aria-expanded="false" aria-controls="mega" aria-label="Rozbaliť Red light" data-mega="ruby">{CHEV}</button></span>
      <span class="nav-dd" data-mega-wrap="tempo"><a href="tempo.html"{' aria-current="page"' if active=="tempo" else ""}>Kompresia a masáž</a><button type="button" class="nav-chev" aria-expanded="false" aria-controls="mega" aria-label="Rozbaliť Kompresia a masáž" data-mega="tempo">{CHEV}</button></span>
      <a href="realizacie.html"{cur("realizacie")}>Realizácie</a>
      <a href="pre-firmy.html"{cur("firmy")}>Pre firmy</a>
      <a href="poukazy.html"{cur("poukazy")}>Poukazy</a>
    </nav>
    <a class="logo" href="index.html" aria-label="OFF. Lab — domov"><img src="assets/img/logo-offlab.png" alt="OFF. Lab" width="750" height="205"></a>
    <div class="header-right">
      <a class="btn btn-white cart-btn" href="kosik.html" aria-label="Košík, položiek: 0" data-cart-link>Košík <span class="cart-count" data-cart-count>0</span></a>
      <a class="link" href="ucet.html"{cur("ucet")}>Účet</a>
      <a class="link" href="objednavka.html#kontakt">Kontakt</a>
      <button class="burger" type="button" aria-label="Otvoriť menu" aria-expanded="false" aria-controls="mobilne-menu" data-burger>{BURGER}</button>
    </div>
  </div>
  <div class="mega" id="mega" hidden data-mega-panel>
    <div class="mega-side">
      <div class="mega-lines">
        <a href="frostbox.html" data-mega-line="frostbox">frostbox.<small>Ľadové vane</small></a>
        <a href="ruby.html" data-mega-line="ruby">ruby.<small>Red light panely a maska</small></a>
        <a href="tempo.html" data-mega-line="tempo">tempo.<small>Kompresné nohavice a pištole</small></a>
      </div>
      <div class="mega-links">
        <a href="produkty.html">Všetky produkty</a>
        <a href="co-je-pre-mna.html">Čo je pre mňa?</a>
        <a href="realizacie.html">Realizácie</a>
        <a href="poukazy.html">Darčekové poukazy</a>
        <a href="pre-firmy.html">Pre firmy</a>
      </div>
    </div>
    <div class="mega-cards">
      {mega_card("frostbox.html", dot("frostbox."), [("Ľadové vane", [("frostbox.", "frostbox.html?model=frostbox"), ("frostbox. steel", "frostbox.html?model=frostbox-steel"), ("frostbox. steel pro", "frostbox.html?model=frostbox-steel-pro"), ("frostbox. pro", "frostbox.html?model=frostbox-pro"), ("frostbox. air nafukovacia", "frostbox-air.html")])], "tub", [("Chladič Chiller Ultra", "chiller-ultra.html"), ("Podložka drops.", "frostbox.html#prislusenstvo")])}
      {mega_card("ruby.html", dot("ruby."), [("Red light panely", [("Panely RL PRO 100 až 2000", "ruby.html#panely")]), ("Maska na tvár", [("ruby. glow", "ruby-glow.html")]), ("Pre štúdiá", [("ruby. bed posteľ", "ruby-bed.html")])], "panel", [("Stojany MS 300 a MS 300 PRO", "ruby-stojan-ms-300.html")])}
      {mega_card("tempo.html", dot("tempo."), [("Kompresné nohavice", [("tempo. pro", "tempo-pro.html"), ("tempo. air bezdrôtové", "tempo-air.html")]), ("Masážne pištole", [("tempo. beat hot &amp; cold", "tempo-beat.html"), ("tempo. beat mini", "tempo-beat-mini.html")])], "pants")}
    </div>
  </div>
</header>
<div class="mobile-menu" id="mobilne-menu" role="dialog" aria-modal="true" aria-label="Menu" hidden data-mobile>
  <div class="mobile-top">
    <a class="logo" href="index.html" aria-label="OFF. Lab — domov"><img src="assets/img/logo-offlab.png" alt="OFF. Lab" width="750" height="205" style="height:28px;width:auto"></a>
    <button class="burger" style="display:inline-flex" type="button" aria-label="Zavrieť menu" data-mobile-close>{CLOSE}</button>
  </div>
  <div class="mobile-body">
    <nav class="lines" aria-label="Produktové rady">
      <a href="index.html"><span class="n">Domov</span></a>
      <a href="frostbox.html"><span class="n">frostbox<span class="dot">.</span></span><span class="label muted">Ľadové vane</span></a>
      <a href="ruby.html"><span class="n">ruby<span class="dot">.</span></span><span class="label muted">Red light panely a maska</span></a>
      <a href="tempo.html"><span class="n">tempo<span class="dot">.</span></span><span class="label muted">Kompresné nohavice a pištole</span></a>
      <a href="realizacie.html"><span class="n">Realizácie</span><span class="label muted">Kde nás nájdeš</span></a>
      <a href="pre-firmy.html"><span class="n">Pre firmy</span><span class="label muted">Kluby, fitká, hotely</span></a>
      <a href="poukazy.html"><span class="n">Poukazy</span><span class="label muted">Darček</span></a>
    </nav>
    <div class="small-links">
      <a href="produkty.html">Všetky produkty</a>
      <a href="co-je-pre-mna.html">Čo je pre mňa?</a>
      <a href="poukazy.html">Darčekové poukazy</a>
      <a href="pre-firmy.html">Pre firmy</a>
      <a href="ucet.html">Môj účet</a>
      <a href="objednavka.html#kontakt">Kontakt</a>
    </div>
    <a class="btn btn-white btn-lg btn-block" href="kosik.html" data-cart-link>Košík <span class="cart-count" data-cart-count>0</span></a>
  </div>
</div>
<main id="obsah">
'''


def cta_band():
    return '''<section class="cta-band">
  <div class="cta-box">
    <div style="display:flex;flex-direction:column;gap:14px">
      <span class="label" style="color:#5C5C5C">Nevieš si vybrať?</span>
      <h2 class="h2-xl">Opýtaj sa nás<span class="dot">.</span></h2>
      <p>Poradíme s modelom, miestom aj inštaláciou. Pre fitness centrá, športové kluby, hotely a wellness pripravíme ponuku na mieru.</p>
    </div>
    <a class="btn btn-black btn-lg" href="objednavka.html">Napísať dopyt</a>
  </div>
</section>
'''


def insta():
    handle = "Označ nás na Instagrame a ukáž svoj OFF." if not SITE["instagram"] else f'Označ <a href="{SITE["instagram"]}">@off.labsk</a> a ukáž svoj OFF.'
    return f'''<section class="insta reveal">
  <p class="label muted wrap" style="margin:0 0 24px">{handle}</p>
  <div class="insta-grid">
    <div class="ph"><span>FOTO z Instagramu 01</span></div>
    <div class="ph ph-light"><span>FOTO z Instagramu 02</span></div>
    <div class="ph ph-beige"><span>FOTO z Instagramu 03</span></div>
    <div class="ph"><span>FOTO z Instagramu 04</span></div>
  </div>
</section>
'''


def footer():
    ig = f'<a href="{SITE["instagram"]}">Instagram</a>' if SITE["instagram"] else ''
    return f'''</main>
<footer class="site-footer">
  <div class="footer-big" aria-hidden="true">Buď OFF<span class="dot">.</span></div>
  <div class="footer-grid">
    <div style="display:flex;flex-direction:column;gap:20px">
      <span class="label muted">Jedna značka. Tri časti.</span>
      <div class="footer-logos">
        <a href="index.html" aria-label="OFF. Lab"><img src="assets/img/logo-offlab.png" alt="OFF. Lab" width="750" height="205" style="height:26px;width:auto"></a>
        <a href="{SITE["studio_url"]}" aria-label="OFF. Studio"><img src="assets/img/logo-offstudio.png" alt="OFF. Studio" width="920" height="205" style="height:26px;width:auto"></a>
        <a href="{SITE["studio_url"]}" aria-label="Recovery Room by OFF."><img src="assets/img/logo-recoveryroom.png" alt="Recovery Room by OFF." width="1245" height="353" style="height:42px;width:auto"></a>
      </div>
      <p class="muted" style="margin:0;font-size:14px;line-height:1.7">{SITE["company"]}<br>{SITE["address"]}<br>{SITE["ids"]}<br><span style="font-size:12px">{SITE["register"]}</span></p>
    </div>
    <div class="footer-cols">
      <div><span class="label">Produkty</span><a href="frostbox.html">frostbox.</a><a href="ruby.html">ruby.</a><a href="tempo.html">tempo.</a><a href="co-je-pre-mna.html">Čo je pre mňa?</a><a href="realizacie.html">Realizácie</a><a href="poukazy.html">Darčekové poukazy</a></div>
      <div><span class="label">OFF.</span><a href="{SITE["studio_url"]}">OFF. Studio Banská Bystrica</a><a href="{SITE["studio_url"]}">OFF. Contrast Studio Bratislava</a><a href="{SITE["studio_url"]}">Recovery Room by OFF.</a><a href="pre-firmy.html">Pre firmy</a><a href="o-nas.html">O nás</a><a href="blog.html">Blog</a></div>
      <div><span class="label">Kontakt</span><a href="ucet.html">Môj účet</a><a href="objednavka.html">Napísať dopyt</a><a href="tel:{SITE["phone_href"]}">{SITE["phone"]}</a>{(f'<a href="mailto:{SITE["email"]}">{SITE["email"]}</a>' if SITE["email"] else "")}{ig}</div>
    </div>
  </div>
  <div class="footer-legal">
    <span>© 2026 OFF. Lab</span>
    <span>Produkty nie sú zdravotnícke pomôcky</span>
    <a href="obchodne-podmienky.html">Obchodné podmienky</a>
    <a href="reklamacny-poriadok.html">Reklamácie</a>
    <a href="odstupenie-od-zmluvy.html#online">Odstúpiť od zmluvy tu</a>
    <a href="ochrana-sukromia.html">Ochrana súkromia</a>
  </div>
</footer>
<script src="assets/js/shop-data.js?v={_v("js/shop-data.js")}" defer></script>
<script src="assets/js/main.js?v={_v("js/main.js")}" defer></script>
</body>
</html>
'''


def page(title, desc, path, active, body, extra_head=""):
    return head(title, desc, path, extra_head) + announce() + header(active) + body + footer()
