// OFF. Lab – vytvorenie platby v Stripe Checkout.
// Ceny berie výhradne zo súboru catalog.mjs (generuje ho src/build.py),
// nikdy nie z prehliadača. Kľúč: premenná prostredia STRIPE_SECRET_KEY v Netlify.
import CATALOG from "./catalog.mjs";
import * as A from "../../lib/account.mjs";

const STRIPE = "https://api.stripe.com/v1";
const MAX_QTY = 10;
let cachedTaxRate = null;

const json = (status, body) =>
  new Response(JSON.stringify(body), { status, headers: { "content-type": "application/json; charset=utf-8" } });

function form(obj, prefix = "", out = new URLSearchParams()) {
  for (const [k, v] of Object.entries(obj)) {
    if (v === undefined || v === null || v === "") continue;
    const key = prefix ? `${prefix}[${k}]` : k;
    if (typeof v === "object") form(v, key, out);
    else out.append(key, String(v));
  }
  return out;
}

async function stripe(path, params, method = "POST") {
  const key = process.env.STRIPE_SECRET_KEY;
  const url = method === "GET" && params ? `${STRIPE}${path}?${form(params)}` : `${STRIPE}${path}`;
  const res = await fetch(url, {
    method,
    headers: {
      Authorization: `Bearer ${key}`,
      "Content-Type": "application/x-www-form-urlencoded",
      "Stripe-Version": "2024-06-20",
    },
    body: method === "POST" ? form(params || {}) : undefined,
  });
  const data = await res.json();
  if (!res.ok) {
    const e = new Error(data?.error?.message || `Stripe ${res.status}`);
    e.stripe = data?.error;
    throw e;
  }
  return data;
}

async function taxRate() {
  if (process.env.STRIPE_TAX_RATE_ID) return process.env.STRIPE_TAX_RATE_ID;
  if (cachedTaxRate) return cachedTaxRate;
  const pct = CATALOG.vat_rate;
  const list = await stripe("/tax_rates", { active: "true", inclusive: "true", limit: 100 }, "GET");
  const found = (list.data || []).find((t) => Number(t.percentage) === pct && t.country === "SK");
  cachedTaxRate = found
    ? found.id
    : (await stripe("/tax_rates", { display_name: "DPH", percentage: pct, inclusive: "true", country: "SK", jurisdiction: "SK", description: `DPH ${pct} %` })).id;
  return cachedTaxRate;
}

const clean = (s, n = 200) => (typeof s === "string" ? s.trim().slice(0, n) : "");
const isEmail = (s) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(s);

export function validate(body) {
  const errors = [];
  const items = Array.isArray(body?.items) ? body.items : [];
  if (!items.length || items.length > 30) errors.push("Košík je prázdny.");
  const lines = [];
  let needsInstall = false;
  for (const it of items) {
    const p = CATALOG.products[it?.id];
    const qty = Number.parseInt(it?.qty, 10);
    if (!p || !Number.isInteger(qty) || qty < 1 || qty > MAX_QTY) { errors.push("Neplatná položka v košíku."); continue; }
    const opts = {};
    for (const [name, values] of Object.entries(p.options || {})) {
      const v = it?.opts?.[name];
      if (!values.includes(v)) errors.push(`Vyber ${name === "farba" ? "farbu" : name} pre ${p.name.replace(/\.$/, "")}.`);
      opts[name] = v;
    }
    if (p.delivery === "install") needsInstall = true;
    lines.push({ id: it.id, name: p.name, price: p.price, qty, opts });
  }
  const allowed = needsInstall ? ["install", "pickup"] : ["packeta-point", "packeta-home", "pickup"];
  const ship = body?.shipping;
  if (!allowed.includes(ship)) errors.push("Vyber spôsob doručenia.");
  const c = body?.customer || {};
  const customer = {
    name: clean(c.name, 120), email: clean(c.email, 160).toLowerCase(), phone: clean(c.phone, 40),
    street: clean(c.street, 160), city: clean(c.city, 80), zip: clean(c.zip, 12), country: "SK",
    company: clean(c.company, 120), ico: clean(c.ico, 20), dic: clean(c.dic, 20), icdph: clean(c.icdph, 20),
    note: clean(c.note, 450),
  };
  if (!customer.name) errors.push("Vyplň meno.");
  if (!isEmail(customer.email)) errors.push("Vyplň platný e-mail.");
  if (!customer.phone) errors.push("Vyplň telefón.");
  if (!customer.street || !customer.city || !customer.zip) errors.push("Vyplň adresu.");
  let packeta = null;
  if (ship === "packeta-point") {
    packeta = { id: clean(body?.packeta?.id, 20), name: clean(body?.packeta?.name, 200) };
    if (!packeta.id) errors.push("Vyber výdajné miesto Packeta.");
  }
  const method = body?.method === "transfer" ? "transfer" : "card";
  return { errors, lines, ship, customer, packeta, method, needsInstall };
}

function orderNumber() {
  const d = new Date();
  const ymd = `${String(d.getUTCFullYear()).slice(2)}${String(d.getUTCMonth() + 1).padStart(2, "0")}${String(d.getUTCDate()).padStart(2, "0")}`;
  const rnd = Math.random().toString(36).slice(2, 6).toUpperCase();
  return `OL-${ymd}-${rnd}`;
}

export default async (req) => {
  if (req.method !== "POST") return json(405, { error: "Method not allowed" });
  if (!process.env.STRIPE_SECRET_KEY) return json(503, { error: "Platby zatiaľ nie sú zapnuté. Zavolaj nám a objednávku vybavíme." });
  let body;
  try { body = await req.json(); } catch { return json(400, { error: "Neplatná požiadavka." }); }
  const v = validate(body);
  if (v.errors.length) return json(400, { error: v.errors[0], errors: v.errors });

  const site = (process.env.URL || new URL(req.url).origin).replace(/\/$/, "");
  const order = orderNumber();
  const shipping = CATALOG.shipping[v.ship];
  const c = v.customer;

  try {
    // klientska zóna: uvítacia zľava na prvú objednávku a uloženie údajov do účtu
    const acctEmail = A.sessionEmail(req);
    const acct = acctEmail ? await A.findAccount(acctEmail).catch(() => null) : null;
    let welcome = false;
    if (acct && body.welcome === true) {
      if (A.normEmail(c.email) !== acctEmail) return json(400, { error: `Uvítacia zľava platí pre e-mail tvojho účtu (${acctEmail}). Zmeň e-mail v objednávke alebo zľavu odškrtni.` });
      welcome = await A.welcomeEligible(acct);
    }
    const tax = await taxRate();
    const address = { line1: c.street, city: c.city, postal_code: c.zip, country: "SK" };
    if (acct) await A.updateAccount(acct.id, { name: c.name, phone: c.phone, address, metadata: { firma: c.company, ico: c.ico, dic: c.dic, icdph: c.icdph } }).catch(() => {});
    const customer = await stripe("/customers", {
      name: c.company ? `${c.company} (${c.name})` : c.name,
      email: c.email,
      phone: c.phone,
      address,
      shipping: { name: c.name, phone: c.phone, address },
      preferred_locales: { 0: "sk" },
      metadata: { order, firma: c.company, ico: c.ico, dic: c.dic, icdph: c.icdph },
    });

    const line_items = {};
    v.lines.forEach((l, i) => {
      const optText = Object.entries(l.opts).map(([k, val]) => `${k}: ${val}`).join(", ");
      line_items[i] = {
        quantity: l.qty,
        tax_rates: { 0: tax },
        price_data: {
          currency: "eur",
          unit_amount: l.price,
          tax_behavior: "inclusive",
          product_data: { name: l.name, description: optText || undefined, metadata: { sku: l.id } },
        },
      };
    });
    const shipLabel = v.packeta ? `${shipping.name}: ${v.packeta.name}` : shipping.name;
    if (shipping.price > 0) {
      line_items[v.lines.length] = {
        quantity: 1,
        tax_rates: { 0: tax },
        price_data: { currency: "eur", unit_amount: shipping.price, tax_behavior: "inclusive", product_data: { name: shipLabel.slice(0, 250) } },
      };
    }

    const customFields = {};
    let n = 0;
    for (const [label, val] of [["Firma", c.company], ["IČO", c.ico], ["DIČ", c.dic], ["IČ DPH", c.icdph]]) {
      if (val) customFields[n++] = { name: label, value: val.slice(0, 140) };
    }

    const meta = {
      objednavka: order,
      doprava: v.ship,
      packeta_id: v.packeta?.id,
      packeta_miesto: v.packeta?.name?.slice(0, 500),
      poznamka: c.note,
      polozky: v.lines.map((l) => {
        const o = Object.entries(l.opts).map(([k, val]) => `${k}: ${val}`).join(", ");
        return `${l.qty}× ${l.name}${o ? ` (${o})` : ""}`;
      }).join("; ").slice(0, 500),
      firma: [c.company, c.ico && `IČO ${c.ico}`, c.dic && `DIČ ${c.dic}`, c.icdph && `IČ DPH ${c.icdph}`].filter(Boolean).join(", ").slice(0, 300),
    };
    const params = {
      mode: "payment",
      customer: customer.id,
      client_reference_id: order,
      locale: "sk",
      allow_promotion_codes: "true",
      line_items,
      success_url: `${site}/dakujeme-objednavka.html?o=${order}&session_id={CHECKOUT_SESSION_ID}`,
      cancel_url: `${site}/pokladna.html?zrusene=1`,
      metadata: meta,
      custom_text: { submit: { message: `Doručenie: ${shipLabel}${shipping.price ? "" : " (v cene)"}. Číslo objednávky ${order}. Platia obchodné podmienky na ${site}/obchodne-podmienky.html. Od zmluvy môžeš odstúpiť do 14 dní od prevzatia na ${site}/odstupenie-od-zmluvy.html.`.slice(0, 1200) } },
      payment_intent_data: { description: `OFF. Lab ${order}`, metadata: meta },
      invoice_creation: {
        enabled: "true",
        invoice_data: {
          description: `Objednávka ${order}`,
          custom_fields: Object.keys(customFields).length ? customFields : undefined,
          footer: `${CATALOG.seller.company}, ${CATALOG.seller.address}. ${CATALOG.seller.ids}. ${CATALOG.seller.register}. Obchodné podmienky: ${site}/obchodne-podmienky.html. Odstúpenie od zmluvy: ${site}/odstupenie-od-zmluvy.html.`.slice(0, 5000),
          metadata: { objednavka: order },
        },
      },
    };
    if (welcome) {
      delete params.allow_promotion_codes; // Stripe nedovolí zľavu a pole na kód naraz
      params.discounts = { 0: { coupon: await A.welcomeCoupon() } };
      params.metadata.uvitacia_zlava = "1";
    }
    if (v.method === "transfer") {
      params.payment_method_types = { 0: "customer_balance" };
      params.payment_method_options = {
        customer_balance: {
          funding_type: "bank_transfer",
          bank_transfer: { type: "eu_bank_transfer", eu_bank_transfer: { country: process.env.STRIPE_VBAN_COUNTRY || "IE" } },
        },
      };
    } else {
      params.payment_method_types = { 0: "card" };
    }
    const session = await stripe("/checkout/sessions", params);
    return json(200, { url: session.url, order });
  } catch (e) {
    console.error("checkout error", e.message, e.stripe?.code);
    return json(502, { error: "Platbu sa nepodarilo pripraviť. Skús to znova alebo zavolaj na " + CATALOG.seller.phone + "." });
  }
};

export const config = { path: "/api/checkout" };
