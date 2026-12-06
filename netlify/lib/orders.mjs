// OFF. Lab – načítanie objednávky zo Stripe a odoslanie e-mailov (potvrdenie, platba prevodom, zmena stavu).
import CATALOG from "../functions/checkout/catalog.mjs";
import { orderMail, statusMail, send } from "./mail.mjs";

const STRIPE = "https://api.stripe.com/v1";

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
export async function stripe(path, params, method = "GET") {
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

const skDate = (ts) => { const d = new Date(ts * 1000); return `${d.getDate()}. ${d.getMonth() + 1}. ${d.getFullYear()}`; };

export async function loadOrder(sessionId) {
  const s = await stripe(`/checkout/sessions/${encodeURIComponent(sessionId)}`, { expand: ["line_items", "payment_intent", "invoice"] });
  const m = s.metadata || {};
  const pi = typeof s.payment_intent === "object" ? s.payment_intent : null;
  const parts = (m.polozky || "").split("; ").filter(Boolean);
  const li = s.line_items?.data || [];
  const n = parts.length || li.length;
  const items = li.slice(0, n).map((l, i) => {
    const mm = (parts[i] || "").match(/\(([^)]*)\)\s*$/);
    return { qty: l.quantity, name: l.description, total: l.amount_total, opts: mm ? mm[1] : "" };
  });
  const shipLines = li.slice(n);
  const ship = CATALOG.shipping[m.doprava] || { name: "Doprava", price: 0 };
  const cd = s.customer_details || {};
  const a = cd.address || {};
  const transfer = (s.payment_method_types || []).includes("customer_balance");
  const paid = s.payment_status === "paid";
  const ins = pi?.next_action?.display_bank_transfer_instructions;
  const fa = ins?.financial_addresses?.find((x) => x.iban)?.iban;
  const inv = typeof s.invoice === "object" ? s.invoice : null;
  return {
    session: s, pi,
    order: m.objednavka || s.client_reference_id,
    type: m.typ === "poukaz" ? "poukaz" : "objednavka",
    date: skDate(s.created),
    items,
    ship: m.doprava, shipName: ship.name, shipPrice: shipLines.reduce((x, l) => x + l.amount_total, 0),
    packeta: m.packeta_miesto || "",
    discount: s.total_details?.amount_discount || 0,
    vat: s.total_details?.amount_tax || 0,
    total: s.amount_total,
    paid, transfer,
    payLabel: transfer ? (paid ? "Bankový prevod – zaplatené" : "Bankový prevod – čaká na platbu") : "Karta / Apple Pay / Google Pay – zaplatené",
    note: m.poznamka || "",
    customer: {
      name: cd.name || "", email: cd.email || s.customer_email || "", phone: cd.phone || "",
      address: [a.line1, a.line2, `${a.postal_code || ""} ${a.city || ""}`.trim()].filter(Boolean).join(", "),
      company: m.firma || "",
    },
    invoiceUrl: inv?.hosted_invoice_url || "",
    bank: ins ? { amount: ins.amount_remaining, iban: fa?.iban, bic: fa?.bic, holder: fa?.account_holder_name, reference: ins.reference, url: ins.hosted_instructions_url } : null,
  };
}

const ATTACH = (site) => [
  { url: `${site}/dokumenty/obchodne-podmienky.pdf`, name: "Obchodne-podmienky-OFF-Lab.pdf" },
  { url: `${site}/dokumenty/formular-na-odstupenie-od-zmluvy.pdf`, name: "Formular-na-odstupenie-od-zmluvy.pdf" },
];

// Po zaplatenej objednávke zaradí kontakt v Brevo do zoznamu „OFF. Lab zákazníci“, aby mu prestala chodiť
// uvítacia séria. Týka sa len kontaktov, ktoré v Brevo už sú (dali súhlas s novinkami); nový kontakt nevytvára.
const CUSTOMER_LIST = "OFF. Lab zákazníci";
export async function markCustomer(email) {
  const key = process.env.BREVO_API_KEY;
  if (!key || !email) return false;
  const api = (path, method = "GET", body) => fetch("https://api.brevo.com/v3" + path, { method, headers: { "api-key": key, accept: "application/json", "content-type": "application/json" }, body: body ? JSON.stringify(body) : undefined });
  try {
    if (!(await api(`/contacts/${encodeURIComponent(email.toLowerCase())}`)).ok) return false;
    let id = Number(process.env.BREVO_CUSTOMER_LIST_ID) || 0;
    if (!id) {
      const lists = await (await api("/contacts/lists?limit=50&offset=0")).json();
      id = (lists.lists || []).find((l) => l.name === CUSTOMER_LIST)?.id || 0;
      if (!id) {
        const folders = await (await api("/contacts/folders?limit=10&offset=0")).json();
        const made = await (await api("/contacts/lists", "POST", { name: CUSTOMER_LIST, folderId: folders.folders?.[0]?.id || 1 })).json();
        id = made.id || 0;
      }
    }
    if (!id) return false;
    await api(`/contacts/lists/${id}/contacts/add`, "POST", { emails: [email.toLowerCase()] });
    return true;
  } catch (e) { console.error("brevo zakaznik", e); return false; }
}

// Pošle potvrdenie objednávky (alebo pokyny na prevod / potvrdenie platby). Bezpečné volať opakovane.
export async function confirmOrder(sessionId, site) {
  const o = await loadOrder(sessionId);
  if (o.type !== "objednavka" || o.session.status !== "complete" || !o.pi) return { status: "skip" };
  const md = o.pi.metadata || {};
  let kind = null;
  if (o.paid && !md.mail_potvrdenie) kind = o.transfer && md.mail_prevod ? "paid_transfer" : "paid";
  else if (!o.paid && o.transfer && !md.mail_prevod) kind = "transfer";
  if (!kind) return { status: "already", order: o.order };
  if (o.paid) await markCustomer(o.customer.email);
  const mail = orderMail(o, kind === "paid" ? "paid" : kind, site);
  const r = await send({ to: o.customer.email, name: o.customer.name, ...mail, attachments: kind === "paid_transfer" ? undefined : ATTACH(site) });
  if (r.ok) {
    const flag = kind === "transfer" ? { mail_prevod: new Date().toISOString() } : { mail_potvrdenie: new Date().toISOString() };
    await stripe(`/payment_intents/${o.pi.id}`, { metadata: flag }, "POST");
  }
  return { status: r.ok ? "sent" : "failed", kind, order: o.order, error: r.error };
}

export async function statusEmail(piId, status, extra, site) {
  const list = await stripe("/checkout/sessions", { payment_intent: piId, limit: 1 });
  const s = list.data?.[0];
  if (!s) return { ok: false, error: "Objednávka sa nenašla." };
  const o = await loadOrder(s.id);
  const mail = statusMail(o, status, extra, site);
  if (!mail) return { ok: false, error: "Pre tento stav sa e-mail neposiela." };
  return send({ to: o.customer.email, name: o.customer.name, ...mail, bcc: false });
}
