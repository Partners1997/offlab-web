# OFF. Lab — obsah webu na jednom mieste.
# Ceny, názvy a texty sa menia tu. Potom spusti: python3 build.py

SITE = {
    # PostHog (EU), verejný projektový kľúč, režim bez cookies
    "posthog_key": "phc_tVhQWeL9WmxkHo2DemcDzLHtXHyzqyowiESCxGMjzvLK",
    "posthog_host": "https://eu.i.posthog.com",
    "name": "OFF. Lab",
    "url": "https://offlab.sk",          # [OVERIŤ] finálna doména
    "phone": "+421 917 358 970",
    "phone_href": "+421917358970",
    "email": "daniel@offlab.sk",
    "instagram": "https://www.instagram.com/off.labsk/",
    "studio_url": "https://www.offstudio.sk",
    "company": "OFF contrast studio Bratislava s. r. o.",
    "address": "Sládkovičova 14016/27A, 974 05 Banská Bystrica",
    "ids": "IČO 57762155 · DIČ 2123020306 · IČ DPH SK2123020306",
    "register": "Zapísaná v Obchodnom registri Okresného súdu Banská Bystrica, oddiel Sro, vložka č. 56811/S",
    "owner": "Mgr. Dávid Daniel",
}

# --- kresby produktov (čiarové, podľa návrhu V2) -----------------------------
def art(kind, stroke="#000000", fill="#F5F1ED", width="2"):
    s = f'fill="none" stroke="{stroke}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"'
    a = {
        "tub": f'<svg viewBox="0 0 300 300" {s}><rect x="30" y="90" width="190" height="130" rx="26"/><rect x="46" y="106" width="158" height="98" rx="14"/><path d="M66 140h44M130 140h54M80 164h30M126 164h44"/><rect x="232" y="130" width="46" height="90" rx="6"/><path d="M242 148h26M242 160h26M242 172h26M220 190h12"/></svg>',
        "tub_pro": f'<svg viewBox="0 0 300 300" {s}><rect x="10" y="90" width="214" height="130" rx="26"/><rect x="26" y="106" width="182" height="98" rx="14"/><path d="M48 140h52M120 140h66M62 164h36M118 164h54"/><rect x="236" y="130" width="46" height="90" rx="6"/><path d="M246 148h26M246 160h26M246 172h26M224 190h12"/></svg>',
        "tub_steel": f'<svg viewBox="0 0 300 300" {s}><rect x="30" y="90" width="190" height="130" rx="8"/><rect x="46" y="106" width="158" height="98" rx="4"/><path d="M66 140h44M130 140h54M80 164h30M126 164h44"/><rect x="232" y="130" width="46" height="90" rx="4"/><path d="M242 148h26M242 160h26M242 172h26M220 190h12"/></svg>',
        "tub_steel_pro": f'<svg viewBox="0 0 300 300" {s}><rect x="14" y="90" width="190" height="130" rx="8"/><rect x="30" y="106" width="158" height="98" rx="4"/><path d="M50 140h44M114 140h54M64 164h30M110 164h44"/><rect x="218" y="96" width="68" height="124" rx="4"/><path d="M230 116h44M230 130h44M230 144h44M230 158h44M204 190h14"/></svg>',
        "chiller": f'<svg viewBox="0 0 300 300" {s}><rect x="84" y="66" width="132" height="168" rx="10"/><path d="M106 98h88M106 116h88M106 134h88M106 152h88"/><circle cx="150" cy="198" r="12"/><path d="M100 234v12M200 234v12"/></svg>',
        "mat": f'<svg viewBox="0 0 300 300" {s}><rect x="36" y="104" width="228" height="96" rx="8"/><path d="M36 136h228M36 168h228M93 104v96M150 104v96M207 104v96"/></svg>',
        "panel": f'<svg viewBox="0 0 300 300" {s}><rect x="92" y="24" width="116" height="252" rx="8"/><path d="M116 50v210M139 50v210M162 50v210M185 50v210" stroke-width="9" stroke-dasharray="0 23"/></svg>',
        "stand": f'<svg viewBox="0 0 300 300" {s}><rect x="118" y="34" width="64" height="120" rx="6"/><path d="M150 154v104M150 258l-56 16M150 258l56 16M104 92h-22M196 92h22"/><circle cx="94" cy="276" r="4"/><circle cx="206" cy="276" r="4"/></svg>',
        "mask": f'<svg viewBox="0 0 300 300" {s}><path d="M62 132H38M238 132h24"/><path d="M150 46c54 0 88 38 88 98 0 66-38 110-88 110s-88-44-88-110c0-60 34-98 88-98z" fill="{fill}"/><rect x="94" y="120" width="46" height="22" rx="11"/><rect x="160" y="120" width="46" height="22" rx="11"/><rect x="128" y="196" width="44" height="14" rx="7"/></svg>',
        "pants": f'<svg viewBox="0 0 300 300" {s}><path d="M108 70V58a16 16 0 0 1 16-16h52a16 16 0 0 1 16 16v30"/><rect x="70" y="66" width="72" height="200" rx="26" fill="{fill}"/><path d="M70 126h72M70 176h72M70 226h72"/><rect x="158" y="84" width="72" height="200" rx="26" fill="{fill}"/><path d="M158 144h72M158 194h72M158 244h72"/></svg>',
        "pants_air": f'<svg viewBox="0 0 300 300" {s}><rect x="70" y="66" width="72" height="200" rx="26" fill="{fill}"/><path d="M70 126h72M70 176h72M70 226h72"/><rect x="158" y="84" width="72" height="200" rx="26" fill="{fill}"/><path d="M158 144h72M158 194h72M158 244h72"/><rect x="92" y="88" width="28" height="22" rx="6"/><rect x="180" y="106" width="28" height="22" rx="6"/></svg>',
        "gun": f'<svg viewBox="0 0 300 300" {s}><rect x="150" y="150" width="56" height="130" rx="26" fill="{fill}" transform="rotate(-9 178 158)"/><rect x="96" y="104" width="160" height="64" rx="32" fill="{fill}"/><path d="M74 136h22"/><circle cx="54" cy="136" r="20" fill="{fill}"/><path d="M22 120v32M10 128v16"/></svg>',
        "gun_mini": f'<svg viewBox="0 0 300 300" {s}><rect x="140" y="146" width="48" height="96" rx="22" fill="{fill}" transform="rotate(-9 164 150)"/><rect x="104" y="110" width="124" height="54" rx="27" fill="{fill}"/><path d="M84 137h20"/><circle cx="66" cy="137" r="17" fill="{fill}"/><path d="M38 124v26"/></svg>',
    }
    return a[kind]

LINE_ART = {
    "tub": '<svg class="art" viewBox="0 0 300 340" fill="none" stroke="#000000" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><rect x="52" y="96" width="330" height="300" rx="40" fill="#FFFFFF"/><rect x="76" y="120" width="330" height="300" rx="24" fill="#FFFFFF"/><path d="M76 178h224"/><path d="M104 214h52M184 214h90M128 246h36M196 246h72M104 278h60M190 278h40"/><rect x="196" y="36" width="78" height="36" rx="18"/><text x="235" y="60" text-anchor="middle" font-family="Poppins, sans-serif" font-weight="600" font-size="15" fill="#000000" stroke="none">3 °C</text></svg>',
    "panel": '<svg class="art" viewBox="0 0 300 340" fill="none" stroke="#000000" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><rect x="96" y="30" width="184" height="360" rx="8"/><path d="M133 70v300M170 70v300M206 70v300M243 70v300" stroke-width="13" stroke-dasharray="0 34"/></svg>',
    "pants": '<svg class="art" viewBox="0 0 300 340" fill="none" stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M106 80V52a20 20 0 0 1 20-20h80a20 20 0 0 1 20 20v68"/><rect x="60" y="76" width="92" height="320" rx="34" fill="#1A1A1A"/><path d="M60 156h92M60 226h92M60 296h92"/><rect x="180" y="116" width="92" height="320" rx="34" fill="#1A1A1A"/><path d="M180 196h92M180 266h92"/></svg>',
}

# --- produkty -----------------------------------------------------------------
# price: text ceny; "[CENA]" = doplniť. vat: True = cena s DPH.
FROSTBOX_MODELS = [
    {"id": "frostbox", "temp_text": "<ul class=\"pts\"><li><b>Rozsah 3 až 40 °C</b>, samostatný chladič <a href=\"chiller-ultra.html\">Chiller Ultra</a></li><li><b>300 l vody z 20 na 3 °C za 3,5 hodiny</b>, potom teplotu drží sám</li><li><b>Displej aj mobilná appka</b> na ovládanie</li></ul>", "cool_val": "3,5 h", "cool_lbl": "Z 20 na 3 °C", "photo": "frostbox", "colors": True, "color_text": "Biela alebo čierna", "name": "frostbox.", "short": "frostbox.", "art": "tub",
     "material": "Kompozit", "price": "4 290 €", "price_note": "s DPH · s chladičom Chiller Ultra · bez DPH 3 487,80 €",
     "dims": "200 × 80 × 66", "volume": "", "power": "",
     "desc": "<ul class=\"pts\"><li><b>Kompozitná vaňa</b> so samostatným chladičom Chiller Ultra</li><li><b>Jednodielny CNC plášť</b> z akrylátu, skleného vlákna a živice</li></ul>",
     "gallery": [("frostbox-g1", "frostbox. v kúpeľni OFF. Studio"), ("frostbox-g2", "frostbox. s modrým svetlom a schodíkom"), ("frostbox-g3", "frostbox. s termokrytom v záhradnom domčeku"), ("frostbox-g4", "frostbox. s krytom a schodíkom pri vstupe")]},
    {"id": "frostbox-pro", "temp_text": "<ul class=\"pts\"><li><b>Chladič je zabudovaný priamo vo vani</b></li><li><b>Až na 3 °C</b>, teplotu potom drží sám</li><li><b>Ovládanie na displeji</b></li></ul>", "cool_val": "Vo vani", "cool_lbl": "Integrovaný chladič", "photo": "frostbox-pro", "colors": True, "color_text": "Biela alebo čierna", "name": "frostbox. pro", "short": "pro", "art": "tub_pro",
     "material": "Kompozit", "price": "7 390 €", "price_note": "s DPH · integrovaný chladič · bez DPH 6 008,13 €",
     "dims": "195 × 80 × 71", "volume": "", "power": "",
     "desc": "<ul class=\"pts\"><li><b>Kompozitná vaňa s chladičom vo vnútri</b></li><li><b>Zapojíš do zásuvky</b> a funguje</li><li><b>Polyuretánová izolácia</b> drží stálu teplotu vody</li></ul>",
     "gallery": [("frostbox-pro-g1", "frostbox. pro na terase, pohľad spredu"), ("frostbox-pro-g2", "frostbox. pro naplnená vodou, detail vane"), ("frostbox-pro-g3", "frostbox. pro zozadu, ovládací panel a chladič"), ("frostbox-pro-g4", "frostbox. pro v OFF. Studio")]},
    {"id": "frostbox-steel", "temp_text": "<ul class=\"pts\"><li><b>Rozsah 3 až 40 °C</b>, samostatný chladič <a href=\"chiller-ultra.html\">Chiller Ultra</a></li><li><b>300 l vody z 20 na 3 °C za 3,5 hodiny</b>, potom teplotu drží sám</li><li><b>Displej aj mobilná appka</b> na ovládanie</li></ul>", "cool_val": "3,5 h", "cool_lbl": "Z 20 na 3 °C", "photo": "frostbox-steel", "colors": False, "color_text": "Prírodná nerez", "name": "frostbox. steel", "short": "steel", "art": "tub_steel",
     "material": "Nerezová oceľ 304", "price": "4 890 €", "price_note": "s DPH · s chladičom Chiller Ultra · bez DPH 3 975,61 €",
     "dims": "150 × 77 × 61", "volume": "", "power": "",
     "desc": "<ul class=\"pts\"><li><b>Oválna vaňa z nerezu 304</b> so samostatným chladičom Chiller Ultra</li><li><b>Nehrdzavie</b> a ľahko sa udržiava v čistote</li></ul>",
     "gallery": [("frostbox-steel-g1", "frostbox. steel na terase penziónu Mayerhoff v Banskej Štiavnici"), ("frostbox-steel-g2", "frostbox. steel s chladičom pri kamennom múre"), ("frostbox-steel-g3", "frostbox. steel v kúpeľni s chladičom, upravená fotka"), ("frostbox-steel-g4", "frostbox. steel zboku, nerezový plášť, upravená fotka")]},
    {"id": "frostbox-steel-pro", "temp_text": "<ul class=\"pts\"><li><b>Chladič je zabudovaný priamo vo vani</b></li><li><b>Až na 3 °C</b>, teplotu potom drží sám</li><li><b>Ovládanie na displeji</b></li></ul>", "cool_val": "Vo vani", "cool_lbl": "Integrovaný chladič", "photo": "frostbox-steel-pro", "colors": False, "color_text": "Prírodná nerez", "name": "frostbox. steel pro", "short": "steel pro", "art": "tub_steel_pro",
     "material": "Nerezová oceľ 304", "price": "6 090 €", "price_note": "s DPH · integrovaný chladič · bez DPH 4 951,22 €",
     "dims": "113 × 78 × 183", "volume": "", "power": "",
     "desc": "<ul class=\"pts\"><li><b>Vaňa z nerezu 304 s chladičom vo vnútri</b></li><li><b>Zapojíš do zásuvky</b> a funguje</li><li><b>Výška 183 cm</b> vrátane zábradlia</li></ul>",
     "gallery": [("frostbox-steel-pro-g1", "frostbox. steel pro spredu, displej a ventilátor chladiča"), ("frostbox-steel-pro-g2", "frostbox. steel pro zboku s krytom a zábradlím"), ("frostbox-steel-pro-g3", "Detail nerezového tela s logom frostbox."), ("frostbox-steel-pro", "frostbox. steel pro, celá vaňa so zábradlím")]},
]


# ruby. panely a stojany, každý má vlastnú stránku
RUBY_ITEMS = [
    {"sku": "rl-pro-100", "photo": "ruby-rl-pro-100",  "slug": "ruby-rl-pro-100.html",  "kind": "panel", "name": "RL PRO 100",  "size": "32 × 23 cm",  "price": "296 €",   "use": "Najmenší panel. Postavíš ho na stôl alebo zavesíš na stenu.", "stand": "ms-300"},
    {"sku": "rl-pro-300", "photo": "ruby-rl-pro-300",  "slug": "ruby-rl-pro-300.html",  "kind": "panel", "name": "RL PRO 300",  "size": "92 × 23 cm",  "price": "959 €",   "use": "Vyšší úzky panel na stenu alebo na stojan.", "stand": "ms-300"},
    {"sku": "rl-pro-600", "photo": "ruby-rl-pro-600",  "slug": "ruby-rl-pro-600.html",  "kind": "panel", "name": "RL PRO 600",  "size": "92 × 42 cm",  "price": "1 590 €", "use": "Široký panel na stenu alebo na stojan.", "stand": "ms-300"},
    {"sku": "rl-pro-1000", "photo": "ruby-rl-pro-1000", "slug": "ruby-rl-pro-1000.html", "kind": "panel", "name": "RL PRO 1000", "size": "153 × 42 cm", "price": "2 690 €", "use": "Panel na celé telo. Dovezieme a nainštalujeme.", "stand": "ms-300-pro"},
    {"sku": "rl-pro-1200", "photo": "ruby-rl-pro-1200", "slug": "ruby-rl-pro-1200.html", "kind": "panel", "name": "RL PRO 1200", "size": "184 × 42 cm", "price": "2 990 €", "use": "Vysoký panel na celé telo. Dovezieme a nainštalujeme.", "stand": "ms-300-pro"},
    {"sku": "rl-pro-2000", "photo": "ruby-rl-pro-2000", "slug": "ruby-rl-pro-2000.html", "kind": "panel", "name": "RL PRO 2000", "size": "189 × 58 cm", "price": "3 329 €", "use": "Najväčší panel v rade. Dovezieme a nainštalujeme.", "stand": "ms-300-pro"},
    {"sku": "ms-300", "photo": "ruby-ms-300", "slug": "ruby-stojan-ms-300.html",     "kind": "stand", "name": "Stojan MS 300",     "size": "pre RL PRO 100 až 600",  "price": "289 €", "use": "Stojan pre menšie panely. Panel postavíš kamkoľvek, nemusíš vŕtať do steny.",
     "long": ["**Pre panely RL PRO 100 až 600**", "**Bez vŕtania do steny**, panel postavíš kamkoľvek", "**Zvislo aj vodorovne, otáčanie o 360°**: svietiš postojačky, posediačky aj poležiačky", "**Ručné nastavenie výšky**"]},
    {"sku": "ms-300-pro", "photo": "ruby-ms-300-pro", "slug": "ruby-stojan-ms-300-pro.html", "kind": "stand", "name": "Stojan MS 300 PRO", "size": "pre RL PRO 1000 až 2000", "price": "739 €", "use": "Stojan pre veľké panely s elektrickým nastavením výšky. Dovezieme a nainštalujeme.",
     "long": ["**Pre panely RL PRO 1000 až 2000**", "**Elektrická výška na ovládač**, panel prispôsobíš každému bez dvíhania", "**Zvislo aj vodorovne, otáčanie o 360°**", "**Adrián Guľa aj Dalibor Dvorský** ho majú doma", "**Dovezieme a nainštalujeme**"]},
]

# Všetky produkty pre prehľad. line = frostbox / ruby / tempo
PRODUCTS = [
    {"line": "frostbox", "name": "frostbox<span class=\"dot\">.</span>", "desc": "Ochladzovacia vaňa · kompozit, s chladičom", "price": "4 290 € s DPH", "art": "tub", "photo": "frostbox", "href": "frostbox.html"},
    {"line": "frostbox", "name": "frostbox<span class=\"dot\">.</span> pro", "desc": "Ochladzovacia vaňa · kompozit, integrovaný chladič", "price": "7 390 € s DPH", "art": "tub_pro", "photo": "frostbox-pro", "href": "frostbox-pro.html"},
    {"line": "frostbox", "name": "frostbox<span class=\"dot\">.</span> steel", "desc": "Ochladzovacia vaňa · nerez, s chladičom", "price": "4 890 € s DPH", "art": "tub_steel", "photo": "frostbox-steel", "href": "frostbox-steel.html"},
    {"line": "frostbox", "name": "frostbox<span class=\"dot\">.</span> steel pro", "desc": "Ochladzovacia vaňa · nerez, integrovaný chladič", "price": "6 090 € s DPH", "art": "tub_steel_pro", "photo": "frostbox-steel-pro", "href": "frostbox-steel-pro.html"},
    {"line": "frostbox", "name": "frostbox<span class=\"dot\">.</span> air", "desc": "Nafukovacia vaňa · s taškou a pumpou, set s chladičom 2 990 €", "price": "699 € s DPH", "art": "tub", "photo": "frostbox-air", "href": "frostbox-air.html"},
    {"line": "frostbox", "name": "Chladič", "desc": "Chiller Ultra · z 20 na 3 °C za 3,5 h", "price": "2 490 € s DPH", "art": "chiller", "photo": "chiller-ultra", "href": "chiller-ultra.html"},
    {"line": "frostbox", "name": "Podložka", "desc": "drops. · protišmyková, pod vaňu aj saunu", "price": "309 € s DPH", "art": "mat", "photo": "drops", "href": "frostbox.html#prislusenstvo"},
    {"line": "ruby", "name": "ruby<span class=\"dot\">.</span> RL PRO 100", "desc": "Red light panel · 32 × 23 cm", "price": "296 € s DPH", "art": "panel", "photo": "ruby-rl-pro-100", "href": "ruby-rl-pro-100.html"},
    {"line": "ruby", "name": "ruby<span class=\"dot\">.</span> RL PRO 300", "desc": "Red light panel · 92 × 23 cm", "price": "959 € s DPH", "art": "panel", "photo": "ruby-rl-pro-300", "href": "ruby-rl-pro-300.html"},
    {"line": "ruby", "name": "ruby<span class=\"dot\">.</span> RL PRO 600", "desc": "Red light panel · 92 × 42 cm", "price": "1 590 € s DPH", "art": "panel", "photo": "ruby-rl-pro-600", "href": "ruby-rl-pro-600.html"},
    {"line": "ruby", "name": "ruby<span class=\"dot\">.</span> RL PRO 1000", "desc": "Red light panel · 153 × 42 cm", "price": "2 690 € s DPH", "art": "panel", "photo": "ruby-rl-pro-1000", "href": "ruby-rl-pro-1000.html"},
    {"line": "ruby", "name": "ruby<span class=\"dot\">.</span> RL PRO 1200", "desc": "Red light panel · 184 × 42 cm", "price": "2 990 € s DPH", "art": "panel", "photo": "ruby-rl-pro-1200", "href": "ruby-rl-pro-1200.html"},
    {"line": "ruby", "name": "ruby<span class=\"dot\">.</span> RL PRO 2000", "desc": "Red light panel · 189 × 58 cm", "price": "3 329 € s DPH", "art": "panel", "photo": "ruby-rl-pro-2000", "href": "ruby-rl-pro-2000.html"},
    {"line": "ruby", "name": "Stojan MS 300", "desc": "Stojan na panel · pre RL PRO 100 až 600", "price": "289 € s DPH", "art": "stand", "photo": "ruby-ms-300", "href": "ruby-stojan-ms-300.html"},
    {"line": "ruby", "name": "Stojan MS 300 PRO", "desc": "Stojan na panel · pre RL PRO 1000 až 2000", "price": "739 € s DPH", "art": "stand", "photo": "ruby-ms-300-pro", "href": "ruby-stojan-ms-300-pro.html"},
    {"line": "ruby", "name": "ruby<span class=\"dot\">.</span> bed", "desc": "Posteľ s horným panelom · 9 vlnových dĺžok · pre štúdiá", "price": "14 990 € s DPH", "art": "panel", "photo": "ruby-bed", "href": "ruby-bed.html"},
    {"line": "ruby", "name": "ruby<span class=\"dot\">.</span> glow", "desc": "Red light maska · 4 vlnové dĺžky", "price": "299 € s DPH", "art": "mask", "photo": "ruby-glow", "href": "ruby-glow.html"},
    {"line": "tempo", "name": "tempo<span class=\"dot\">.</span> pro", "desc": "Kompresné nohavice · 8 komôr, jedna jednotka", "price": "619 € s DPH", "art": "pants", "photo": "tempo-pro", "href": "tempo-pro.html"},
    {"line": "tempo", "name": "tempo<span class=\"dot\">.</span> air", "desc": "Kompresné nohavice · bezdrôtové", "price": "549 € s DPH", "art": "pants_air", "photo": "tempo-air", "href": "tempo-air.html"},
    {"line": "tempo", "name": "tempo<span class=\"dot\">.</span> beat", "desc": "Masážna pištoľ · hot & cold", "price": "219 € s DPH", "art": "gun", "photo": "tempo-beat", "href": "tempo-beat.html"},
    {"line": "tempo", "name": "tempo<span class=\"dot\">.</span> beat mini", "desc": "Masážna pištoľ · na cesty", "price": "119 € s DPH", "art": "gun_mini", "photo": "tempo-beat-mini", "href": "tempo-beat-mini.html"},
]

ORDER_OPTIONS = [
    ("frostbox", "frostbox."),
    ("ruby", "ruby. panel"),
    ("ruby-glow", "ruby. glow"),
    ("tempo-pro", "tempo. pro"),
    ("tempo-air", "tempo. air"),
    ("tempo-beat", "tempo. beat"),
    ("tempo-beat-mini", "tempo. beat mini"),
    ("firma", "Zóna pre firmu"),
]


# --- e-shop -------------------------------------------------------------------
# Ceny v centoch S DPH (23 %). delivery: "install" = dovoz a inštalácia v cene,
# "parcel" = Packeta. Funkcia na serveri berie ceny LEN odtiaľto (catalog.json).
VAT_RATE = 23
SHOP = {
    "products": {
        "frostbox":           {"name": "frostbox.",            "price": 429000, "delivery": "install", "options": {"farba": ["Biela", "Čierna"]}, "url": "frostbox.html"},
        "frostbox-pro":       {"name": "frostbox. pro",        "price": 739000, "delivery": "install", "options": {"farba": ["Biela", "Čierna"]}, "url": "frostbox-pro.html"},
        "frostbox-steel":     {"name": "frostbox. steel",      "price": 489000, "delivery": "install", "url": "frostbox-steel.html"},
        "frostbox-steel-pro": {"name": "frostbox. steel pro",  "price": 609000, "delivery": "install", "url": "frostbox-steel-pro.html"},
        "chiller-ultra":      {"name": "Chiller Ultra",        "price": 249000, "delivery": "install", "url": "chiller-ultra.html"},
        "frostbox-air":       {"name": "frostbox. air",        "price": 69900,  "delivery": "parcel",  "url": "frostbox-air.html"},
        "frostbox-air-set":   {"name": "frostbox. air + Chiller Ultra", "price": 299000, "delivery": "install", "url": "frostbox-air.html"},
        "drops":              {"name": "podložka drops.",      "price": 30900,  "delivery": "install", "url": "frostbox.html#prislusenstvo"},
        "rl-pro-100":         {"name": "ruby. RL PRO 100",     "price": 29600,  "delivery": "parcel",  "url": "ruby-rl-pro-100.html"},
        "rl-pro-300":         {"name": "ruby. RL PRO 300",     "price": 95900,  "delivery": "parcel",  "url": "ruby-rl-pro-300.html"},
        "rl-pro-600":         {"name": "ruby. RL PRO 600",     "price": 159000, "delivery": "parcel",  "url": "ruby-rl-pro-600.html"},
        "rl-pro-1000":        {"name": "ruby. RL PRO 1000",    "price": 269000, "delivery": "install", "url": "ruby-rl-pro-1000.html"},
        "rl-pro-1200":        {"name": "ruby. RL PRO 1200",    "price": 299000, "delivery": "install", "url": "ruby-rl-pro-1200.html"},
        "rl-pro-2000":        {"name": "ruby. RL PRO 2000",    "price": 332900, "delivery": "install", "url": "ruby-rl-pro-2000.html"},
        "ms-300":             {"name": "Stojan MS 300",        "price": 28900,  "delivery": "parcel",  "url": "ruby-stojan-ms-300.html"},
        "ms-300-pro":         {"name": "Stojan MS 300 PRO",    "price": 73900,  "delivery": "install", "url": "ruby-stojan-ms-300-pro.html"},
        "ruby-glow":          {"name": "ruby. glow",           "price": 29900,  "delivery": "parcel",  "url": "ruby-glow.html"},
        "ruby-bed":           {"name": "ruby. bed",            "price": 1499000, "delivery": "install", "options": {"farba": ["čierna", "biela"]}, "url": "ruby-bed.html"},
        "tempo-pro":          {"name": "tempo. pro",           "price": 61900,  "delivery": "parcel",  "options": {"veľkosť": ["M", "L"]}, "url": "tempo-pro.html"},
        "tempo-air":          {"name": "tempo. air",           "price": 54900,  "delivery": "parcel",  "options": {"veľkosť": ["M", "L"]}, "url": "tempo-air.html"},
        "tempo-beat":         {"name": "tempo. beat",          "price": 21900,  "delivery": "parcel",  "url": "tempo-beat.html"},
        "tempo-beat-mini":    {"name": "tempo. beat mini",     "price": 11900,  "delivery": "parcel",  "url": "tempo-beat-mini.html"},
    },
    "shipping": {
        "install":       {"name": "Dovoz a inštalácia", "price": 0,   "note": "V cene. Termín dohodneme telefonicky."},
        "packeta-point": {"name": "Packeta: výdajné miesto alebo Z-BOX", "price": 390, "note": "Doručenie zvyčajne do 2 pracovných dní."},
        "packeta-home":  {"name": "Packeta: kuriér domov", "price": 590, "note": "Doručenie zvyčajne do 2 pracovných dní."},
        "pickup":        {"name": "Osobný odber: OFF. Studio Banská Bystrica", "price": 0, "note": "Ozveme sa, keď bude tovar pripravený."},
    },
    "pickup_address": "Sládkovičova 27A, 974 05 Banská Bystrica",
    "packeta_api_key": "549916cd8e424ed6",   # verejný kľúč pre výber výdajného miesta
}


# Realizácie – miesta, kde stoja naše produkty.
# photo = názov súboru v assets/img bez prípony (realizacia-xxx-{900,1600}.{jpg,webp}); None = zatiaľ bez fotky.
REALIZACIE_KAT = [("sport", "Šport"), ("fitness", "Fitness"), ("studio", "Štúdiá"), ("domov", "Domov")]
REALIZACIE = [
    {"id": "off-studio", "kat": "studio", "pre": "OFF. Studio", "kde": "Banská Bystrica",
     "co": "frostbox., infrasauna, ruby. RL PRO 2000, tempo. pro a tempo. air", "href": "frostbox.html", "photo": "studio", "featured": True, "gallery": [("realizacia-off-studio-2", "Infrasauna a red light panel v OFF. Studio", 1086, 724), ("realizacia-off-studio-3", "Red light panel nad lehátkom v OFF. Studio", 756, 1040)],
     "text": "Prvé štúdio kontrastnej terapie na Slovensku. V jednej súkromnej miestnosti sa strieda chlad vo frostboxe s teplom a červeným svetlom. Tu testujeme všetko, čo potom predávame."},
    {"id": "sfz", "mono": "SFZ", "kat": "sport", "pre": "Slovenská futbalová reprezentácia", "kde": "A mužstvo",
     "co": "frostbox. pro", "href": "frostbox-pro.html", "photo": "realizacia-sfz", "portrait": True,
     "text": "Ochladzovanie po tréningu a zápasoch, vaňa priamo na terase pri tíme. Stačí zásuvka, chladič je zabudovaný."},
    {"id": "szlh", "mono": "SZĽH", "kat": "sport", "pre": "Slovenská hokejová reprezentácia do 17 rokov", "kde": "Hokej",
     "co": "Recovery Room by OFF.: vaňa, sauna, tempo. nohavice a tempo. beat", "href": "tempo.html", "photo": "realizacia-szlh-u17", "portrait": True,
     "text": "Mobilná regeneračná zóna priamo pri tíme. Chlad, teplo, kompresia a masáž na jednom mieste medzi tréningami a zápasmi."},
    {"id": "szlh-u20", "mono": "SZĽH", "kat": "sport", "pre": "Slovenská hokejová reprezentácia do 20 rokov", "kde": "Majstrovstvá sveta v Kanade",
     "co": "5 párov tempo. air", "href": "tempo-air.html", "photo": "realizacia-szlh-u20", "portrait": True, "extra": ("realizacia-szlh-u20-2", "Balenie nohavíc tempo. air do kufrov reprezentácie do 20 rokov"),
     "text": "Pred odletom na majstrovstvá sveta do Kanady si dvadsiatka pribalila 5 párov bezdrôtových nohavíc tempo. air. Regenerácia nôh po zápasoch aj počas presunov, bez káblov a hadíc."},
    {"id": "hkm-zvolen", "mono": "HKM", "kat": "sport", "pre": "HKM Zvolen", "kde": "Zvolen",
     "co": "ruby. red light panel na stojane", "href": "ruby.html", "photo": "realizacia-hkm-zvolen", "portrait": True,
     "text": "Red light panel nad masážnym stolom v regeneračnej miestnosti klubu. Hráči ho používajú po tréningu aj zápase."},
    {"id": "love-them-running-club", "mono": "LTRC", "kat": "sport", "pre": "Love Them Running Club", "kde": "Bratislava",
     "co": "Recovery Room by OFF.: ochladzovacie vane po spoločnom behu", "href": "https://www.instagram.com/p/Dc0pqtwjF-h/", "photo": "realizacia-ltrc", "portrait": True,
     "ig": "https://www.instagram.com/p/Dc0pqtwjF-h/",
     "text": "Partnerstvo s bežeckou komunitou v Bratislave. Po spoločnom behu ich komunity si bežci dali recovery v ľadových vaniach Recovery Room by OFF."},
    {"id": "gulliver", "mono": "Gulliver", "kat": "fitness", "pre": "Gulliver Longevity", "kde": "Longevity centrum · Banská Bystrica",
     "co": "tempo. pro, tempo. air, tempo. beat a ruby. RL PRO 300", "href": "tempo-pro.html",
     "hrefs": ["tempo-pro.html", "tempo-air.html", "tempo-beat.html", "ruby-rl-pro-300.html"],
     "photo": "realizacia-gulliver", "portrait": True, "extra": ("realizacia-gulliver-2", "Panel ruby. RL PRO 300 v regeneračnej miestnosti Gulliver Longevity"),
     "text": "V regeneračnej miestnosti longevity centra v Banskej Bystrici sú kompresné nohavice tempo. pro a tempo. air, masážna pištoľ tempo. beat a panel ruby. RL PRO 300 na stojane."},
    {"id": "bb-gym-11", "mono": "GYM 11", "kat": "fitness", "pre": "BB GYM 11", "kde": "Fitness centrum",
     "co": "frostbox. steel pro", "href": "frostbox-steel-pro.html", "photo": "realizacia-bb-gym-11", "portrait": True,
     "text": "Ochladzovacia vaňa ako súčasť služieb pre členov."},
    {"id": "dracula-gym", "mono": "Dracula", "kat": "fitness", "pre": "Dracula Gym", "kde": "Fitness centrum",
     "co": "frostbox. steel a Chiller Ultra", "href": "frostbox-steel.html", "photo": "realizacia-dracula-gym", "portrait": True,
     "text": "Chlad po tréningu priamo vo fitku."},
    {"id": "adrian-gula", "mono": "AG", "kat": "domov", "pre": "Adrián Guľa", "kde": "Domáce wellness",
     "co": "ruby. RL PRO 1000 a stojan MS 300 PRO", "href": "ruby-rl-pro-1000.html", "photo": "realizacia-adrian-gula", "portrait": True,
     "text": "Red light panel na elektrickom stojane priamo v obývačke. Regenerácia kedykoľvek, bez cesty do štúdia."},
    {"id": "dalibor-dvorsky", "mono": "DD", "kat": "domov", "pre": "Dalibor Dvorský", "kde": "Domáce wellness",
     "co": "ruby. RL PRO 1200 a stojan MS 300 PRO", "href": "ruby-rl-pro-1200.html", "photo": "realizacia-dalibor-dvorsky", "portrait": True,
     "text": "Red light panel na elektrickom stojane v spálni. Regenerácia po tréningu aj zápase priamo doma."},
    {"id": "lucenec", "mono": "HK", "kat": "domov", "pre": "Domácnosť mladého hokejistu", "kde": "Domáce wellness",
     "co": "ruby. RL PRO 600 a stojan MS 300", "href": "ruby-rl-pro-600.html", "photo": "realizacia-lucenec", "portrait": True,
     "text": "Panel vodorovne na stojane nad posteľou. Po tréningu si ľahne a svetlo mu svieti na celý chrbát, kým oddychuje."},
    {"id": "ilava", "mono": "IL", "kat": "domov", "pre": "Domácnosť v Ilave", "kde": "Ilava",
     "co": "frostbox. a podložka drops.", "href": "frostbox.html", "photo": "realizacia-ilava", "portrait": True,
     "text": "Vaňa v drevenom domčeku v záhrade, s potlačou s logom majiteľa. Z vane rovno na trávnik."},
]


# Technické údaje panelov ruby. podľa ponuky výrobcu (Shenzhen Idea Light, RL PRO, 8 vlnových dĺžok)
RUBY_SPECS = {
    "rl-pro-100":  {"leds": 72,   "watt": 120,  "kg": "3,9",  "dims": "32 × 23 × 6,5 cm",  "irr": 130,
                    "for": ["**Tvár, krk, ruky** alebo jedna partia, napríklad koleno či rameno", "**Na stôl alebo na stenu**, kým pracuješ alebo čítaš"],
                    "how": ["**15 až 30 cm** od panelu", "**10 minút** na jednu partiu", "**Okuliare z balenia** pri svietení na tvár"],
                    "why": ["**Rovnakých 8 vlnových dĺžok** ako veľké modely", "**Prvý red light domov** alebo doplnok k veľkému panelu"]},
    "rl-pro-300":  {"leds": 216,  "watt": 360,  "kg": "8,5",  "dims": "92 × 23 × 6,5 cm",  "irr": 140,
                    "for": ["**Chrbát, nohy alebo trup** jednou stranou", "**Úzky tvar** sa zmestí aj do menšej spálne či kúpeľne, na stenu alebo na stojan MS 300"],
                    "how": ["**15 až 30 cm** od panelu, postojačky aj poležiačky", "**10 až 15 minút** na jednu stranu", "**Celé telo po častiach**, panel stačí otočiť"],
                    "why": ["**Celá dĺžka chrbta alebo nôh** naraz", "**Len 23 cm na šírku**", "**Kompromis medzi cenou a plochou**"]},
    "rl-pro-600":  {"leds": 432,  "watt": 720,  "kg": "15,3", "dims": "92 × 42 × 7 cm",    "irr": 140,
                    "for": ["**Celý trup alebo obe nohy naraz**", "**Najčastejšia voľba do domácnosti**, ktorá chce svietiť pravidelne a nečakať na otáčanie po malých častiach"],
                    "how": ["**15 až 30 cm** od panelu", "**10 až 15 minút** na prednú a 10 až 15 minút na zadnú stranu", "**Vodorovne nad posteľ** na stojane MS 300"],
                    "why": ["**432 LED a 720 W** v rozmere 92 × 42 cm", "**Dvojnásobná plocha** oproti RL PRO 300 pri rovnakej výške", "**O 1 100 € lacnejší** než RL PRO 1000, s rovnakými 8 vlnovými dĺžkami"]},
    "rl-pro-1000": {"leds": 720,  "watt": 1200, "kg": "28",   "dims": "153 × 42 × 6,5 cm", "irr": 140,
                    "for": ["**Takmer celé telo naraz**, postojačky aj poležiačky", "**Pre športovca aj menšie fitko**, regenerácia doma bez cesty do štúdia"],
                    "how": ["**20 až 40 cm** od panelu", "**10 až 15 minút na stranu**, bez presúvania panelu"],
                    "why": ["**Prvý panel v rade na celé telo**", "**Adrián Guľa** ho má doma v obývačke na stojane MS 300 PRO"]},
    "rl-pro-1200": {"leds": 864,  "watt": 1440, "kg": "29,4", "dims": "184 × 42 × 6,5 cm", "irr": 140,
                    "for": ["**Celé telo od hlavy po päty**, aj pre vysokých ľudí", "**Pre viac ľudí v domácnosti**, do fitka aj štúdia"],
                    "how": ["**20 až 40 cm** od panelu", "**10 až 15 minút** na prednú a zadnú stranu", "**Elektrická výška** na stojane MS 300 PRO"],
                    "why": ["**Výška 184 cm** pokryje aj vyššiu postavu bez dvíhania panelu", "**Dalibor Dvorský** ho má doma v spálni"]},
    "rl-pro-2000": {"leds": 1152, "watt": 1650, "kg": "44",   "dims": "189 × 58 × 6,5 cm", "irr": 140,
                    "for": ["**Celé telo vrátane rúk** po stranách", "**Pre štúdiá, fitness centrá a kluby** aj domácnosti, ktoré chcú to najväčšie"],
                    "how": ["**30 až 50 cm** od panelu", "**Celé telo naraz**, 10 až 15 minút na stranu"],
                    "why": ["**Najväčší a najsilnejší panel** v rade", "**1 152 LED** a šírka 58 cm", "**Nastavíš ho pre každého** na stojane MS 300 PRO s elektrickou výškou"]},
}
RUBY_COMMON = [
    ("Vlnové dĺžky", "8: 630, 650, 660, 670, 810, 830, 850 a 1060 nm"),
    ("LED", "dvojčipové (dual chip)"),
    ("Uhol šošovky", "30° alebo 60°"),
    ("Nastavenie jasu", "1 až 100 % pre každú vlnovú dĺžku zvlášť"),
    ("Pulzný režim", "1 až 10 000 Hz pre každú vlnovú dĺžku"),
    ("Ovládanie", "dotykový displej, mobilná appka cez Bluetooth, diaľkový ovládač"),
    ("Časovač", "áno"),
    ("Napätie", "100 až 240 V, bežná zásuvka"),
    ("V balení", "panel, napájací kábel, ochranné okuliare, návod"),
]

# Skladom: počet kusov podľa sku (pri veľkostiach podľa veľkosti). Ručne aktualizovať.
STOCK = {
    "tempo-air": {"M": 2, "L": 3},
    "tempo-beat": 5,
}
