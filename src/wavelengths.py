"""Graf vlnových dĺžok ruby.: kam ktorá preniká a na čo sa používa.
Vkladá sa na stránku ruby., na stránky panelov a do článku (skratka {{vlnove-dlzky}})."""
import math
import re
import random

# hranice vrstiev (podiel šírky osi)
ZONES = [("Pokožka", 0.0, 0.16), ("Škára", 0.16, 0.40), ("Podkožie", 0.40, 0.60),
         ("Svaly", 0.60, 0.84), ("Kĺby a šľachy", 0.84, 1.0)]

WAVES = [
    # nm, farba, hĺbka (0–1), kam, na čo
    ("red", 630, "#FF6A2B", 0.22, "Pokožka", "Starostlivosť o pleť a rovnomernejší tón pokožky"),
    ("red", 650, "#FF4433", 0.28, "Pokožka a vrchná škára", "Pleť po slnku, upokojenie podráždenej pokožky"),
    ("red", 660, "#EE2A35", 0.34, "Škára", "Najskúmanejšia červená: kolagén a pružnosť pleti"),
    ("red", 670, "#C9203A", 0.40, "Hlbšia škára", "Obnova pokožky a vlasová pokožka"),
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
            rows.append(f'<div class="wl-row"><span class="wl-nm" style="--c:{color}">{nm}&nbsp;nm</span>'
                        f'<div class="wl-lane" style="--cols:{cols}"><div class="wl-grid">{grid}</div>{_lane(i, nm, color, depth)}</div></div>')
    cards = "".join(
        f'<li style="--c:{color}"><div class="wl-c-nm">{nm}&nbsp;nm</div>'
        f'<div class="wl-c-k"><span>Kam preniká</span>{nb(where)}</div>'
        f'<div class="wl-c-k"><span>Na čo sa používa</span>{nb(use)}</div></li>'
        for _, nm, color, _, where, use in WAVES)
    h = ('<div class="wl-top"><h2 class="h2">8 vlnových dĺžok<span class="dot">.</span></h2>'
         '<p>' + nb('Každá vlnová dĺžka preniká inak hlboko. Červené svetlo zostáva v koži, blízke infračervené ide až do svalov a kĺbov. Panely ruby. RL PRO majú všetkých osem a každú zapneš alebo stlmíš zvlášť.') + '</p></div>') if title else ""
    return f'''<section class="wl" aria-label="Vlnové dĺžky a hĺbka prieniku">
  {h}
  <div class="wl-chart">
    <div class="wl-head"><span class="wl-h1">Vlnová dĺžka</span><div class="wl-zones" style="--cols:{cols}">{head}</div></div>
    <div class="wl-axis"><span></span><span>Hĺbka prieniku →</span></div>
    {"".join(rows)}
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
