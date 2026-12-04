// OFF. Lab – online odstúpenie od zmluvy (§ 20a zákona č. 108/2024 Z. z.).
// Po potvrdení hneď pošle spotrebiteľovi potvrdenie na trvanlivom nosiči (e-mail)
// s presným dátumom a časom. E-mail ide cez Brevo: premenná BREVO_API_KEY v Netlify,
// odosielateľ BREVO_SENDER (overená adresa v Brevo), kópia SELLER_EMAIL.
const json = (status, body) =>
  new Response(JSON.stringify(body), { status, headers: { "content-type": "application/json; charset=utf-8" } });
const clean = (s, n = 300) => (typeof s === "string" ? s.trim().slice(0, n) : "");
const esc = (s) => s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

const SELLER = "OFF contrast studio Bratislava s. r. o., Sládkovičova 14016/27A, 974 05 Banská Bystrica, IČO 57762155";

export default async (req) => {
  if (req.method !== "POST") return json(405, { error: "Method not allowed" });
  let b;
  try { b = await req.json(); } catch { return json(400, { error: "Neplatná požiadavka." }); }
  const name = clean(b?.name, 120);
  const order = clean(b?.order, 60);
  const email = clean(b?.email, 160);
  const items = clean(b?.items, 600);
  const iban = clean(b?.iban, 40);
  if (!name || !order || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
    return json(400, { error: "Vyplň meno, číslo objednávky a e-mail." });
  }
  const now = new Date();
  const when = new Intl.DateTimeFormat("sk-SK", {
    timeZone: "Europe/Bratislava", day: "numeric", month: "numeric", year: "numeric", hour: "2-digit", minute: "2-digit", second: "2-digit",
  }).format(now);
  const ref = "OD-" + now.getTime().toString(36).toUpperCase();

  const rows = [
    ["Číslo potvrdenia", ref],
    ["Dátum a čas odstúpenia", when],
    ["Meno a priezvisko", name],
    ["Objednávka / zmluva", order],
    ["E-mail", email],
    ...(items ? [["Tovar, ktorého sa odstúpenie týka", items]] : [["Tovar, ktorého sa odstúpenie týka", "celá objednávka"]]),
    ...(iban ? [["IBAN na vrátenie platby", iban]] : []),
  ];
  const text =
    `Potvrdenie o odstúpení od zmluvy\n\nPotvrdzujeme, že sme prijali tvoje odstúpenie od zmluvy uzavretej na diaľku.\n\n` +
    rows.map(([k, v]) => `${k}: ${v}`).join("\n") +
    `\n\nČo ďalej: tovar nám vráť najneskôr do 14 dní odo dňa odstúpenia. Pri vaniach, chladiči a veľkých paneloch sa ti ozveme a dohodneme vyzdvihnutie. ` +
    `Platby ti vrátime do 14 dní odo dňa odstúpenia podľa obchodných podmienok (https://offlab.sk/obchodne-podmienky.html).\n\nPredávajúci: ${SELLER}`;
  const html =
    `<p><b>Potvrdenie o odstúpení od zmluvy</b></p><p>Potvrdzujeme, že sme prijali tvoje odstúpenie od zmluvy uzavretej na diaľku.</p>` +
    `<table cellpadding="6" style="border-collapse:collapse">${rows.map(([k, v]) => `<tr><td style="color:#555">${esc(k)}</td><td><b>${esc(v)}</b></td></tr>`).join("")}</table>` +
    `<p>Tovar nám vráť najneskôr do 14 dní odo dňa odstúpenia. Pri vaniach, chladiči a veľkých paneloch sa ti ozveme a dohodneme vyzdvihnutie. Platby ti vrátime do 14 dní odo dňa odstúpenia podľa <a href="https://offlab.sk/obchodne-podmienky.html">obchodných podmienok</a>.</p><p style="color:#555">Predávajúci: ${esc(SELLER)}</p>`;

  let mailed = false;
  if (process.env.BREVO_API_KEY) {
    try {
      const sellerEmail = process.env.SELLER_EMAIL || "daniel@offstudio.sk";
      const res = await fetch("https://api.brevo.com/v3/smtp/email", {
        method: "POST",
        headers: { "api-key": process.env.BREVO_API_KEY, "content-type": "application/json", accept: "application/json" },
        body: JSON.stringify({
          sender: { name: "OFF. Lab", email: process.env.BREVO_SENDER || sellerEmail },
          to: [{ email, name }],
          bcc: [{ email: sellerEmail }],
          replyTo: { email: sellerEmail },
          subject: `Potvrdenie o odstúpení od zmluvy – objednávka ${order}`,
          htmlContent: html,
          textContent: text,
        }),
      });
      mailed = res.ok;
      if (!res.ok) console.error("brevo", res.status, await res.text());
    } catch (e) {
      console.error("brevo error", e.message);
    }
  }
  return json(200, { ok: true, ref, when, mailed, rows });
};

export const config = { path: "/api/odstupenie" };
