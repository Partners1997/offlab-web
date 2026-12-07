"""Graf vlnových dĺžok ruby.: kam ktorá preniká a na čo sa používa.
Vkladá sa na stránku ruby., na stránky panelov a do článku (skratka {{vlnove-dlzky}})."""
import math
import re
import random

# hranice vrstiev (podiel šírky osi)
ZONES = [("Pokožka", 0.0, 0.16), ("Hlbšia koža", 0.16, 0.40), ("Podkožie", 0.40, 0.60),
         ("Svaly", 0.60, 0.84), ("Kĺby a šľachy", 0.84, 1.0)]

WAVES = [
    # nm, farba, hĺbka (0–1), kam, na čo
    ("red", 630, "#FF6A2B", 0.22, "Pokožka", "Starostlivosť o pleť a rovnomernejší tón pokožky"),
    ("red", 650, "#FF4433", 0.28, "Pokožka a vrchná vrstva kože", "Pleť po slnku, upokojenie podráždenej pokožky"),
    ("red", 660, "#EE2A35", 0.34, "Hlbšia vrstva kože", "Najskúmanejšia červená: kolagén a pružnosť pleti"),
    ("red", 670, "#C9203A", 0.40, "Najhlbšia vrstva kože", "Obnova pokožky a vlasová pokožka"),
    ("nir", 810, "#E5489A", 0.74, "Svaly", "Energia v bunkách a regenerácia po tréningu"),
    ("nir", 830, "#B455F5", 0.80, "Svaly a šľachy", "Svalová únava a zotavenie po záťaži"),
    ("nir", 850, "#9147C9", 0.86, "Hlbšie svaly a kĺby", "Stuhnutosť po tréningu a pohyblivosť"),
    ("nir", 1060, "#6E4FE0", 0.95, "Najhlbšie tkanivá", "Kĺby, väzy a hlbšie svaly, uvoľnenie tela"),
]

W, H, MID = 1000, 64, 32


def nb(t):
    """Jednopísmenové slová nenechávame na konci riadka."""
    return re.sub(r'(?<![\w&])([aAiIkKoOsSuUvVzZ]) ', r'\1&nbsp;', t)



def _path(rnd, end):
    a1, a2 = rnd.uniform(6, 13), rnd.uniform(3, 7)
    f1, f2 = rnd.uniform(0.010, 0.018), rnd.uniform(0.022, 0.034)
    p1, p2 = rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)
    off = rnd.uniform(-5, 5)
    pts = []
    for i in range(0, int(end) + 1, 8):
        y = MID + off + a1 * math.sin(f1 * i + p1) + a2 * math.sin(f2 * i + p2)
        pts.append(f"{i},{y:.1f}")
    return "M" + " L".join(pts)


def _lane(idx, nm, color, depth):
    rnd = random.Random(nm)
    end = depth * W
    gid = f"wl{nm}"
    paths = "".join(
        f'<path d="{_path(rnd, end + 30)}" stroke="url(#{gid})" stroke-width="{w}" fill="none" vector-effect="non-scaling-stroke" stroke-linecap="round"/>'
        for w in (2.4, 1.8, 1.4))
    return (f'<svg class="wl-svg" viewBox="0 0 {W} {H}" preserveAspectRatio="none" aria-hidden="true">'
            f'<defs><linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{end + 30:.0f}" y2="0">'
            f'<stop offset="0" stop-color="{color}"/><stop offset=".72" stop-color="{color}" stop-opacity=".85"/>'
            f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></linearGradient></defs>{paths}</svg>')


def _cols():
    return " ".join(f"{(b - a) * 100:.0f}fr" for _, a, b in ZONES)


MODES = [
    ("Červené svetlo", {630: 100, 650: 100, 660: 100, 670: 100},
     [("Spektrum", "viditeľné, 630, 650, 660 a 670 nm"),
      ("Prienik", "pokožka a hlbšie vrstvy kože"),
      ("Na čo", "tvorba kolagénu, pružnosť a celkový vzhľad pleti"),
      ("Používa sa na", "starostlivosť o pleť, rovnomernejší tón a jemnejšiu textúru pokožky")]),
    ("Blízke infračervené (NIR)", {810: 100, 830: 100, 850: 100, 1060: 100},
     [("Spektrum", "neviditeľné, tesne za červenou: 810, 830, 850 a 1060 nm"),
      ("Prienik", "hlboko do tkanív, k svalom a kĺbom"),
      ("Na čo", "regenerácia po záťaži, pohodlie svalov a kĺbov, prekrvenie, energia v bunkách"),
      ("Používa sa na", "športovú aj každodennú regeneráciu a dni s vyššou fyzickou záťažou")]),
    ("Kombinácia", {630: 65, 650: 60, 660: 70, 670: 55, 810: 75, 830: 70, 850: 80, 1060: 60},
     [("Spektrum", "viditeľné aj neviditeľné, všetkých 8 vlnových dĺžok od 630 do 1060 nm"),
      ("Prienik", "koža aj hlboké tkanivá naraz"),
      ("Na čo", "pleť aj regenerácia v jednom sedení"),
      ("Prečo", "8 vlnových dĺžok pokryje širšie spektrum. Každú nastavíš zvlášť, od vypnutej po plný výkon, takže si režim poskladáš podľa seba")]),
]


def _screen(levels):
    bars = []
    for _, nm, color, *_ in WAVES:
        v = levels.get(nm, 0)
        fill = f'<i style="height:{max(v, 4)}%;background:{color if v else "#262626"};{"box-shadow:0 0 14px " + color if v else ""}"></i>'
        bars.append(f'<div class="md-bar"><b>{f"{v} %" if v else "0"}</b><div class="md-track">{fill}</div><span>{nm}</span></div>')
    return f'<div class="md-screen" aria-hidden="true"><div class="md-brand">ruby<span class="dot">.</span> RL PRO</div><div class="md-bars">{"".join(bars)}</div></div>'


def modes():
    cards = []
    for i, (name, levels, rows) in enumerate(MODES, 1):
        dl = "".join(f"<p><b>{k}:</b> {nb(v).replace(' nm', '&nbsp;nm')}</p>" for k, v in rows)
        nms = ",".join(str(k) for k, v in levels.items() if v)
        cards.append(f'<li role="button" tabindex="0" aria-pressed="false" data-nms="{nms}" data-mode="{name}"><div class="md-vis">{_screen(levels)}<span class="md-n">{i}</span></div><h3>{name}</h3>{dl}</li>')
    return f'<p class="md-hint">Vyber režim a v grafe nižšie uvidíš, ktoré vlnové dĺžky pracujú.</p><ul class="md">{"".join(cards)}</ul>'


def wavelength_chart(title=True):
    cols = _cols()
    head = "".join(f"<span>{n}</span>" for n, _, _ in ZONES)
    grid = "".join('<i></i>' for _ in ZONES)
    rows = []
    for grp, label, sub in (("red", "Červené svetlo", "630 až 670 nm"), ("nir", "Blízke infračervené", "810 až 1060 nm")):
        rows.append(f'<div class="wl-group"><b>{label}</b> <span>{sub}</span></div>')
        for i, (g, nm, color, depth, _, _) in enumerate(WAVES):
            if g != grp:
                continue
            w = WAVES[i]
            rows.append(f'<div class="wl-row" role="button" tabindex="0" data-nm="{nm}" data-where="{nb(w[4])}" data-use="{nb(w[5])}" data-depth="{int(depth*100)}" style="--c:{color}" aria-label="{nm} nm: {w[4]}"><span class="wl-nm" style="--c:{color}">{nm}&nbsp;nm</span>'
                        f'<div class="wl-lane" style="--cols:{cols}"><div class="wl-grid">{grid}</div>{_lane(i, nm, color, depth)}</div></div>')
    cards = "".join(
        f'<li data-nm="{nm}" style="--c:{color}"><div class="wl-c-nm">{nm}&nbsp;nm</div>'
        f'<div class="wl-c-k"><span>Kam preniká</span>{nb(where)}</div>'
        f'<div class="wl-c-k"><span>Na čo sa používa</span>{nb(use)}</div></li>'
        for _, nm, color, _, where, use in WAVES)
    h = ('<div class="wl-top"><h2 class="h2">8 vlnových dĺžok<span class="dot">.</span></h2>'
         '<p>' + nb('Každá vlnová dĺžka preniká inak hlboko. Červené svetlo zostáva v koži, blízke infračervené ide až do svalov a kĺbov. Panely ruby. RL PRO majú všetkých osem a každú zapneš alebo stlmíš zvlášť.') + '</p></div>') if title else ""
    return f'''<section class="wl" data-wl aria-label="Vlnové dĺžky a hĺbka prieniku">
  {h}
  {modes()}
  <h3 class="wl-sub">Kam ktorá vlnová dĺžka dosiahne</h3>
  <div class="wl-chart">
    <div class="wl-head"><span class="wl-h1">Vlnová dĺžka</span><div class="wl-zones" style="--cols:{cols}">{head}</div></div>
    <div class="wl-axis"><span></span><span>Hĺbka prieniku →</span></div>
    {"".join(rows)}
    <div class="wl-info" aria-live="polite"><span class="wl-info-hint">Prejdi myšou alebo ťukni na vlnovú dĺžku a uvidíš, kam dosiahne a na čo sa používa.</span></div>
  </div>
  <ul class="wl-cards">{cards}</ul>
  <p class="wl-note">{nb("Orientačné rozdelenie podľa štúdií fotobiomodulácie a údajov výrobcu. Skutočná hĺbka závisí od pokožky, vzdialenosti od panela a intenzity. Panely ruby. nie sú zdravotnícke pomôcky.")}</p>
</section>
'''


CSS = """
.wl{padding:72px var(--pad);border-top:1px solid var(--line)}
.wl-top{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-end;gap:24px;margin-bottom:40px}
.wl-top p{margin:0;max-width:560px;color:#D6D6D6}
.wl-chart{background:#0B0B0B;border:1px solid var(--line);border-radius:16px;padding:28px 28px 20px}
.wl-head,.wl-row,.wl-axis{display:grid;grid-template-columns:96px 1fr;gap:16px;align-items:center}
.wl-h1{font-family:var(--display);font-weight:700;font-size:15px}
.wl-zones{display:grid;grid-template-columns:var(--cols)}
.wl-zones span{font-family:var(--display);font-weight:700;font-size:14px;padding:0 6px;border-left:1px solid #3A3A3A;line-height:1.2}
.wl-axis{margin:6px 0 8px}.wl-axis span:last-child{font-size:12px;color:var(--muted-2);padding-left:6px}
.wl-group{margin:18px 0 4px;font-size:13px;color:var(--muted-2)}.wl-group b{color:#fff;font-weight:600;font-size:14px;margin-right:6px}
.wl-nm{font-size:15px;font-weight:600;white-space:nowrap;display:flex;align-items:center;gap:8px}
.wl-nm::before{content:"";width:8px;height:8px;border-radius:50%;background:var(--c);box-shadow:0 0 10px var(--c)}
.wl-lane{position:relative;height:56px}
.wl-grid{position:absolute;inset:0;display:grid;grid-template-columns:var(--cols)}
.wl-grid i{border-left:1px solid #222}
.wl-grid i:nth-child(4){border-left-color:#555}
.wl-svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
.wl-cards{list-style:none;margin:28px 0 0;padding:0;display:grid;grid-template-columns:repeat(4,1fr);gap:12px}
.wl-cards li{background:var(--panel);border-radius:14px;padding:18px 18px 20px;border-top:3px solid var(--c);display:flex;flex-direction:column;gap:12px}
.wl-c-nm{font-family:var(--display);font-weight:800;font-size:22px;line-height:1}
.wl-c-k{font-size:14px;line-height:1.45;color:#fff}.wl-c-k span{display:block;font-size:12px;color:var(--muted-2);margin-bottom:2px}
.wl-note{font-size:13px;color:var(--muted-2);margin:18px 0 0;max-width:820px}
.post .wl{padding:16px 0 8px;border-top:0}.post .wl-cards{grid-template-columns:repeat(2,1fr);padding:0}.post .wl-cards li{margin:0;padding:18px 18px 20px}.post .wl-cards li::before,.post .wl-cards li::marker{content:none;display:none}.post .wl-note{font-size:13px}
@media (max-width:1000px){.wl-cards{grid-template-columns:repeat(2,1fr)}}
@media (max-width:640px){.wl{padding:48px var(--pad)}.wl-chart{padding:18px 14px 14px}
.wl-head,.wl-row,.wl-axis{grid-template-columns:64px 1fr;gap:8px}.wl-nm{font-size:13px;gap:6px}.wl-nm::before{width:6px;height:6px}
.wl-zones span{font-size:10px;padding:0 3px;writing-mode:vertical-rl;transform:rotate(180deg);height:64px;text-align:left}
.wl-h1{font-size:12px}.wl-lane{height:44px}.wl-cards,.post .wl-cards{grid-template-columns:1fr}}
"""
