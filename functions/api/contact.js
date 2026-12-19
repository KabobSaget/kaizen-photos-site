// Cloudflare Pages Function: handles POST /api/contact from the Contact page form.
//
// Messages are saved to a Workers KV namespace bound to this Pages project as MESSAGES.
// Read them in the Cloudflare dashboard: Storage & Databases > KV > (your namespace) > KV Pairs.
// Setup steps are in README.md ("Turn on the contact form").

const LIMITS = { name: 100, email: 200, message: 5000 };
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

function reply(request, status, body) {
  const wantsJson = (request.headers.get("Accept") || "").includes("application/json");
  if (wantsJson) {
    return new Response(JSON.stringify(body), {
      status,
      headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" },
    });
  }
  // Browser without JavaScript: send it back to the Contact page.
  const target = status === 200 ? "/contact/?sent=1" : "/contact/?sent=0";
  return Response.redirect(new URL(target, request.url).toString(), 303);
}

export async function onRequestPost({ request, env }) {
  if (!env.MESSAGES) {
    return reply(request, 503, {
      error: "The contact form isn't set up yet. Please try again later.",
    });
  }

  let form;
  try {
    form = await request.formData();
  } catch {
    return reply(request, 400, { error: "Your message could not be read. Please try again." });
  }

  // Bots fill in the hidden "website" field; quietly accept and discard.
  if ((form.get("website") || "").toString().trim() !== "") {
    return reply(request, 200, { ok: true });
  }

  const name = (form.get("name") || "").toString().trim();
  const email = (form.get("email") || "").toString().trim();
  const message = (form.get("message") || "").toString().trim();

  if (!name || !email || !message) {
    return reply(request, 400, { error: "Please fill in your name, email address and message." });
  }
  if (!EMAIL_RE.test(email)) {
    return reply(request, 400, { error: "Please enter a valid email address." });
  }
  if (name.length > LIMITS.name || email.length > LIMITS.email || message.length > LIMITS.message) {
    return reply(request, 400, { error: "Your message is too long. Please shorten it and try again." });
  }

  // Light rate limit: one message per visitor address per minute (KV's shortest expiry is 60 seconds).
  const ip = request.headers.get("CF-Connecting-IP") || "unknown";
  const rateKey = `rate:${ip}`;
  if (await env.MESSAGES.get(rateKey)) {
    return reply(request, 429, { error: "Please wait a minute before sending another message." });
  }
  await env.MESSAGES.put(rateKey, "1", { expirationTtl: 60 });

  const received = new Date().toISOString();
  const key = `message:${received}:${crypto.randomUUID()}`;
  await env.MESSAGES.put(
    key,
    JSON.stringify({ name, email, message, received, country: request.cf?.country || null }),
    { metadata: { name, email, received } },
  );

  return reply(request, 200, { ok: true });
}

export function onRequestGet() {
  return new Response("Method Not Allowed", { status: 405, headers: { Allow: "POST" } });
}
