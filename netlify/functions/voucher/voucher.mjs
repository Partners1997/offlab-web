// OFF. Lab – darčekové poukazy.
// POST /api/poukaz            -> vytvorí platbu v Stripe Checkout (iba karta, Apple Pay, Google Pay)
// GET  /api/poukaz?session_id -> po zaplatení vydá kód (Stripe kupón + promo kód) a pošle e-mail
// POST /api/stripe-webhook    -> to isté pri udalosti checkout.session.completed (nepovinné, STRIPE_WEBHOOK_SECRET)
// Kód sa uplatní v pokladni na platobnej stránke Stripe ("Pridať propagačný kód").
import crypto from "node:crypto";
import CATALOG from "../checkout/catalog.mjs";
import { confirmOrder } from "../../lib/orders.mjs";
import { layout, send as sendBrevo } from "../../lib/mail.mjs";

const STRIPE = "https://api.stripe.com/v1";
const MIN = 20, MAX = 5000;          // eur
const VALID_MONTHS = 12;
const ALPH = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";

const json = (status, body) =>
  new Response(JSON.stringify(body), { status, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" } });

function form(obj, prefix = "", out = new URLSearchParams()) {
  for (const [k, v] of Object.entries(obj)) {
    if (v === undefined || v === null || v === "") continue;
    const key = prefix ? `${prefix}[${k}]` : k;
    if (Array.isArray(v)) v.forEach((x, i) => (typeof x === "object" ? form(x, `${key}[${i}]`, out) : out.append(`${key}[${i}]`, String(x))));
    else if (typeof v === "object") form(v, key, out);
    else out.append(key, String(v));
  }
  return out;
}

async function stripe(path, params, method = "POST", idem) {
  const url = method === "GET" && params ? `${STRIPE}${path}?${form(params)}` : `${STRIPE}${path}`;
  const headers = {
    Authorization: `Bearer ${process.env.STRIPE_SECRET_KEY}`,
    "Content-Type": "application/x-www-form-urlencoded",
    "Stripe-Version": "2024-06-20",
  };
  if (idem) headers["Idempotency-Key"] = idem;
  const res = await fetch(url, { method, headers, body: method === "POST" ? form(params || {}) : undefined });
  const data = await res.json();
  if (!res.ok) { const e = new Error(data?.error?.message || `Stripe ${res.status}`); e.stripe = data?.error; throw e; }
  return data;
}

let cachedTax = null;
async function taxRate() {
  if (process.env.STRIPE_TAX_RATE_ID) return process.env.STRIPE_TAX_RATE_ID;
  if (cachedTax) return cachedTax;
  const pct = CATALOG.vat_rate;
  const list = await stripe("/tax_rates", { active: "true", inclusive: "true", limit: 100 }, "GET");
  const f = (list.data || []).find((t) => Number(t.percentage) === pct && t.country === "SK");
  cachedTax = f ? f.id : (await stripe("/tax_rates", { display_name: "DPH", percentage: pct, inclusive: "true", country: "SK", jurisdiction: "SK", description: `DPH ${pct} %` })).id;
  return cachedTax;
}

const clean = (s, n = 200) => (typeof s === "string" ? s.replace(/[\u0000-\u001f]/g, " ").trim().slice(0, n) : "");
const isEmail = (s) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(s);
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const eur = (n) => `${Number(n).toLocaleString("sk-SK")} €`;
const skDate = (d) => `${d.getDate()}. ${d.getMonth() + 1}. ${d.getFullYear()}`;

// Rovnaká platba = vždy rovnaký kód (opakované načítanie stránky nevytvorí druhý poukaz).
function codeFor(sessionId) {
  const h = crypto.createHmac("sha256", process.env.STRIPE_SECRET_KEY).update(sessionId).digest();
  let c = "";
  for (let i = 0; i < 8; i++) c += ALPH[h[i] % ALPH.length];
  return `OFFLAB${c}`;
}

function validate(b) {
  const errors = [];
  const amount = Number.parseInt(b?.amount, 10);
  if (!Number.isInteger(amount) || amount < MIN || amount > MAX) errors.push(`Hodnota poukazu musí byť od ${MIN} do ${MAX} € v celých eurách.`);
  const buyer = { name: clean(b?.name, 120), email: clean(b?.email, 160), phone: clean(b?.phone, 40) };
  if (!buyer.name) errors.push("Vyplň meno.");
  if (!isEmail(buyer.email)) errors.push("Vyplň platný e-mail.");
  if (!buyer.phone) errors.push("Vyplň telefón.");
  if (b?.consent !== true) errors.push("Potvrď obchodné podmienky.");
  return { errors, amount, buyer, recipient: clean(b?.recipient, 60), message: clean(b?.message, 200) };
}

async function sendMail(v, site) {
  const card = `<tr><td style="padding:28px 32px 0 32px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#111;border-radius:14px"><tr><td style="padding:28px;font-family:Arial,Helvetica,sans-serif;color:#fff">
<div style="font-size:11px;letter-spacing:2px;color:#C9B39E;font-weight:bold">DARČEKOVÝ POUKAZ</div>
<div style="font-size:48px;font-weight:bold;line-height:1.1;margin:10px 0 6px">${esc(eur(v.amount))}</div>
${v.recipient ? `<div style="font-size:15px">Pre: <b>${esc(v.recipient)}</b></div>` : ""}
${v.message ? `<div style="font-size:14px;color:#CFCFCF;margin-top:6px">„${esc(v.message)}“</div>` : ""}
<div style="border-top:1px solid #333;margin-top:18px;padding-top:14px;font-size:12px;color:#AAA">Kód</div>
<div style="font-size:24px;font-weight:bold;letter-spacing:2px">${esc(v.code)}</div>
<div style="font-size:12px;color:#AAA;margin-top:8px">Platí do ${esc(v.until)}</div></td></tr></table></td></tr>
<tr><td style="padding:20px 32px 0 32px"><table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr><td style="border-radius:999px;background:#000"><a href="${esc(v.printUrl)}" style="display:inline-block;padding:13px 24px;font-family:Arial,Helvetica,sans-serif;font-size:15px;font-weight:bold;color:#fff;text-decoration:none">Otvoriť poukaz na tlač</a></td></tr></table></td></tr>
<tr><td style="padding:24px 32px 0 32px;font-family:Arial,Helvetica,sans-serif;font-size:14px;line-height:1.6;color:#333"><b>Ako ho použiť:</b> na ${esc(site.replace(/^https?:\/\//, ""))} vlož produkty do košíka, prejdi do pokladne a na platobnej stránke klikni na „Pridať propagačný kód“. Tam zadaj kód. Poukaz je jednorazový, ak je nákup lacnejší, zvyšok prepadá.</td></tr>`;
  const first = (v.buyer || "").split(" ")[0];
  const html = layout({ site, preheader: `Kód poukazu na ${eur(v.amount)} a poukaz na tlač.`, title: `Ďakujeme${first ? ", " + esc(first) : ""}<span style="color:#9C7759">.</span>`, intro: "Darčekový poukaz OFF. Lab je zaplatený. Tu je kód a poukaz na tlač, ktorý môžeš darovať osobne alebo preposlať.", body: card });
  const r = await sendBrevo({ to: v.email, name: v.buyer, subject: `Tvoj darčekový poukaz OFF. Lab na ${eur(v.amount)}`, html });
  return r.ok;
}

// Vydá poukaz k zaplatenej platbe. Bezpečné volať opakovane.
async function issue(sessionId, site) {
  const s = await stripe(`/checkout/sessions/${encodeURIComponent(sessionId)}`, { "expand[]": "payment_intent" }, "GET");
  if (s.metadata?.typ !== "poukaz") return { status: "not_found" };
  if (s.payment_status !== "paid") return { status: "pending" };
  const pi = s.payment_intent;
  const m = s.metadata;
  const amount = Number(m.hodnota);
  const code = codeFor(s.id);
  const created = new Date(s.created * 1000);
  const until = new Date(created); until.setMonth(until.getMonth() + VALID_MONTHS);
  const redeemBy = Math.floor(until.getTime() / 1000);

  if (!pi.metadata?.poukaz_kod) {
    const coupon = await stripe("/coupons", {
      amount_off: amount * 100, currency: "eur", duration: "once", max_redemptions: 1, redeem_by: redeemBy,
      name: `Darčekový poukaz ${amount} €`.slice(0, 40), metadata: { session: s.id, objednavka: m.objednavka },
    }, "POST", `coupon-${s.id}`);
    await stripe("/promotion_codes", {
      coupon: coupon.id, code, max_redemptions: 1, expires_at: redeemBy, metadata: { session: s.id, objednavka: m.objednavka },
    }, "POST", `promo-${s.id}`);
    await stripe(`/payment_intents/${pi.id}`, { metadata: { poukaz_kod: code, poukaz_platnost: until.toISOString().slice(0, 10) } });
  }
  const q = new URLSearchParams({ k: code, h: String(amount), d: until.toISOString().slice(0, 10) });
  if (m.pre) q.set("pre", m.pre);
  if (m.venovanie) q.set("v", m.venovanie);
  const printUrl = `${site}/poukaz.html?${q}`;
  const out = { status: "paid", code, amount, until: skDate(until), recipient: m.pre || "", message: m.venovanie || "", printUrl, order: m.objednavka, mailed: !!pi.metadata?.poukaz_mail };
  if (!pi.metadata?.poukaz_mail) {
    const ok = await sendMail({ ...out, buyer: s.customer_details?.name || m.kupujuci || "", email: s.customer_details?.email || s.customer_email }, site).catch((e) => (console.error("mail", e.message), false));
    if (ok) { await stripe(`/payment_intents/${pi.id}`, { metadata: { poukaz_mail: "1" } }); out.mailed = true; }
  }
  return out;
}

function verifyWebhook(raw, header, secret) {
  const parts = Object.fromEntries(String(header || "").split(",").map((p) => p.split("=")));
  if (!parts.t || !parts.v1) return false;
  if (Math.abs(Date.now() / 1000 - Number(parts.t)) > 600) return false;
  const exp = crypto.createHmac("sha256", secret).update(`${parts.t}.${raw}`).digest("hex");
  const a = Buffer.from(exp), b = Buffer.from(parts.v1);
  return a.length === b.length && crypto.timingSafeEqual(a, b);
}

function orderNumber() {
  const d = new Date();
  const ymd = `${String(d.getUTCFullYear()).slice(2)}${String(d.getUTCMonth() + 1).padStart(2, "0")}${String(d.getUTCDate()).padStart(2, "0")}`;
  return `PK-${ymd}-${Math.random().toString(36).slice(2, 6).toUpperCase()}`;
}

export default async (req) => {
  const url = new URL(req.url);
  const site = (process.env.URL || url.origin).replace(/\/$/, "");
  if (!process.env.STRIPE_SECRET_KEY) return json(503, { error: "Platby zatiaľ nie sú zapnuté. Zavolaj nám a poukaz vybavíme." });

  // webhook
  if (url.pathname === "/api/stripe-webhook") {
    const secret = process.env.STRIPE_WEBHOOK_SECRET;
    if (!secret) return json(404, { error: "off" });
    const raw = await req.text();
    if (!verifyWebhook(raw, req.headers.get("stripe-signature"), secret)) return json(400, { error: "bad signature" });
    const ev = JSON.parse(raw);
    const obj = ev.data?.object || {};
    if (["checkout.session.completed", "checkout.session.async_payment_succeeded"].includes(ev.type) && obj.metadata?.objednavka) {
      try {
        if (obj.metadata.typ === "poukaz") await issue(obj.id, site);
        else await confirmOrder(obj.id, site);
      } catch (e) { console.error("webhook", e.message); return json(500, { error: "retry" }); }
    }
    return json(200, { received: true });
  }

  // stav / vydanie po zaplatení
  if (req.method === "GET") {
    const sid = url.searchParams.get("session_id") || "";
    if (!/^cs_(test|live)_[A-Za-z0-9]+$/.test(sid)) return json(400, { error: "Neplatná platba." });
    try { return json(200, await issue(sid, site)); }
    catch (e) { console.error("issue", e.message, e.stripe?.code); return json(502, { error: "Poukaz sa nepodarilo načítať. Zavolaj na " + CATALOG.seller.phone + ", vybavíme to." }); }
  }

  if (req.method !== "POST") return json(405, { error: "Method not allowed" });
  let body;
  try { body = await req.json(); } catch { return json(400, { error: "Neplatná požiadavka." }); }
  const v = validate(body);
  if (v.errors.length) return json(400, { error: v.errors[0], errors: v.errors });
  const order = orderNumber();
  try {
    const tax = await taxRate();
    const meta = { typ: "poukaz", objednavka: order, hodnota: String(v.amount), pre: v.recipient, venovanie: v.message, kupujuci: v.buyer.name, telefon: v.buyer.phone };
    const session = await stripe("/checkout/sessions", {
      mode: "payment",
      locale: "sk",
      customer_email: v.buyer.email,
      customer_creation: "always",
      client_reference_id: order,
      payment_method_types: ["card"],
      line_items: [{
        quantity: 1, tax_rates: [tax],
        price_data: { currency: "eur", unit_amount: v.amount * 100, tax_behavior: "inclusive",
          product_data: { name: `Darčekový poukaz OFF. Lab ${v.amount} €`, description: `Jednorazový, platí ${VALID_MONTHS} mesiacov od kúpy na nákup na ${site.replace(/^https?:\/\//, "")}.` } },
      }],
      success_url: `${site}/dakujeme-poukaz.html?session_id={CHECKOUT_SESSION_ID}`,
      cancel_url: `${site}/poukazy.html?zrusene=1&h=${v.amount}`,
      metadata: meta,
      payment_intent_data: { description: `OFF. Lab poukaz ${order}`, metadata: meta },
      custom_text: { submit: { message: `Kód poukazu ti ukážeme hneď po zaplatení a pošleme ho e-mailom. Platia obchodné podmienky na ${site}/obchodne-podmienky.html.` } },
      invoice_creation: { enabled: "true", invoice_data: {
        description: `Darčekový poukaz ${order}`,
        footer: `${CATALOG.seller.company}, ${CATALOG.seller.address}. ${CATALOG.seller.ids}. ${CATALOG.seller.register}. Obchodné podmienky: ${site}/obchodne-podmienky.html.`.slice(0, 5000),
        metadata: { objednavka: order },
      } },
    });
    return json(200, { url: session.url, order });
  } catch (e) {
    console.error("voucher checkout", e.message, e.stripe?.code);
    return json(502, { error: "Platbu sa nepodarilo pripraviť. Skús to znova alebo zavolaj na " + CATALOG.seller.phone + "." });
  }
};

export const config = { path: ["/api/poukaz", "/api/stripe-webhook"] };
