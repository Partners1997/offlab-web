// OFF. Lab – klientska zóna: prihlásenie odkazom z e-mailu, účet v Stripe (zákazník s metadata.offlab_ucet),
// uvítacia zľava 5 % na prvú objednávku pre odberateľov noviniek, súhlas s e-mailami v Brevo.
import crypto from "node:crypto";
import { stripe } from "./orders.mjs";

export const COOKIE = "ol_ucet";
export const WELCOME_COUPON = "OFFLAB-UVITANIE5";
export const WELCOME_PCT = 5;
const LINK_TTL = 30 * 60;
const SESSION_TTL = 60 * 86400;
const LIST_NAME = "OFF. Lab novinky";

const b64 = (s) => Buffer.from(s, "utf8").toString("base64url");
const unb64 = (s) => Buffer.from(s, "base64url").toString("utf8");
const secret = () => crypto.createHash("sha256").update(`${process.env.STRIPE_SECRET_KEY}|offlab-ucet`).digest();
const hmac = (s) => crypto.createHmac("sha256", secret()).update(s).digest("base64url");
const safeEq = (a, b) => { const x = Buffer.from(String(a)), y = Buffer.from(String(b)); return x.length === y.length && crypto.timingSafeEqual(x, y); };
const now = () => Math.floor(Date.now() / 1000);

export const normEmail = (s) => (typeof s === "string" ? s.trim().toLowerCase().slice(0, 160) : "");
export const isEmail = (s) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(s);

function pack(obj) { const p = b64(JSON.stringify(obj)); return `${p}.${hmac(p)}`; }
function unpack(tok) {
  const [p, sig] = String(tok || "").split(".");
  if (!p || !sig || !safeEq(sig, hmac(p))) return null;
  try { const o = JSON.parse(unb64(p)); return o && Number(o.x) > now() ? o : null; } catch { return null; }
}

// odkaz z e-mailu: nesie e-mail, meno a súhlas, účet sa založí až po kliknutí
export const linkToken = ({ email, name, consent }) => pack({ k: "l", e: email, n: name || "", c: consent ? 1 : 0, x: now() + LINK_TTL });
export const readLink = (t) => { const o = unpack(t); return o && o.k === "l" ? o : null; };

export function sessionCookie(email) {
  return `${COOKIE}=${pack({ k: "s", e: email, x: now() + SESSION_TTL })}; Path=/api; HttpOnly; Secure; SameSite=Lax; Max-Age=${SESSION_TTL}`;
}
export const clearCookie = () => `${COOKIE}=; Path=/api; HttpOnly; Secure; SameSite=Lax; Max-Age=0`;
export function sessionEmail(req) {
  const c = (req.headers.get("cookie") || "").split(/;\s*/).find((s) => s.startsWith(COOKIE + "="));
  if (!c) return null;
  const o = unpack(c.slice(COOKIE.length + 1));
  return o && o.k === "s" ? o.e : null;
}

// ---- účet = zákazník v Stripe s metadata.offlab_ucet = 1 (objednávky si zakladajú vlastných zákazníkov)
export async function findAccount(email) {
  const r = await stripe("/customers", { email, limit: 100 });
  return (r.data || []).find((c) => c.metadata?.offlab_ucet === "1") || null;
}
export async function createAccount(email, name) {
  return stripe("/customers", { email, name: name || undefined, preferred_locales: ["sk"], metadata: { offlab_ucet: "1", registracia: new Date().toISOString(), marketing: "0" } }, "POST");
}
export const updateAccount = (id, params) => stripe(`/customers/${id}`, params, "POST");

export function profileOf(c) {
  const a = c.address || {}, m = c.metadata || {};
  return { name: c.name || "", phone: c.phone || "", street: a.line1 || "", city: a.city || "", zip: a.postal_code || "", company: m.firma || "", ico: m.ico || "", dic: m.dic || "", icdph: m.icdph || "" };
}

// ---- objednávky podľa e-mailu (aj tie, ktoré zákazník spravil pred registráciou)
export async function sessionsByEmail(email, expand = []) {
  const out = [];
  let after;
  for (let page = 0; page < 3; page++) {
    const params = { limit: 100, customer_details: { email }, expand };
    if (after) params.starting_after = after;
    const r = await stripe("/checkout/sessions", params);
    out.push(...(r.data || []).filter((s) => s.metadata?.objednavka && s.status === "complete"));
    if (!r.has_more) break;
    after = r.data[r.data.length - 1].id;
  }
  return out;
}

// uvítacia zľava: zapnutý odber noviniek a zatiaľ žiadna objednávka tovaru
export async function welcomeEligible(account, sessions) {
  if (!account || account.metadata?.marketing !== "1") return false;
  const list = sessions || (await sessionsByEmail(account.email));
  return !list.some((s) => s.metadata?.typ !== "poukaz");
}
export async function welcomeCoupon() {
  try { return (await stripe(`/coupons/${WELCOME_COUPON}`)).id; }
  catch { return (await stripe("/coupons", { id: WELCOME_COUPON, percent_off: WELCOME_PCT, duration: "once", name: `Uvítacia zľava ${WELCOME_PCT} %` }, "POST")).id; }
}

// ---- Brevo: zoznam odberateľov noviniek
async function brevo(path, method = "GET", body) {
  const res = await fetch("https://api.brevo.com/v3" + path, {
    method, headers: { "api-key": process.env.BREVO_API_KEY, "content-type": "application/json", accept: "application/json" },
    body: body ? JSON.stringify(body) : undefined,
  });
  const text = await res.text();
  let data = {};
  try { data = text ? JSON.parse(text) : {}; } catch {}
  if (!res.ok) throw new Error(`Brevo ${res.status} ${data?.message || ""}`.trim());
  return data;
}
let cachedList = null;
async function newsletterList() {
  if (process.env.BREVO_LIST_ID) return Number(process.env.BREVO_LIST_ID);
  if (cachedList) return cachedList;
  const lists = await brevo("/contacts/lists?limit=50&offset=0");
  const found = (lists.lists || []).find((l) => l.name === LIST_NAME);
  if (found) return (cachedList = found.id);
  const folders = await brevo("/contacts/folders?limit=10&offset=0");
  const folderId = folders.folders?.[0]?.id || (await brevo("/contacts/folders", "POST", { name: "OFF. Lab" })).id;
  return (cachedList = (await brevo("/contacts/lists", "POST", { name: LIST_NAME, folderId })).id);
}
export async function setNewsletter(email, name, on) {
  if (!process.env.BREVO_API_KEY) return { ok: false, error: "BREVO_API_KEY chýba" };
  try {
    const id = await newsletterList();
    if (on) await brevo("/contacts", "POST", { email, attributes: name ? { FIRSTNAME: name.split(" ")[0] } : undefined, listIds: [id], updateEnabled: true });
    else await brevo(`/contacts/lists/${id}/contacts/remove`, "POST", { emails: [email] }).catch((e) => { if (!/400|404/.test(e.message)) throw e; });
    return { ok: true };
  } catch (e) { console.error("newsletter", e.message); return { ok: false, error: e.message }; }
}

// odhlásenie cez odkaz v e-maile (Brevo) sa prenesie aj do účtu
export async function newsletterActive(email) {
  if (!process.env.BREVO_API_KEY) return null;
  try {
    const id = await newsletterList();
    const c = await brevo(`/contacts/${encodeURIComponent(email)}`);
    return !c.emailBlacklisted && (c.listIds || []).includes(id);
  } catch (e) { return /404/.test(e.message) ? false : null; }
}
