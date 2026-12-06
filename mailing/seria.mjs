// OFF. Lab – uvítacia séria pre Brevo automatizáciu (3 e-maily po registrácii so súhlasom).
// Spustenie: node mailing/seria.mjs  →  mailing/seria-1.html, seria-2.html, seria-3.html
// HTML sa vkladá do Brevo ako šablóny; {{ contact.FIRSTNAME }} a {{ unsubscribe }} dopĺňa Brevo pri odoslaní.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { layout } from "../netlify/lib/mail.mjs";

const SITE = "https://offlab.sk";
const F = "font-family:Arial,Helvetica,sans-serif";
const hello = `<p style="margin:0 0 12px">{% if contact.FIRSTNAME %}Ahoj {{ contact.FIRSTNAME }},{% else %}Ahoj,{% endif %}</p>`;
const btn = (href, label) => `<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="margin:8px 0"><tr><td style="border-radius:999px;background:#000000;border:1px solid #000000"><a href="${SITE}${href}" style="display:inline-block;padding:13px 24px;${F};font-size:15px;font-weight:bold;color:#FFFFFF;text-decoration:none;border-radius:999px">${label}</a></td></tr></table>`;
const head = (t) => `<div style="${F};font-size:11px;letter-spacing:2px;text-transform:uppercase;color:#9C7759;font-weight:bold;margin-bottom:10px">${t}</div>`;
const row = (inner) => `<tr><td style="padding:28px 32px 0 32px">${inner}</td></tr>`;
const p = (t) => `<p style="margin:0 0 12px;${F};font-size:14px;line-height:1.7;color:#333333">${t}</p>`;
const item = (href, t, d) => `<tr><td style="padding:14px 0;border-bottom:1px solid #ECE7E2;${F};font-size:14px;line-height:1.6;color:#333333"><b style="color:#000000">${t}</b><br>${d}${href ? ` <a href="${SITE}${href}" style="color:#000000">Pozrieť</a>` : ""}</td></tr>`;
const list = (rows) => `<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">${rows.join("")}</table>`;
const NOTE = `Tento e-mail ti posielame, lebo máš v účte na offlab.sk zapnuté novinky. <a href="{{ unsubscribe }}" style="color:#7A7A7A">Odhlásiť sa</a> môžeš jedným klikom alebo v <a href="${SITE}/ucet.html" style="color:#7A7A7A">účte</a>.<br><br>`;

export const MAILS = [
  {
    file: "seria-1.html", day: 3, name: "OFF. Lab séria 1: čím začať",
    subject: "Vaňa, panel alebo nohavice? Čím začať",
    preheader: "Podľa toho, čo riešiš, si vyberieš za dve minúty.",
    title: `Čím začať<span style="color:#9C7759">.</span>`,
    intro: `${hello}<p style="margin:0">Najčastejšie sa nás ľudia pýtajú, čo z toho im reálne pomôže. Záleží na tom, čo riešiš.</p>`,
    body:
      row(list([
        item("/frostbox.html", "Chceš sa otužovať a rýchlejšie regenerovať", "Ľadová vaňa frostbox. s chladením. Voda má do 3 °C vždy, keď prídeš, a ľad nosiť nemusíš."),
        item("/ruby.html", "Chceš red light doma", "Panely ruby. od malého na tvár po celotelový s výškou 184 cm."),
        item("/tempo.html", "Máš ťažké nohy po tréningu", "Kompresné nohavice tempo. Pol hodina na gauči a na druhý deň sa cítiš ako nový."),
      ])) +
      row(p("Ak váhaš medzi viacerými, krátky sprievodca ťa prevedie výberom.") + btn("/co-je-pre-mna.html", "Otvoriť sprievodcu")) +
      row(p("Radšej sa opýtaš človeka? Odpíš na tento e-mail a poradíme ti podľa priestoru aj rozpočtu.")),
  },
  {
    file: "seria-2.html", day: 7, name: "OFF. Lab séria 2: kto to používa",
    subject: "Kde všade sú naše vane a panely",
    preheader: "Reprezentácie, hráči NHL aj bežné domácnosti.",
    title: `Kto to používa<span style="color:#9C7759">.</span>`,
    intro: `${hello}<p style="margin:0">Naše vane, red light panely aj kompresné nohavice používajú slovenská futbalová a hokejová reprezentácia aj hráči NHL, napríklad Dalibor Dvorský zo St. Louis Blues.</p>`,
    body:
      row(head("Z realizácií") + list([
        item("", "Slovenská futbalová reprezentácia", "frostbox. pro na terase pri tíme. Ochladzovanie po tréningu a zápasoch."),
        item("", "Slovenská hokejová reprezentácia do 17 rokov", "Mobilná regeneračná zóna pri tíme: vaňa, sauna, kompresné nohavice a masáž."),
        item("", "HKM Zvolen", "Red light panel ruby. v regeneračnej miestnosti klubu."),
        item("", "Dalibor Dvorský, NHL, St. Louis Blues", "Red light panel ruby. na stojane v spálni."),
        item("", "BB GYM 11 a Dracula Gym", "Ochladzovacie vane frostbox. pre členov fitness centier."),
      ])) +
      row(btn("/realizacie.html", "Pozrieť realizácie")) +
      row(p("Nemusíš kupovať naslepo. Vaňu, saunu aj red light si vieš vyskúšať v OFF. Studio v Banskej Bystrici.")),
  },
  {
    file: "seria-3.html", day: 14, name: "OFF. Lab séria 3: pripomienka zľavy",
    subject: "Tvojich 5 % na prvú objednávku stále čaká",
    preheader: "Kód netreba, zľava sa odpočíta v pokladni.",
    title: `5 % stále čaká<span style="color:#9C7759">.</span>`,
    intro: `${hello}<p style="margin:0">Na účte máš pripísanú zľavu 5 % na prvú objednávku a zatiaľ je nevyužitá.</p>`,
    body:
      `<tr><td style="padding:24px 32px 0 32px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#8A5A40;border-radius:12px"><tr><td style="padding:22px 24px;${F};color:#FFFFFF"><div style="font-size:20px;font-weight:bold;line-height:1.25">Ako ju využiť</div><div style="font-size:14px;line-height:1.7;margin-top:6px;color:#F3E9E2">1. Prihlás sa do účtu odkazom z e-mailu.<br>2. Vlož produkt do košíka.<br>3. V pokladni sa 5 % odpočíta samo.</div></td></tr></table></td></tr>` +
      row(btn("/produkty.html", "Vybrať produkt")) +
      row(p("Zľava platí na všetko vrátane vaní a panelov, okrem darčekových poukazov. Pri vani frostbox. je to vyše 200 €.")) +
      row(p("Ešte sa rozhoduješ? Zavolaj na +421 917 358 970 alebo sa príď pozrieť do OFF. Studio v Banskej Bystrici.")),
  },
];

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const dir = path.dirname(fileURLToPath(import.meta.url));
  for (const m of MAILS) fs.writeFileSync(path.join(dir, m.file), layout({ site: SITE, preheader: m.preheader, title: m.title, intro: m.intro, body: m.body, footerNote: NOTE }));
  console.log(MAILS.map((m) => `${m.file}: ${m.subject}`).join("\n"));
}
