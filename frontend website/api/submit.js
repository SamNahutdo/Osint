const ALLOWED_ORIGIN = "https://dendejsds.vercel.app";

module.exports = async function handler(req, res) {
  if (req.method !== "POST") {
    res.setHeader("Allow", "POST");
    return res.status(405).json({ error: "Method not allowed." });
  }

  if (req.headers.origin !== ALLOWED_ORIGIN) {
    return res.status(403).json({ error: "Request origin is not allowed." });
  }

  const { KALI_API_URL, KALI_API_TOKEN } = process.env;
  if (!KALI_API_URL || !KALI_API_TOKEN) {
    return res.status(503).json({ error: "The Kali relay is not configured." });
  }

  let endpoint;
  try {
    const base = new URL(KALI_API_URL);
    if (base.protocol !== "https:" || base.username || base.password) {
      return res.status(503).json({ error: "The Kali relay URL must use HTTPS." });
    }
    endpoint = new URL("/api/submit", base);
  } catch {
    return res.status(503).json({ error: "The Kali relay URL is invalid." });
  }

  const payload = req.body;
  if (
    !payload ||
    payload.consent !== true ||
    payload.share_confirmed !== true ||
    typeof payload.session_id !== "string" ||
    typeof payload.share_token !== "string" ||
    !Number.isFinite(payload.latitude) ||
    !Number.isFinite(payload.longitude) ||
    !Number.isFinite(payload.accuracy)
  ) {
    return res.status(400).json({ error: "A confirmed, valid location is required." });
  }

  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 10000);
  try {
    const upstream = await fetch(endpoint, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${KALI_API_TOKEN}`,
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
      signal: controller.signal,
    });

    let response;
    try {
      response = await upstream.json();
    } catch {
      return res.status(502).json({ error: "The Kali relay returned an invalid response." });
    }

    return res.status(upstream.status).json(response);
  } catch {
    return res.status(502).json({ error: "The Kali relay could not be reached." });
  } finally {
    clearTimeout(timeout);
  }
};
