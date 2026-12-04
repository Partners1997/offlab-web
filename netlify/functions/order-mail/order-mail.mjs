// OFF. Lab – po návrate zo Stripe pošle zákazníkovi potvrdenie objednávky (iba raz).
import { confirmOrder } from "../../lib/orders.mjs";

const json = (status, body) => new Response(JSON.stringify(body), { status, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" } });

export default async (req) => {
  if (!process.env.STRIPE_SECRET_KEY) return json(503, { error: "off" });
  const url = new URL(req.url);
  const sid = url.searchParams.get("session_id") || "";
  if (!/^cs_(test|live)_[A-Za-z0-9]+$/.test(sid)) return json(400, { error: "Neplatná platba." });
  const site = (process.env.URL || url.origin).replace(/\/$/, "");
  try {
    const r = await confirmOrder(sid, site);
    return json(200, { status: r.status, order: r.order });
  } catch (e) {
    console.error("order-mail", e.message);
    return json(502, { error: "retry" });
  }
};

export const config = { path: "/api/objednavka" };
