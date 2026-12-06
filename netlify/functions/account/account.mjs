// OFF. Lab – klientska zóna (/ucet). Prihlásenie odkazom z e-mailu, história objednávok zo Stripe,
// uložené údaje do pokladne, súhlas s e-mailami. Premenné: STRIPE_SECRET_KEY, BREVO_API_KEY.
import { stripe } from "../../lib/orders.mjs";
import { layout, send, esc } from "../../lib/mail.mjs";
import * as A from "../../lib/account.mjs";

const json = (status, body, headers = {}) =>
  new Response(JSON.stringify(body), { status, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store", ...headers } });
const clean = (s, n = 160) => (typeof s === "string" ? s.replace(/[\u0000-\u001f]/g, " ").trim().slice(0, n) : "");
const CONSENT_TEXT = "Súhlasím so zasielaním noviniek a ponúk OFF. Lab e-mailom. Súhlas môžem kedykoľvek odvolať v klientskej zóne alebo odkazom v e-maile.";
const SHIP = { install: "Dovoz a inštalácia", pickup: "Osobný odber", "packeta-point": "Packeta výdajné miesto", "packeta-home": "Packeta kuriér" };
const STATES = ["nova", "potvrdena", "odoslana", "dorucena", "zrusena", "vratena"];

function linkMail(url, site, isNew) {
  const btn = `<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="margin:8px 0"><tr><td style="border-radius:999px;background:#000;border:1px solid #000"><a href="${esc(url)}" style="display:inline-block;padding:13px 24px;font-family:Arial,Helvetica,sans-serif;font-size:15px;font-weight:bold;color:#fff;text-decoration:none;border-radius:999px">${isNew ? "Dokončiť registráciu" : "Prihlásiť sa"}</a></td></tr></table>`;
  return layout({
    preheader: "Odkaz platí 30 minút.",
    title: isNew ? "Dokonči registráciu" : "Prihlásenie do účtu",
    intro: `Klikni na tlačidlo a si v klientskej zóne OFF. Lab. Odkaz platí 30 minút.`,
    body: `<tr><td style="padding:20px 32px 0 32px">${btn}<div style="font-family:Arial,Helvetica,sans-serif;font-size:13px;line-height:1.6;color:#6B6B6B;margin-top:10px">Ak si o odkaz nežiadal, e-mail ignoruj. Bez kliknutia sa nič nestane.</div></td></tr>`,
    site,
  });
}

// Uvítací e-mail po dokončení registrácie. Posiela sa raz, pri vzniku účtu.
function welcomeMail(site, name, discount) {
  const F = "font-family:Arial,Helvetica,sans-serif";
  const first = (name || "").trim().split(/\s+/)[0];
  const btn = (href, label) => `<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="margin:8px 0"><tr><td style="border-radius:999px;background:#000;border:1px solid #000"><a href="${esc(href)}" style="display:inline-block;padding:13px 24px;${F};font-size:15px;font-weight:bold;color:#fff;text-decoration:none;border-radius:999px">${label}</a></td></tr></table>`;
  const head = (t) => `<div style="${F};font-size:11px;letter-spacing:2px;text-transform:uppercase;color:#9C7759;font-weight:bold;margin-bottom:10px">${t}</div>`;
  const line = (href, t, d) => `<tr><td style="padding:12px 0;border-bottom:1px solid #ECE7E2;${F};font-size:14px;line-height:1.5;color:#333"><a href="${esc(site + href)}" style="color:#000;font-weight:bold;text-decoration:none">${t}</a><br>${d}</td><td align="right" valign="middle" style="padding:12px 0 12px 12px;border-bottom:1px solid #ECE7E2;${F};font-size:14px;white-space:nowrap"><a href="${esc(site + href)}" style="color:#000">Pozrieť</a></td></tr>`;
  const offer = discount
    ? `<tr><td style="padding:24px 32px 0 32px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#8A5A40;border-radius:12px"><tr><td style="padding:22px 24px;${F};color:#fff"><div style="font-size:20px;font-weight:bold;line-height:1.25">5 % na prvú objednávku</div><div style="font-size:14px;line-height:1.6;margin-top:6px;color:#F3E9E2">Kód netreba. Prihlás sa do účtu, vlož produkt do košíka a v pokladni sa zľava odpočíta sama. Platí na všetko vrátane vaní a panelov, okrem darčekových poukazov.</div></td></tr></table></td></tr>`
    : "";
  const body = `${offer}
<tr><td style="padding:20px 32px 0 32px">${btn(site + "/produkty.html", discount ? "Vybrať produkt" : "Pozrieť produkty")}</td></tr>
<tr><td style="padding:28px 32px 0 32px">${head("Čím začať")}<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
${line("/frostbox.html", "frostbox.", "Ľadové vane s chladením do 3 °C. Voda je studená vždy, keď prídeš.")}
${line("/ruby.html", "ruby.", "Red light panely od malého na tvár po celotelový.")}
${line("/tempo.html", "tempo.", "Kompresné nohavice a masážne pištole na nohy po tréningu.")}
${line("/co-je-pre-mna.html", "Nevieš, čo si vybrať?", "Krátky sprievodca podľa toho, čo od regenerácie chceš.")}
</table></td></tr>
<tr><td style="padding:28px 32px 0 32px">${head("V účte nájdeš")}<div style="${F};font-size:14px;line-height:1.7;color:#333">Stav objednávky a sledovanie zásielky, faktúry na stiahnutie, záruku ku každému produktu a údaje do pokladne vyplnené za teba. Prihlásiš sa cez <a href="${esc(site)}/ucet.html" style="color:#000">offlab.sk/ucet</a> odkazom z e-mailu, heslo si pamätať nemusíš.</div></td></tr>
<tr><td style="padding:28px 32px 0 32px">${head("Najprv to vyskúšaj")}<div style="${F};font-size:14px;line-height:1.7;color:#333">Vaňu, saunu aj red light si vieš vyskúšať v OFF. Studio v Banskej Bystrici skôr, než si niečo kúpiš domov.</div></td></tr>`;
  const note = discount ? `Novinky a ponuky ti posielame, lebo ich máš v účte zapnuté. Súhlas zrušíš kedykoľvek v <a href="${esc(site)}/ucet.html" style="color:#7A7A7A">účte</a>.<br><br>` : "";
  return {
    subject: discount ? "Tvojich 5 % na prvú objednávku je pripravených" : "Tvoj účet v OFF. Lab je hotový",
    html: layout({
      site, footerNote: note,
      preheader: discount ? "Kód netreba, zľava sa odpočíta v pokladni." : "Objednávky, faktúry a záruka na jednom mieste.",
      title: `Vitaj${first ? ", " + esc(first) : ""}<span style="color:#9C7759">.</span>`,
      intro: discount ? "Účet máš hotový a zľava je na ňom pripísaná." : "Účet máš hotový. Objednávky, faktúry aj záruku odteraz nájdeš na jednom mieste.",
      body,
    }),
  };
}

function payState(s) {
  const pi = s.payment_intent, ch = pi && typeof pi === "object" ? pi.latest_charge : null;
  if (ch && typeof ch === "object" && ch.refunded) return "vratena";
  if (s.payment_status === "paid" || s.payment_status === "no_payment_required") return "zaplatena";
  return "caka_na_prevod";
}
function mapOrder(s) {
  const pi = typeof s.payment_intent === "object" ? s.payment_intent : null;
  const pm = pi?.metadata || {}, m = s.metadata || {};
  const inv = typeof s.invoice === "object" ? s.invoice : null;
  const voucher = m.typ === "poukaz";
  const pay = payState(s);
  let state = pm.stav && STATES.includes(pm.stav) ? pm.stav : "nova";
  if (pay === "vratena") state = "vratena";
  const from = state === "dorucena" && pm.stav_zmena ? new Date(pm.stav_zmena) : new Date(s.created * 1000);
  const warranty = new Date(from); warranty.setFullYear(warranty.getFullYear() + 2);
  return {
    order: m.objednavka, type: voucher ? "poukaz" : "objednavka", created: s.created,
    total: s.amount_total, discount: s.total_details?.amount_discount || 0, pay, state,
    items: voucher ? `Darčekový poukaz ${m.hodnota || ""} €` : m.polozky || "",
    ship: m.doprava || "", shipLabel: SHIP[m.doprava] || "", packeta: m.packeta_miesto || "", tracking: pm.sledovanie || "",
    invoicePdf: inv?.invoice_pdf || "", invoiceUrl: inv?.hosted_invoice_url || "",
    warranty: voucher || state === "zrusena" || state === "vratena" ? "" : warranty.toISOString().slice(0, 10), warrantyFromDelivery: state === "dorucena",
    voucher: voucher ? { amount: Number(m.hodnota) || 0, code: pm.poukaz_kod || "", until: pm.poukaz_platnost || "", recipient: m.pre || "" } : null,
  };
}

export default async (req) => {
  const url = new URL(req.url);
  const path = url.pathname.replace(/\/$/, "");
  if (!process.env.STRIPE_SECRET_KEY) return json(503, { error: "Klientska zóna zatiaľ nie je zapnutá." });
  const site = (process.env.URL || url.origin).replace(/\/$/, "");
  let body = {};
  if (req.method === "POST") { try { body = await req.json(); } catch {} }

  try {
    // 1) žiadosť o prihlasovací odkaz (registrácia aj prihlásenie)
    if (path === "/api/ucet/odkaz" && req.method === "POST") {
      if (body.web) return json(200, { ok: true }); // pasca na roboty
      const email = A.normEmail(body.email);
      if (!A.isEmail(email)) return json(400, { error: "Vyplň platný e-mail." });
      const acct = await A.findAccount(email);
      const last = Number(acct?.metadata?.odkaz_cas || 0);
      if (acct && Date.now() / 1000 - last < 60) return json(200, { ok: true });
      const t = A.linkToken({ email, name: clean(body.name, 120), consent: body.consent === true });
      const mail = await send({ to: email, subject: acct ? "Prihlásenie do OFF. Lab" : "Dokonči registráciu v OFF. Lab", html: linkMail(`${site}/ucet.html?t=${encodeURIComponent(t)}`, site, !acct), bcc: false });
      if (!mail.ok) return json(502, { error: "E-mail sa nepodarilo odoslať. Skús to o chvíľu znova." });
      if (acct) await A.updateAccount(acct.id, { metadata: { odkaz_cas: String(Math.floor(Date.now() / 1000)) } }).catch(() => {});
      return json(200, { ok: true });
    }

    // 2) overenie odkazu: založí účet, zapíše súhlas, prihlási
    if (path === "/api/ucet/overit" && req.method === "POST") {
      const o = A.readLink(body.t);
      if (!o) return json(400, { error: "Odkaz už neplatí. Požiadaj o nový." });
      let acct = await A.findAccount(o.e);
      const isNew = !acct;
      if (!acct) acct = await A.createAccount(o.e, o.n);
      if (o.c && acct.metadata?.marketing !== "1") {
        await A.updateAccount(acct.id, { metadata: { marketing: "1", marketing_cas: new Date().toISOString(), marketing_text: CONSENT_TEXT.slice(0, 480) } });
        await A.setNewsletter(o.e, acct.name || o.n, true);
      }
      if (isNew) {
        try { await send({ to: o.e, name: acct.name || o.n || undefined, ...welcomeMail(site, acct.name || o.n, !!o.c), bcc: false }); } catch (e) { console.error("welcome mail", e); }
      }
      return json(200, { ok: true, isNew }, { "set-cookie": A.sessionCookie(o.e) });
    }

    if (path === "/api/ucet/odhlasit") return json(200, { ok: true }, { "set-cookie": A.clearCookie() });

    const email = A.sessionEmail(req);
    if (!email) return json(401, { error: "Prihlás sa." });
    let acct = await A.findAccount(email);
    if (!acct) return json(401, { error: "Prihlás sa." }, { "set-cookie": A.clearCookie() });

    // 3) dáta účtu; ?lite=1 pre pokladňu (bez histórie)
    if (path === "/api/ucet/ja" && req.method === "GET") {
      const lite = url.searchParams.get("lite") === "1";
      if (acct.metadata?.marketing === "1" && (await A.newsletterActive(email)) === false)
        acct = await A.updateAccount(acct.id, { metadata: { marketing: "0", marketing_zrusene: new Date().toISOString() } });
      const sessions = await A.sessionsByEmail(email, lite ? [] : ["data.payment_intent", "data.payment_intent.latest_charge", "data.invoice"]);
      const base = { email, profile: A.profileOf(acct), marketing: acct.metadata?.marketing === "1", registered: acct.metadata?.registracia || "", welcome: await A.welcomeEligible(acct, sessions), welcomePct: A.WELCOME_PCT, hadOrder: sessions.some((s) => s.metadata?.typ !== "poukaz") };
      if (lite) return json(200, base);
      return json(200, { ...base, orders: sessions.map(mapOrder).sort((a, b) => b.created - a.created), consentText: CONSENT_TEXT });
    }

    // 4) uložené údaje do pokladne
    if (path === "/api/ucet/udaje" && req.method === "POST") {
      const p = body || {};
      acct = await A.updateAccount(acct.id, {
        name: clean(p.name, 120), phone: clean(p.phone, 40),
        address: { line1: clean(p.street), city: clean(p.city, 80), postal_code: clean(p.zip, 12), country: "SK" },
        metadata: { firma: clean(p.company, 120), ico: clean(p.ico, 20), dic: clean(p.dic, 20), icdph: clean(p.icdph, 20) },
      });
      return json(200, { ok: true, profile: A.profileOf(acct) });
    }

    // 5) súhlas s e-mailami: zapnúť / zrušiť
    if (path === "/api/ucet/novinky" && req.method === "POST") {
      const on = body.on === true;
      const r = await A.setNewsletter(email, acct.name, on);
      if (!r.ok) return json(502, { error: "Nastavenie sa nepodarilo uložiť. Skús to znova." });
      await A.updateAccount(acct.id, { metadata: on ? { marketing: "1", marketing_cas: new Date().toISOString(), marketing_text: CONSENT_TEXT.slice(0, 480) } : { marketing: "0", marketing_zrusene: new Date().toISOString() } });
      return json(200, { ok: true, marketing: on });
    }

    // 6) zmazanie účtu (objednávky a faktúry ostávajú, to ukladá zákon)
    if (path === "/api/ucet/zmazat" && req.method === "POST") {
      await A.setNewsletter(email, "", false);
      await stripe(`/customers/${acct.id}`, undefined, "DELETE");
      return json(200, { ok: true }, { "set-cookie": A.clearCookie() });
    }
    return json(404, { error: "Nenájdené." });
  } catch (e) {
    console.error("ucet", e.message, e.stripe?.code);
    return json(502, { error: "Niečo sa pokazilo. Skús to o chvíľu znova." });
  }
};

export const config = { path: ["/api/ucet/odkaz", "/api/ucet/overit", "/api/ucet/odhlasit", "/api/ucet/ja", "/api/ucet/udaje", "/api/ucet/novinky", "/api/ucet/zmazat"],
  // najviac 20 volaní za minútu z jednej IP adresy, aby sa cez registráciu nedali rozposielať e-maily vo veľkom
  rateLimit: { windowLimit: 20, windowSize: 60, aggregateBy: ["ip", "domain"] } };
