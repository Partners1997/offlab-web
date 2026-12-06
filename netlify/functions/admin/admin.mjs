// OFF. Lab – admin objednávok. Dáta berie zo Stripe, stav vybavenia ukladá do metadát platby (PaymentIntent).
// Premenné v Netlify: ADMIN_PASSWORD (heslo do adminu), STRIPE_SECRET_KEY,
// POSTHOG_API_KEY (Personal API key iba na čítanie, scope query:read) pre prehľad návštevnosti.
import crypto from "node:crypto";
import { statusEmail, confirmOrder } from "../../lib/orders.mjs";

const STRIPE = "https://api.stripe.com/v1";
const COOKIE = "ol_admin";
const DAYS = 30;
const STATES = ["nova", "potvrdena", "odoslana", "dorucena", "zrusena", "vratena"];

const json = (status, body, headers = {}) =>
  new Response(JSON.stringify(body), { status, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store", ...headers } });

function form(obj, prefix = "", out = new URLSearchParams()) {
  for (const [k, v] of Object.entries(obj)) {
    if (v === undefined || v === null) continue;
    const key = prefix ? `${prefix}[${k}]` : k;
    if (Array.isArray(v)) v.forEach((x) => out.append(`${key}[]`, String(x)));
    else if (typeof v === "object") form(v, key, out);
    else out.append(key, String(v));
  }
  return out;
}

async function stripe(path, params, method = "GET") {
  const url = method === "GET" && params ? `${STRIPE}${path}?${form(params)}` : `${STRIPE}${path}`;
  const res = await fetch(url, {
    method,
    headers: { Authorization: `Bearer ${process.env.STRIPE_SECRET_KEY}`, "Content-Type": "application/x-www-form-urlencoded", "Stripe-Version": "2024-06-20" },
    body: method === "POST" ? form(params || {}) : undefined,
  });
  const data = await res.json();
  if (!res.ok) { const e = new Error(data?.error?.message || `Stripe ${res.status}`); e.stripe = data?.error; throw e; }
  return data;
}

// ---- prihlásenie
const secret = () => crypto.createHash("sha256").update(`${process.env.ADMIN_PASSWORD}|${process.env.STRIPE_SECRET_KEY}|offlab-admin`).digest();
const sign = (exp) => crypto.createHmac("sha256", secret()).update(String(exp)).digest("hex");
function safeEq(a, b) { const x = Buffer.from(String(a)), y = Buffer.from(String(b)); return x.length === y.length && crypto.timingSafeEqual(x, y); }
function authed(req) {
  const c = (req.headers.get("cookie") || "").split(/;\s*/).find((s) => s.startsWith(COOKIE + "="));
  if (!c) return false;
  const [exp, sig] = decodeURIComponent(c.slice(COOKIE.length + 1)).split(".");
  return Number(exp) > Date.now() / 1000 && sig && safeEq(sig, sign(exp));
}
function cookie(value, maxAge) {
  return `${COOKIE}=${encodeURIComponent(value)}; Path=/api/admin; HttpOnly; Secure; SameSite=Strict; Max-Age=${maxAge}`;
}

// ---- dáta
const SHIP = { install: "Dovoz a inštalácia", pickup: "Osobný odber", "packeta-point": "Packeta výdajné miesto", "packeta-home": "Packeta kuriér" };

function payState(s) {
  const pi = s.payment_intent;
  const ch = pi && typeof pi === "object" ? pi.latest_charge : null;
  if (ch && typeof ch === "object" && ch.refunded) return "vratena";
  if (ch && typeof ch === "object" && ch.amount_refunded > 0) return "ciastocne_vratena";
  if (s.payment_status === "paid" || s.payment_status === "no_payment_required") return "zaplatena";
  if (s.status === "complete") return "caka_na_prevod";
  return "nedokoncena";
}

function mapOrder(s) {
  const pi = typeof s.payment_intent === "object" ? s.payment_intent : null;
  const pm = pi?.metadata || {};
  const m = s.metadata || {};
  const cd = s.customer_details || {};
  const inv = typeof s.invoice === "object" ? s.invoice : null;
  const items = (s.line_items?.data || []).map((l) => ({ name: l.description, qty: l.quantity, total: l.amount_total }));
  const voucher = m.typ === "poukaz";
  let state = pm.stav && STATES.includes(pm.stav) ? pm.stav : "nova";
  const pay = payState(s);
  if (pay === "vratena") state = "vratena";
  return {
    id: s.id,
    pi: pi?.id || null,
    order: m.objednavka || s.client_reference_id || s.id.slice(-8),
    type: voucher ? "poukaz" : "objednavka",
    created: s.created,
    total: s.amount_total,
    discount: s.total_details?.amount_discount || 0,
    currency: s.currency,
    pay,
    method: s.payment_method_types?.includes("customer_balance") ? "prevod" : "karta",
    state,
    stateChanged: pm.stav_zmena || "",
    tracking: pm.sledovanie || "",
    note: pm.interna_poznamka || "",
    mailed: { potvrdenie: pm.mail_potvrdenie || "", prevod: pm.mail_prevod || "", potvrdena: pm.mail_potvrdena || "", odoslana: pm.mail_odoslana || "", dorucena: pm.mail_dorucena || "", zrusena: pm.mail_zrusena || "", vratena: pm.mail_vratena || "" },
    ship: m.doprava || "",
    shipLabel: SHIP[m.doprava] || (voucher ? "E-mail" : ""),
    packeta: m.packeta_miesto || "",
    packetaId: m.packeta_id || "",
    customerNote: m.poznamka || "",
    customer: {
      name: cd.name || m.kupujuci || "", email: cd.email || s.customer_email || "", phone: cd.phone || m.telefon || "",
      address: cd.address ? [cd.address.line1, cd.address.line2, `${cd.address.postal_code || ""} ${cd.address.city || ""}`.trim()].filter(Boolean).join(", ") : "",
      company: m.firma || "",
    },
    itemsText: m.polozky || "",
    invoiceFields: (inv?.custom_fields || []).map((f) => `${f.name}: ${f.value}`),
    invoiceUrl: inv?.hosted_invoice_url || "",
    invoicePdf: inv?.invoice_pdf || "",
    items,
    voucher: voucher ? { amount: Number(m.hodnota) || 0, code: pm.poukaz_kod || "", until: pm.poukaz_platnost || "", recipient: m.pre || "", mailed: pm.poukaz_mail === "1" } : null,
    live: s.livemode,
  };
}

async function listSessions(days) {
  const since = Math.floor(Date.now() / 1000) - days * 86400;
  const out = [];
  let after;
  for (let page = 0; page < 5; page++) {
    const params = { limit: 100, "created[gte]": since, expand: ["data.line_items", "data.payment_intent", "data.payment_intent.latest_charge", "data.invoice"] };
    if (after) params.starting_after = after;
    const r = await stripe("/checkout/sessions", params);
    out.push(...r.data);
    if (!r.has_more) break;
    after = r.data[r.data.length - 1].id;
  }
  return out;
}

async function voucherUsage() {
  const r = await stripe("/promotion_codes", { limit: 100 });
  const map = {};
  for (const p of r.data || []) map[p.code] = { used: p.times_redeemed > 0, active: p.active };
  return map;
}

// ---- návštevnosť z PostHog (projekt OFF., filtrované na doménu e-shopu)
const PH_HOST = "https://eu.posthog.com";
const PH_PROJECT = 298247;
const SHOP_HOST = "offlab.sk";

async function hogql(query) {
  const res = await fetch(`${PH_HOST}/api/projects/${PH_PROJECT}/query/`, {
    method: "POST",
    headers: { Authorization: `Bearer ${process.env.POSTHOG_API_KEY}`, "Content-Type": "application/json" },
    body: JSON.stringify({ query: { kind: "HogQLQuery", query }, name: "offlab-admin" }),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data?.detail || `PostHog ${res.status}`);
  return data.results || [];
}

const CHANNEL = `multiIf(
  lower(coalesce(properties.utm_source, '')) IN ('ig', 'instagram') OR coalesce(properties.$referring_domain, '') LIKE '%instagram%', 'Instagram',
  lower(coalesce(properties.utm_source, '')) IN ('fb', 'facebook') OR coalesce(properties.$referring_domain, '') LIKE '%facebook%', 'Facebook',
  coalesce(properties.$referring_domain, '') LIKE '%google%', 'Google',
  coalesce(properties.$referring_domain, '') LIKE '%offstudio%', 'offstudio.sk',
  coalesce(properties.$referring_domain, '$direct') IN ('$direct', ''), 'Priamo',
  'Iné weby')`;

async function traffic(days) {
  const w = `properties.$host = '${SHOP_HOST}' AND timestamp >= now() - INTERVAL ${days} DAY`;
  const [tot, daily, ch, pages, ev] = await Promise.all([
    hogql(`SELECT uniq(distinct_id), count(), uniq(properties.$session_id) FROM events WHERE event = '$pageview' AND ${w}`),
    hogql(`SELECT toDate(timestamp) AS d, uniq(distinct_id) FROM events WHERE event = '$pageview' AND ${w} GROUP BY d ORDER BY d`),
    hogql(`SELECT ${CHANNEL} AS c, uniq(properties.$session_id) AS n FROM events WHERE event = '$pageview' AND ${w} GROUP BY c ORDER BY n DESC LIMIT 8`),
    hogql(`SELECT properties.$pathname AS p, count() AS n, uniq(distinct_id) AS u FROM events WHERE event = '$pageview' AND ${w} GROUP BY p ORDER BY n DESC LIMIT 12`),
    hogql(`SELECT event, count(), uniq(properties.$session_id) FROM events WHERE event IN ('offlab_add_to_cart', 'offlab_checkout_started', 'offlab_order_completed', 'offlab_inquiry_sent', 'offlab_voucher_checkout_started') AND timestamp >= now() - INTERVAL ${days} DAY GROUP BY event`),
  ]);
  const [v = 0, pv = 0, se = 0] = tot[0] || [];
  const events = {};
  for (const [name, n, sessions] of ev) events[name.replace("offlab_", "")] = { n, sessions };
  return {
    days, visitors: v, pageviews: pv, sessions: se,
    daily: daily.map(([d, n]) => ({ d, n })),
    channels: ch.map(([c, n]) => ({ c, n })),
    pages: pages.map(([p, n, u]) => ({ p: p || "/", n, u })),
    events,
  };
}

export default async (req) => {
  const url = new URL(req.url);
  const path = url.pathname.replace(/\/$/, "");
  if (!process.env.ADMIN_PASSWORD) return json(503, { error: "Admin nie je zapnutý. V Netlify chýba premenná ADMIN_PASSWORD." });
  if (!process.env.STRIPE_SECRET_KEY) return json(503, { error: "V Netlify chýba STRIPE_SECRET_KEY." });

  if (path === "/api/admin/login" && req.method === "POST") {
    let b = {};
    try { b = await req.json(); } catch {}
    const ok = typeof b.password === "string" && safeEq(crypto.createHash("sha256").update(b.password).digest("hex"), crypto.createHash("sha256").update(process.env.ADMIN_PASSWORD).digest("hex"));
    if (!ok) { await new Promise((r) => setTimeout(r, 1200)); return json(401, { error: "Nesprávne heslo." }); }
    const exp = Math.floor(Date.now() / 1000) + 30 * 86400;
    return json(200, { ok: true }, { "set-cookie": cookie(`${exp}.${sign(exp)}`, 30 * 86400) });
  }
  if (path === "/api/admin/logout") return json(200, { ok: true }, { "set-cookie": cookie("", 0) });
  if (!authed(req)) return json(401, { error: "Prihlás sa." });

  try {
    if (path === "/api/admin/data" && req.method === "GET") {
      const days = Math.min(Math.max(Number.parseInt(url.searchParams.get("dni"), 10) || DAYS, 1), 365);
      const [sessions, usage] = await Promise.all([listSessions(days), voucherUsage().catch(() => ({}))]);
      const ours = sessions.filter((s) => s.metadata?.objednavka);
      const orders = ours.filter((s) => s.status === "complete").map(mapOrder);
      for (const o of orders) if (o.voucher?.code && usage[o.voucher.code]) o.voucher.used = usage[o.voucher.code].used;
      const abandoned = ours.filter((s) => s.status === "expired").length;
      return json(200, { days, orders, abandoned, live: sessions[0]?.livemode ?? null, now: Math.floor(Date.now() / 1000) });
    }
    if (path === "/api/admin/traffic" && req.method === "GET") {
      if (!process.env.POSTHOG_API_KEY) return json(503, { error: "V Netlify chýba premenná POSTHOG_API_KEY (Personal API key z PostHogu, iba na čítanie)." });
      const days = Math.min(Math.max(Number.parseInt(url.searchParams.get("dni"), 10) || DAYS, 1), 365);
      try { return json(200, await traffic(days)); }
      catch (e) { console.error("traffic", e.message); return json(502, { error: "PostHog neodpovedá: " + e.message }); }
    }
    if (path === "/api/admin/order" && req.method === "POST") {
      const b = await req.json();
      if (!/^pi_[A-Za-z0-9]+$/.test(b?.pi || "")) return json(400, { error: "Chýba platba." });
      const md = {};
      if (b.stav !== undefined) {
        if (!STATES.includes(b.stav)) return json(400, { error: "Neplatný stav." });
        md.stav = b.stav;
        md.stav_zmena = new Date().toISOString();
      }
      if (typeof b.sledovanie === "string") md.sledovanie = b.sledovanie.trim().slice(0, 200);
      if (typeof b.poznamka === "string") md.interna_poznamka = b.poznamka.trim().slice(0, 480);
      const pi = await stripe(`/payment_intents/${b.pi}`, { metadata: md }, "POST");
      let mail = null;
      if (b.mail && b.stav && b.stav !== "nova") {
        const site = (process.env.URL || url.origin).replace(/\/$/, "");
        mail = await statusEmail(b.pi, b.stav, md.sledovanie ?? pi.metadata.sledovanie ?? "", site).catch((e) => ({ ok: false, error: e.message }));
        if (mail.ok) await stripe(`/payment_intents/${b.pi}`, { metadata: { [`mail_${b.stav}`]: new Date().toISOString() } }, "POST");
      }
      return json(200, { ok: true, mail, stav: pi.metadata.stav || "nova", stav_zmena: pi.metadata.stav_zmena || "", sledovanie: pi.metadata.sledovanie || "", poznamka: pi.metadata.interna_poznamka || "" });
    }
    if (path === "/api/admin/confirm" && req.method === "POST") {
      const b = await req.json();
      if (!/^cs_(test|live)_[A-Za-z0-9]+$/.test(b?.id || "")) return json(400, { error: "Chýba objednávka." });
      const site = (process.env.URL || url.origin).replace(/\/$/, "");
      if (b.force) {
        const s = await stripe(`/checkout/sessions/${b.id}`);
        if (s.payment_intent) await stripe(`/payment_intents/${s.payment_intent}`, { metadata: { mail_potvrdenie: "", mail_prevod: "" } }, "POST");
      }
      return json(200, await confirmOrder(b.id, site));
    }
    return json(404, { error: "Nenájdené." });
  } catch (e) {
    console.error("admin", e.message, e.stripe?.code);
    return json(502, { error: "Stripe neodpovedá: " + e.message });
  }
};

export const config = { path: ["/api/admin/login", "/api/admin/logout", "/api/admin/data", "/api/admin/traffic", "/api/admin/order", "/api/admin/confirm"] };
