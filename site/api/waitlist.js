// Waitlist endpoint — the one permitted backend function (CLAUDE.md hard rule 8 carve-out).
// Stores an email, nothing else. Always answers ok so the form gives spammers no signal.
module.exports = async (req, res) => {
  if (req.method !== 'POST') {
    res.status(405).json({ ok: false });
    return;
  }

  const body = req.body || {};
  const email = typeof body.email === 'string' ? body.email.trim().toLowerCase() : '';
  const honeypot = typeof body.website === 'string' && body.website.length > 0;
  const valid = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email) && email.length <= 254;

  if (valid && !honeypot) {
    // A real signup must never be silently lost: config or storage failure is a 503,
    // so the form falls back to the mailto path instead of faking success.
    if (!process.env.SUPABASE_URL || !process.env.SUPABASE_SERVICE_ROLE_KEY) {
      res.status(503).json({ ok: false });
      return;
    }
    try {
      const stored = await fetch(`${process.env.SUPABASE_URL}/rest/v1/ratio_waitlist?on_conflict=email`, {
        method: 'POST',
        headers: {
          apikey: process.env.SUPABASE_SERVICE_ROLE_KEY,
          Authorization: `Bearer ${process.env.SUPABASE_SERVICE_ROLE_KEY}`,
          'Content-Type': 'application/json',
          Prefer: 'resolution=ignore-duplicates',
        },
        body: JSON.stringify({
          email,
          source: 'klade-ratio-site',
          user_agent: req.headers['user-agent'] || null,
        }),
      });
      if (!stored.ok) {
        res.status(503).json({ ok: false });
        return;
      }
    } catch (err) {
      res.status(503).json({ ok: false });
      return;
    }
  }

  // Invalid or honeypot submissions get the same success as stored ones:
  // spammers learn nothing from the response.
  res.status(200).json({ ok: true });
};
