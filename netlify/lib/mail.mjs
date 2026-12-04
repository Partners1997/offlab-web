// OFF. Lab – e-maily zákazníkom (Brevo). Šablóny sú tabuľkové, aby fungovali v Gmaile, Outlooku aj Apple Mail.
import CATALOG from "../functions/checkout/catalog.mjs";

export const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
export const eur = (cents) => {
  const n = (cents || 0) / 100;
  return n.toLocaleString("sk-SK", { minimumFractionDigits: n % 1 ? 2 : 0, maximumFractionDigits: 2 }).replace(/ | /g, " ") + " €";
};
const S = CATALOG.seller;
const BEIGE = "#9C7759";

function btn(href, label, dark = true) {
  return `<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="margin:8px 0"><tr><td style="border-radius:999px;background:${dark ? "#000" : "#fff"};border:1px solid #000"><a href="${esc(href)}" style="display:inline-block;padding:13px 24px;font-family:Arial,Helvetica,sans-serif;font-size:15px;font-weight:bold;color:${dark ? "#fff" : "#000"};text-decoration:none;border-radius:999px">${esc(label)}</a></td></tr></table>`;
}

function rows(pairs) {
  return `<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="font-family:Arial,Helvetica,sans-serif;font-size:14px;line-height:1.5;color:#111">${pairs
    .filter(([, v]) => v)
    .map(([k, v]) => `<tr><td valign="top" style="padding:6px 16px 6px 0;color:#6B6B6B;width:150px">${esc(k)}</td><td valign="top" style="padding:6px 0">${v}</td></tr>`)
    .join("")}</table>`;
}

function section(title, inner) {
  return `<tr><td style="padding:28px 32px 0 32px"><div style="font-family:Arial,Helvetica,sans-serif;font-size:11px;letter-spacing:2px;text-transform:uppercase;color:${BEIGE};font-weight:bold;margin-bottom:10px">${esc(title)}</div>${inner}</td></tr>`;
}

export function itemsTable(o) {
  const line = (l, r, bold = false, muted = false) =>
    `<tr><td style="padding:9px 0;border-bottom:1px solid #ECE7E2;font-size:14px;color:${muted ? "#6B6B6B" : "#111"};${bold ? "font-weight:bold;" : ""}">${l}</td><td align="right" style="padding:9px 0;border-bottom:1px solid #ECE7E2;font-size:14px;white-space:nowrap;color:${muted ? "#6B6B6B" : "#111"};${bold ? "font-weight:bold;" : ""}">${r}</td></tr>`;
  let h = `<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="font-family:Arial,Helvetica,sans-serif">`;
  for (const it of o.items) h += line(`${it.qty}× ${esc(it.name)}${it.opts ? `<br><span style="color:#6B6B6B;font-size:13px">${esc(it.opts)}</span>` : ""}`, eur(it.total));
  h += line(esc(o.shipName), o.shipPrice ? eur(o.shipPrice) : "v cene", false, !o.shipPrice);
  if (o.discount) h += line("Darčekový poukaz / zľava", "−" + eur(o.discount));
  h += `<tr><td style="padding:14px 0 4px;font-size:17px;font-weight:bold">Spolu</td><td align="right" style="padding:14px 0 4px;font-size:17px;font-weight:bold;white-space:nowrap">${eur(o.total)}</td></tr>`;
  h += `<tr><td colspan="2" style="font-size:12px;color:#6B6B6B">Vrátane DPH ${esc(String(CATALOG.vat_rate))} %${o.vat ? ` (${eur(o.vat)})` : ""}</td></tr></table>`;
  return h;
}

export function layout({ preheader, title, intro, body, site, footerNote = "" }) {
  return `<!doctype html><html lang="sk"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><meta name="supported-color-schemes" content="light"><title>${esc(title.replace(/<[^>]+>/g, ""))}</title></head>
<body style="margin:0;padding:0;background:#F3EFEB">
<div style="display:none;max-height:0;overflow:hidden;opacity:0">${esc(preheader)}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#F3EFEB"><tr><td align="center" style="padding:24px 12px">
<table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0" style="width:100%;max-width:600px;background:#ffffff;border-radius:14px;overflow:hidden">
<tr><td style="background:#000;padding:26px 32px"><a href="${esc(site)}"><img src="${esc(site)}/assets/img/logo-offlab.png" width="120" alt="OFF. Lab" style="display:block;width:120px;height:auto;border:0"></a></td></tr>
<tr><td style="padding:32px 32px 0 32px;font-family:Arial,Helvetica,sans-serif;color:#111">
<h1 style="margin:0 0 12px;font-size:28px;line-height:1.15;font-weight:bold;letter-spacing:-0.3px">${title}</h1>
<div style="font-size:15px;line-height:1.6;color:#333">${intro}</div></td></tr>
${body}
<tr><td style="padding:32px 32px 28px 32px;font-family:Arial,Helvetica,sans-serif;font-size:14px;line-height:1.6;color:#333">Máš otázku? Zavolaj na <a href="tel:${esc(S.phone.replace(/\s/g, ""))}" style="color:#000">${esc(S.phone)}</a> alebo odpovedz na tento e-mail.<br>Tím OFF<span style="color:${BEIGE}">.</span> Lab</td></tr>
<tr><td style="background:#F7F4F1;padding:20px 32px;font-family:Arial,Helvetica,sans-serif;font-size:11px;line-height:1.6;color:#7A7A7A">${footerNote}${esc(S.company)}, ${esc(S.address)}<br>${esc(S.ids)}<br>${esc(S.register)}<br><a href="${esc(site)}/obchodne-podmienky.html" style="color:#7A7A7A">Obchodné podmienky</a> · <a href="${esc(site)}/reklamacny-poriadok.html" style="color:#7A7A7A">Reklamačný poriadok</a> · <a href="${esc(site)}/odstupenie-od-zmluvy.html#online" style="color:#7A7A7A">Odstúpiť od zmluvy tu</a> · <a href="${esc(site)}/ochrana-sukromia.html" style="color:#7A7A7A">Ochrana súkromia</a></td></tr>
</table></td></tr></table></body></html>`;
}

function nextSteps(o, site) {
  if (o.ship === "install")
    return "Ozveme sa ti telefonicky a dohodneme termín dovozu a inštalácie. Pred termínom skontroluj, prosím, podmienky inštalácie: prístup na miesto, nosnosť podlahy, zásuvku 230 V s prúdovým chráničom a prípojku vody (článok 6 obchodných podmienok).";
  if (o.ship === "pickup")
    return `Keď bude tovar pripravený, napíšeme ti. Vyzdvihneš si ho v OFF. Studio, ${esc(CATALOG.pickup_address)}. Zober si so sebou číslo objednávky.`;
  if (o.ship === "packeta-point")
    return `Tovar odošleme cez Packetu na výdajné miesto <b>${esc(o.packeta || "")}</b>. Packeta ti pošle SMS a e-mail, keď bude zásielka pripravená na vyzdvihnutie.`;
  return "Tovar odošleme kuriérom Packeta na tvoju adresu. Packeta ti deň vopred pošle SMS a e-mail s časom doručenia.";
}

function legalBlock(site) {
  return section("Tvoje práva", `<div style="font-family:Arial,Helvetica,sans-serif;font-size:13px;line-height:1.6;color:#555">
Ako spotrebiteľ môžeš od zmluvy odstúpiť bez udania dôvodu do 14 dní od prevzatia tovaru, najjednoduchšie cez <a href="${esc(site)}/odstupenie-od-zmluvy.html#online" style="color:#000">online formulár</a>. Na tovar máš zákonnú záruku 24 mesiacov. Obchodné podmienky a formulár na odstúpenie máš v prílohe tohto e-mailu.</div>`);
}

export function orderMail(o, kind, site) {
  const addr = [o.customer.address, o.customer.company].filter(Boolean).map(esc).join("<br>");
  const info = rows([
    ["Číslo objednávky", `<b>${esc(o.order)}</b>`],
    ["Dátum", esc(o.date)],
    ["Platba", esc(o.payLabel)],
    ["Doprava", esc(o.shipName) + (o.packeta ? `<br><span style="color:#6B6B6B">${esc(o.packeta)}</span>` : "")],
    ["Fakturačné údaje", `${esc(o.customer.name)}${addr ? "<br>" + addr : ""}`],
    ["Kontakt", `${esc(o.customer.email)}<br>${esc(o.customer.phone)}`],
    ["Poznámka", o.note ? esc(o.note) : ""],
  ]);
  const summary = section("Objednávka", itemsTable(o));
  const details = section("Údaje", info);
  const invoice = o.invoiceUrl ? `<tr><td style="padding:16px 32px 0 32px">${btn(o.invoiceUrl, "Zobraziť faktúru", false)}</td></tr>` : "";
  const first = (o.customer.name || "").split(" ")[0];

  if (kind === "transfer") {
    const b = o.bank || {};
    const bank = section("Platba prevodom", `${rows([
      ["Suma", `<b>${eur(b.amount ?? o.total)}</b>`],
      ["IBAN", b.iban ? `<b style="letter-spacing:.5px">${esc(b.iban)}</b>` : ""],
      ["BIC / SWIFT", esc(b.bic || "")],
      ["Príjemca", esc(b.holder || "")],
      ["Referencia", b.reference ? `<b>${esc(b.reference)}</b>` : ""],
    ])}<div style="font-family:Arial,Helvetica,sans-serif;font-size:13px;line-height:1.6;color:#555;margin-top:10px">Referenciu uveď presne, podľa nej platbu automaticky spárujeme. Ak platba nepríde do 7 dní, objednávku zrušíme.</div>${b.url ? btn(b.url, "Pokyny na platbu") : ""}`);
    return {
      subject: `Objednávka ${o.order} prijatá – čakáme na platbu`,
      html: layout({ site, preheader: `Objednávka ${o.order} za ${eur(o.total)}. Pokyny na platbu prevodom vnútri.`,
        title: `Ďakujeme${first ? ", " + esc(first) : ""}<span style="color:${BEIGE}">.</span>`,
        intro: `Objednávku <b>${esc(o.order)}</b> sme prijali. Zostáva ju zaplatiť prevodom podľa údajov nižšie. Hneď ako platba príde, dáme ti vedieť a pustíme sa do vybavenia.`,
        body: bank + summary + details + legalBlock(site) }),
    };
  }
  if (kind === "paid_transfer") {
    return {
      subject: `Platba prijatá – objednávka ${o.order}`,
      html: layout({ site, preheader: `Platbu ${eur(o.total)} sme prijali.`,
        title: `Platba prijatá<span style="color:${BEIGE}">.</span>`,
        intro: `Platbu za objednávku <b>${esc(o.order)}</b> sme prijali. ${nextSteps(o, site)}`,
        body: summary + invoice }),
    };
  }
  return {
    subject: `Potvrdenie objednávky ${o.order}`,
    html: layout({ site, preheader: `Objednávka ${o.order} za ${eur(o.total)} je zaplatená. Čo bude ďalej.`,
      title: `Ďakujeme${first ? ", " + esc(first) : ""}<span style="color:${BEIGE}">.</span>`,
      intro: `Objednávku <b>${esc(o.order)}</b> sme prijali a je zaplatená. Týmto e-mailom ti ju potvrdzujeme.`,
      body: section("Čo bude ďalej", `<div style="font-family:Arial,Helvetica,sans-serif;font-size:15px;line-height:1.6;color:#333">${nextSteps(o, site)}</div>`) + summary + invoice + details + legalBlock(site) }),
  };
}

export function statusMail(o, status, extra, site) {
  const first = (o.customer.name || "").split(" ")[0];
  const hi = first ? `Ahoj ${esc(first)}, ` : "";
  const trk = (extra || "").trim();
  const t = {
    potvrdena: [`Objednávka ${o.order} je potvrdená`, `Objednávka potvrdená`, `${hi}tvoju objednávku <b>${esc(o.order)}</b> sme skontrolovali a pripravujeme ju. ${nextSteps(o, site)}`],
    odoslana_install: [`Termín inštalácie – objednávka ${o.order}`, `Termín inštalácie`, `${hi}k objednávke <b>${esc(o.order)}</b> máme termín dovozu a inštalácie${trk ? `: <b>${esc(trk)}</b>` : ""}. Ak ti nevyhovuje, zavolaj nám a nájdeme iný. Na mieste potrebujeme voľný prístup, zásuvku 230 V s prúdovým chráničom a prípojku vody.`],
    odoslana_pickup: [`Objednávka ${o.order} je pripravená na odber`, `Pripravené na odber`, `${hi}objednávka <b>${esc(o.order)}</b> ťa čaká v OFF. Studio, ${esc(CATALOG.pickup_address)}.${trk ? ` ${esc(trk)}` : ""} Pri odbere stačí povedať číslo objednávky.`],
    odoslana: [`Objednávka ${o.order} je na ceste`, `Zásielka je na ceste`, `${hi}objednávku <b>${esc(o.order)}</b> sme odovzdali Packete.${trk ? ` Číslo zásielky: <b>${esc(trk)}</b>.` : ""} Packeta ti pošle SMS a e-mail, keď bude zásielka ${o.ship === "packeta-point" ? "pripravená na výdajnom mieste" : "u kuriéra"}.`],
    dorucena: [`Ďakujeme za nákup – ${o.order}`, `Užívaj si OFF<span style="color:${BEIGE}">.</span>`, `${hi}${o.ship === "install" ? "vybavenie je nainštalované" : "objednávka je doručená"}. Ďakujeme, že si si vybral OFF. Lab. Ak by čokoľvek nefungovalo, ako má, ozvi sa nám, vyriešime to. Prvý zážitok si môžeš vyskúšať aj s nami v OFF. Studio.`],
    zrusena: [`Objednávka ${o.order} je zrušená`, `Objednávka zrušená`, `${hi}objednávku <b>${esc(o.order)}</b> sme zrušili.${o.paid ? " Zaplatenú sumu ti vrátime rovnakým spôsobom, akým si platil, najneskôr do 14 dní." : ""}${trk ? ` ${esc(trk)}` : ""} Ak ide o omyl, zavolaj nám.`],
    vratena: [`Peniaze vrátené – ${o.order}`, `Peniaze sú na ceste späť`, `${hi}k objednávke <b>${esc(o.order)}</b> sme ti vrátili ${eur(o.total)}. Na účte ich uvidíš zvyčajne do 5 až 10 pracovných dní podľa banky.`],
  };
  const key = status === "odoslana" && (o.ship === "install" || o.ship === "pickup") ? `odoslana_${o.ship}` : status;
  const [subject, title, intro] = t[key] || [];
  if (!subject) return null;
  let body = "";
  if (key === "odoslana" && trk && /^[A-Z]?\s?\d[\d\s]{6,}$/i.test(trk)) body += `<tr><td style="padding:16px 32px 0 32px">${btn(`https://tracking.packeta.com/sk/?id=${encodeURIComponent(trk.replace(/\s/g, ""))}`, "Sledovať zásielku")}</td></tr>`;
  if (key === "dorucena") body += `<tr><td style="padding:16px 32px 0 32px">${btn(site, "Pozrieť ďalšie produkty", false)}</td></tr>`;
  body += section("Objednávka", itemsTable(o));
  return { subject, html: layout({ site, preheader: intro.replace(/<[^>]+>/g, "").slice(0, 120), title: title.includes("span") ? title : `${esc(title)}<span style="color:${BEIGE}">.</span>`, intro, body }) };
}

export async function send({ to, name, subject, html, bcc = true, attachments }) {
  const key = process.env.BREVO_API_KEY;
  if (!key) return { ok: false, error: "BREVO_API_KEY chýba" };
  const seller = process.env.SELLER_EMAIL || "daniel@offstudio.sk";
  const payload = {
    sender: { name: "OFF. Lab", email: process.env.BREVO_SENDER || seller },
    replyTo: { email: seller, name: "OFF. Lab" },
    to: [{ email: to, name: name || undefined }],
    subject, htmlContent: html,
  };
  if (bcc) payload.bcc = [{ email: seller }];
  if (attachments?.length) payload.attachment = attachments;
  const res = await fetch("https://api.brevo.com/v3/smtp/email", {
    method: "POST", headers: { "api-key": key, "content-type": "application/json", accept: "application/json" }, body: JSON.stringify(payload),
  });
  if (!res.ok) { const t = await res.text(); console.error("brevo", res.status, t.slice(0, 300)); return { ok: false, error: `Brevo ${res.status}` }; }
  return { ok: true };
}
