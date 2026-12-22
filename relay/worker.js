// Cloudflare Worker: relay sghir l sites li kaybloquiw IPs dyal GitHub (MAP, Barlamane, Kech24, Goud, Sefrou Press)
// w l Google News mlli kayrja3 429 l GitHub.
// W l /api/bot/* d saispress.com (nchr, cards, archive) mlli Hostinger kayblocki l IP d GitHub.
// Settings → Variables and Secrets: zid secret RELAY_KEY (nafs l9ima li f GitHub).
const ALLOWED = ["mapexpress.ma", "mapnews.ma", "barlamane.com", "kech24.com", "goud.ma", "alyaoum24.com", "al3omk.com",
  "sefroupress.com", "news.google.com"];
const SITE = "saispress.com";

// API d site: method, body w Authorization kaymchiw kif ma jaw. Ghir https://saispress.com/api/bot/<smiya>, w redirect ma
// kaytb3ch: l mot de passe d site ma kaymchi l 7tta blasa khra. X-Relay-Site: l bot kay3ref belli l jawab jay mn site.
async function siteApi(request, target) {
  if (request.method !== "GET" && request.method !== "POST") {
    return new Response("method not allowed", { status: 405 });
  }
  const headers = { "User-Agent": request.headers.get("User-Agent") || "SaisPressBot" };
  for (const h of ["Authorization", "Content-Type"]) {
    if (request.headers.get(h)) headers[h] = request.headers.get(h);
  }
  try {
    const r = await fetch(target.href, {
      method: request.method,
      headers,
      body: request.method === "POST" ? await request.arrayBuffer() : undefined,
      redirect: "manual",
    });
    return new Response(r.body, {
      status: r.status,
      headers: { "Content-Type": r.headers.get("Content-Type") || "application/octet-stream", "X-Relay-Site": "1" },
    });
  } catch {
    return new Response("site unreachable", { status: 502, headers: { "X-Relay-Site": "1" } });
  }
}

export default {
  async fetch(request, env) {
    if (request.headers.get("X-Relay-Key") !== env.RELAY_KEY) {
      return new Response("forbidden", { status: 403 });
    }
    const target = new URL(request.url).searchParams.get("url");
    let host, parsed;
    try {
      parsed = new URL(target);
      host = parsed.hostname.replace(/^www\./, "");
    } catch {
      return new Response("bad url", { status: 400 });
    }
    if (parsed.origin === `https://${SITE}` && /^\/api\/bot\/[a-z-]+$/.test(parsed.pathname)) {
      return siteApi(request, parsed);
    }
    if (!ALLOWED.some((d) => host === d || host.endsWith("." + d))) {
      return new Response("domain not allowed", { status: 403 });
    }
    const r = await fetch(target, {
      headers: {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0 Safari/537.36",
        "Accept-Language": "ar,fr;q=0.8,en;q=0.5",
      },
      redirect: "follow",
    });
    return new Response(r.body, {
      status: r.status,
      headers: { "Content-Type": r.headers.get("Content-Type") || "application/octet-stream" },
    });
  },
};
