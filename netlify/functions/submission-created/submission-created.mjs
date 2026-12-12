// OFF. Lab – Netlify spustí túto funkciu pri každom novom odoslaní formulára (udalosť submission-created).
// Pošle dopyt na SELLER_EMAIL a zákazníkovi krátke potvrdenie. E-maily idú cez Brevo (BREVO_API_KEY).
import { send, layout, esc } from "../../lib/mail.mjs";

const LABELS = {
  produkt: "Produkt", zaujem: "Mám záujem o", meno: "Meno", email: "E-mail", telefon: "Telefón", mesto: "Mesto",
  typ: "Typ prevádzky", plocha: "Plocha", termin: "Termín", rozpocet: "Rozpočet", poznamka: "Poznámka",
};
const TYP = { klub: "Športový klub", fitness: "Fitness centrum", hotel: "Hotel alebo wellness", studio: "Štúdio, fyzioterapia", firma: "Firma, kancelária", domacnost: "Domácnosť" };

function table(pairs) {
  return `<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="font-family:Arial,Helvetica,sans-serif;font-size:14px;line-height:1.5;color:#111">${pairs
    .map(([k, v]) => `<tr><td valign="top" style="padding:6px 16px 6px 0;color:#6B6B6B;width:150px">${esc(k)}</td><td valign="top" style="padding:6px 0">${v}</td></tr>`).join("")}</table>`;
}

export const handler = async (event) => {
  let payload;
  try { payload = JSON.parse(event.body).payload; } catch { return { statusCode: 400, body: "bad payload" }; }
  const form = payload?.form_name || payload?.data?.["form-name"] || "";
  if (!["firmy", "objednavka"].includes(form)) return { statusCode: 200, body: "ignored" };
  const d = payload.data || {};
  const site = (process.env.URL || "https://offlab.sk").replace(/\/$/, "");
  const seller = process.env.SELLER_EMAIL || "daniel@offlab.sk";
  const val = (k) => {
    let v = d[k];
    if (Array.isArray(v)) v = v.join(", ");
    if (k === "typ") v = TYP[v] || v;
    return typeof v === "string" ? v.trim().slice(0, 2000) : "";
  };
  const pairs = Object.keys(LABELS).filter((k) => val(k)).map((k) => [LABELS[k], esc(val(k)).replace(/\n/g, "<br>")]);
  const photo = d.fotka && (d.fotka.url || (typeof d.fotka === "string" && d.fotka.startsWith("http") ? d.fotka : ""));
  if (photo) pairs.push(["Fotka priestoru", `<a href="${esc(photo)}">otvoriť fotku</a>`]);
  const who = val("meno") || val("email") || val("telefon") || "zákazník";
  const what = val("produkt") || val("zaujem") || (form === "firmy" ? "zóna pre firmu" : "dopyt");

  const results = [];
  results.push(await send({
    to: seller, subject: `Nový dopyt (${form === "firmy" ? "Pre firmy" : "web"}): ${what} · ${who}`, bcc: false,
    html: layout({ preheader: `Dopyt od ${who}`, title: "Nový dopyt z webu", intro: `Formulár <b>${esc(form)}</b>, odoslané ${esc(new Date(payload.created_at || Date.now()).toLocaleString("sk-SK", { timeZone: "Europe/Bratislava" }))}.`,
      body: `<tr><td style="padding:24px 32px 0 32px">${table(pairs)}</td></tr>`, site }),
  }));
  const email = val("email");
  if (/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
    results.push(await send({
      to: email, name: val("meno"), subject: "Dopyt sme prijali · OFF. Lab", bcc: false,
      html: layout({ preheader: "Ozveme sa ti čo najskôr.", title: "Dopyt sme prijali.", intro: `Ďakujeme${val("meno") ? ", " + esc(val("meno").split(" ")[0]) : ""}. Pozrieme sa na to a ozveme sa ti čo najskôr s návrhom a cenou. Nič neplatíš vopred.`,
        body: `<tr><td style="padding:24px 32px 0 32px">${table(pairs.filter(([k]) => k !== "Fotka priestoru"))}</td></tr>`, site }),
    }));
  }
  console.log("submission-created", form, results);
  return { statusCode: 200, body: "ok" };
};
