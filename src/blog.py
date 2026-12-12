"""Blog OFF. Lab: články z content/blog/*.md (front matter + jednoduchý markdown)."""
import glob, html, json, os, re
from data import SITE
from wavelengths import wavelength_chart
from layout import clean_path

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLOG_DIR = os.path.join(ROOT, "content", "blog")
MONTHS = ["januára", "februára", "marca", "apríla", "mája", "júna", "júla", "augusta", "septembra", "októbra", "novembra", "decembra"]
PRODUCT_CTA = {
    "frostbox": ("frostbox.", "Ochladzovacie vane s chladičom, ktoré držia 3 °C aj v lete.", "frostbox.html", "frostbox"),
    "ruby": ("ruby.", "Red light panely s 8 vlnovými dĺžkami a maska na tvár.", "ruby.html", "ruby-rl-pro-2000"),
    "tempo": ("tempo.", "Kompresné nohavice a masážne pištole na regeneráciu doma.", "tempo.html", "tempo-air"),
}


def sk_date(iso):
    y, m, d = iso.split("-")
    return f"{int(d)}. {MONTHS[int(m) - 1]} {y}"


def _inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    def link(m):
        text, url = m.group(1), m.group(2)
        ext = url.startswith("http")
        rel = ' rel="noopener" target="_blank"' if ext and "offstudio.sk" not in url else ""
        return f'<a href="{url}"{rel}>{text}</a>'
    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, t)


def md_to_html(md):
    out, para, lst, ltype = [], [], [], None
    def flush():
        nonlocal para, lst, ltype
        if para:
            out.append("<p>" + _inline(" ".join(para)) + "</p>"); para = []
        if lst:
            out.append(f"<{ltype}>" + "".join(f"<li>{_inline(x)}</li>" for x in lst) + f"</{ltype}>"); lst = []; ltype = None
    toc = []
    for line in md.splitlines():
        s = line.strip()
        if not s:
            flush(); continue
        if s.startswith("|") and s.endswith("|"):
            flush()
            cells = [c.strip() for c in s.strip("|").split("|")]
            if all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                continue
            if out and out[-1].startswith("<table") and not out[-1].endswith("</table>"):
                out[-1] += "<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in cells) + "</tr>"
            else:
                out.append('<table class="post-table"><tr>' + "".join(f"<th>{_inline(c)}</th>" for c in cells) + "</tr>")
            continue
        if out and out[-1].startswith("<table") and not out[-1].endswith("</table>"):
            out[-1] += "</table>"
        if s == "{{vlnove-dlzky}}":
            flush(); out.append(wavelength_chart(title=False)); continue
        m = re.match(r"^(#{2,3})\s+(.*)", s)
        if m:
            flush()
            lvl, txt = len(m.group(1)), m.group(2)
            hid = re.sub(r"[^a-z0-9]+", "-", txt.lower().translate(str.maketrans("áäčďéíĺľňóôŕšťúýž", "aacdeillnoorstuyz"))).strip("-")
            if lvl == 2: toc.append((hid, txt))
            out.append(f'<h{lvl} id="{hid}">{_inline(txt)}</h{lvl}>'); continue
        m = re.match(r"^(-|\d+\.)\s+(.*)", s)
        if m:
            t = "ul" if m.group(1) == "-" else "ol"
            if para: flush()
            if ltype and ltype != t: flush()
            ltype = t; lst.append(m.group(2)); continue
        if lst: flush()
        para.append(s)
    flush()
    out = [o + "</table>" if o.startswith("<table") and not o.endswith("</table>") else o for o in out]
    return "\n".join(out), toc


def load_posts():
    posts = []
    for f in sorted(glob.glob(os.path.join(BLOG_DIR, "*.md"))):
        raw = open(f, encoding="utf-8").read()
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
        if not m: continue
        meta = {}
        for ln in m.group(1).splitlines():
            if ":" in ln:
                k, v = ln.split(":", 1); meta[k.strip()] = v.strip()
        if meta.get("draft") == "true": continue
        body, toc = md_to_html(m.group(2))
        meta.update(body=body, toc=toc, words=len(re.sub(r"<[^>]+>", " ", body).split()))
        meta["file"] = meta["slug"] + ".html"
        posts.append(meta)
    posts.sort(key=lambda p: p["date"], reverse=True)
    return posts


def _card(p):
    mins = max(3, round(p["words"] / 200))
    return f'''<a class="post-card" href="{p["file"]}">
  <span class="label muted">{p.get("category","")} · {mins} min čítania</span>
  <h2>{html.escape(p["title"])}</h2>
  <p>{html.escape(p["description"])}</p>
  <span class="post-date">{sk_date(p["date"])}</span>
</a>'''


def blog_index(posts, page):
    cards = "\n".join(_card(p) for p in posts)
    body = f'''<section class="blog-head">
  <span class="label muted">Blog OFF. Lab</span>
  <h1 class="h2-xl">Chlad, svetlo, kompresia<span class="dot">.</span></h1>
  <p class="muted">Návody a vysvetlenia podľa štúdií a toho, čo každý deň vidíme v štúdiách OFF.</p>
</section>
<section class="post-list">
{cards}
</section>
'''
    base = SITE["url"].rstrip("/")
    ld = {"@context": "https://schema.org", "@type": "Blog", "name": "Blog OFF. Lab", "url": base + "/blog", "inLanguage": "sk-SK",
          "publisher": {"@id": base + "/#org"},
          "blogPost": [{"@type": "BlogPosting", "headline": p["title"], "url": base + "/" + clean_path(p["file"]), "datePublished": p["date"]} for p in posts]}
    return page("Blog: otužovanie, red light a regenerácia | OFF. Lab",
                "Návody k ľadovej vani, red light terapii a regenerácii po tréningu. Podľa štúdií a praxe zo štúdií kontrastnej terapie OFF.",
                "blog.html", "", body, '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>\n")


def blog_post(p, posts, page, photo):
    base = SITE["url"].rstrip("/")
    url = base + "/" + clean_path(p["file"])
    cta = PRODUCT_CTA.get(p.get("product", ""))
    cta_html = ""
    if cta:
        name, desc, href, ph = cta
        cta_html = f'''<aside class="post-cta">
  <div class="post-cta-img">{photo(ph, name, sizes="(max-width: 760px) 100vw, 320px")}</div>
  <div><span class="label muted">Z článku domov</span><h2>{name}</h2><p>{desc}</p><a class="btn btn-white" href="{href}">Pozrieť {name}</a></div>
</aside>'''
    toc = "".join(f'<li><a href="#{i}">{html.escape(t)}</a></li>' for i, t in p["toc"] if t != "Zdroje")
    others = [x for x in posts if x["slug"] != p["slug"]][:2]
    more = ("<section class=\"post-more\"><span class=\"label muted\">Ďalšie články</span><div class=\"post-list\">" + "".join(_card(x) for x in others) + "</div></section>") if others else ""
    mins = max(3, round(p["words"] / 200))
    body = f'''<article class="prose post">
  <nav class="crumbs label muted" aria-label="Omrvinky"><a href="index.html">Domov</a> / <a href="blog.html">Blog</a> / <span>{p.get("category","")}</span></nav>
  <h1>{html.escape(p["title"])}</h1>
  <p class="post-meta muted">{sk_date(p["date"])} · {mins} min čítania · Tím OFF. Lab</p>
  {f'<nav class="post-toc" aria-label="Obsah"><span class="label muted">Obsah</span><ol>{toc}</ol></nav>' if toc else ""}
  {p["body"]}
  <p class="post-note muted">Článok je informačný a nenahrádza radu lekára. Produkty OFF. Lab nie sú zdravotnícke pomôcky.</p>
  {cta_html}
</article>
{more}
'''
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "BlogPosting", "headline": p["title"], "description": p["description"], "datePublished": p["date"],
         "dateModified": p.get("updated", p["date"]), "inLanguage": "sk-SK", "mainEntityOfPage": url, "url": url,
         "image": base + "/assets/img/" + (cta[3] if cta else "frostbox") + "-1200.jpg",
         "author": {"@type": "Organization", "name": "Tím OFF. Lab", "url": base + "/o-nas"},
         "publisher": {"@id": base + "/#org"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Domov", "item": base + "/"},
            {"@type": "ListItem", "position": 2, "name": "Blog", "item": base + "/blog"},
            {"@type": "ListItem", "position": 3, "name": p["title"], "item": url}]},
    ]}
    extra = ('<meta property="article:published_time" content="' + p["date"] + '">\n'
             '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>\n")
    return page(p.get("seo_title", p["title"]) + " | OFF. Lab", p["description"], p["file"], "", body, extra)
