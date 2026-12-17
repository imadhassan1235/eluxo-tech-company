// Vercel Serverless Function handling Contact, Quote, Careers & Newsletter forms via Resend.
// Environment variables:
//   RESEND_API_KEY      (required) - Resend API key
//   CONTACT_TO_EMAIL    (required) - Destination inbox (e.g. shahzaibnisar23@gmail.com)
//   CONTACT_FROM_EMAIL  (optional) - Verified Resend sender (defaults to onboarding@resend.dev)
//   RATE_LIMIT_MAX      (optional) - Max submissions per IP per 15 mins (default: 5)

const RATE_WINDOW_MS = 15 * 60 * 1000;
const rateStore = new Map();

function getClientIp(req) {
  const forwarded = req.headers['x-forwarded-for'];
  if (typeof forwarded === 'string' && forwarded.length > 0) {
    return forwarded.split(',')[0].trim();
  }
  return req.headers['x-real-ip'] || req.socket?.remoteAddress || 'unknown';
}

function checkRateLimit(ip) {
  const maxRequests = Math.max(1, Number.parseInt(process.env.RATE_LIMIT_MAX || '5', 10) || 5);
  const now = Date.now();

  // Opportunistic cleanup so the map stays bounded in warm containers
  if (rateStore.size > 500) {
    for (const [key, timestamps] of rateStore.entries()) {
      const fresh = timestamps.filter((t) => now - t < RATE_WINDOW_MS);
      if (fresh.length === 0) rateStore.delete(key);
      else rateStore.set(key, fresh);
    }
  }

  const recent = (rateStore.get(ip) || []).filter((t) => now - t < RATE_WINDOW_MS);
  if (recent.length >= maxRequests) {
    const oldest = recent[0];
    const retryAfterSec = Math.max(1, Math.ceil((RATE_WINDOW_MS - (now - oldest)) / 1000));
    return { allowed: false, retryAfterSec };
  }

  recent.push(now);
  rateStore.set(ip, recent);
  return { allowed: true, retryAfterSec: 0 };
}

function cleanText(value, maxLen = 2000) {
  if (typeof value !== 'string') return '';
  return value.replace(/\r\n/g, '\n').trim().slice(0, maxLen);
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function isValidEmail(email) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email) && email.length <= 254;
}

function isTruthyConsent(val) {
  return val === true || val === 'on' || val === 'true' || val === '1';
}

async function readRawBody(req) {
  return new Promise((resolve, reject) => {
    const chunks = [];
    req.on('data', (chunk) => chunks.push(chunk));
    req.on('end', () => resolve(Buffer.concat(chunks).toString('utf8')));
    req.on('error', reject);
  });
}

module.exports = async function handler(req, res) {
  res.setHeader('Content-Type', 'application/json; charset=utf-8');
  res.setHeader('Cache-Control', 'no-store');

  if (req.method !== 'POST') {
    res.setHeader('Allow', 'POST');
    return res.status(405).json({ error: 'Method not allowed. Please send a POST request.' });
  }

  let body = req.body;
  if (body == null) {
    try {
      const raw = await readRawBody(req);
      body = raw ? JSON.parse(raw) : {};
    } catch {
      return res.status(400).json({ error: 'Invalid JSON payload.' });
    }
  } else if (typeof body === 'string') {
    try {
      body = JSON.parse(body);
    } catch {
      return res.status(400).json({ error: 'Invalid JSON payload.' });
    }
  }
  if (!body || typeof body !== 'object' || Array.isArray(body)) {
    return res.status(400).json({ error: 'Invalid request body.' });
  }

  // Honeypot check: silently succeed without emailing
  if (cleanText(body.website_url, 200)) {
    return res.status(200).json({ ok: true, message: 'Thank you. Your submission has been received.' });
  }

  // Basic anti-bot timing check
  const loadedAt = Number(body._loadedAt);
  const submittedAt = Number(body._submittedAtMs);
  if (Number.isFinite(loadedAt) && Number.isFinite(submittedAt) && submittedAt - loadedAt < 900) {
    return res.status(400).json({ error: 'Please take a moment to review your details before submitting.' });
  }

  // Per-IP rate limiting
  const ip = getClientIp(req);
  const rate = checkRateLimit(ip);
  if (!rate.allowed) {
    res.setHeader('Retry-After', String(rate.retryAfterSec));
    return res.status(429).json({
      error: 'Too many submissions from your connection. Please wait a few minutes or message us on WhatsApp.'
    });
  }

  const rawType = cleanText(body.formType || 'contact', 30).toLowerCase();
  const allowedTypes = new Set(['contact', 'quote', 'careers', 'newsletter']);
  const formType = allowedTypes.has(rawType) ? rawType : 'contact';

  const email = cleanText(body.email, 254).toLowerCase();
  const name = cleanText(body.name, 120);
  const company = cleanText(body.company, 140);
  const phone = cleanText(body.phone, 40);
  const service = cleanText(body.service, 120);
  const packageTier = cleanText(body.package_tier, 80);
  const budget = cleanText(body.budget, 80);
  const timeline = cleanText(body.timeline, 80);
  const role = cleanText(body.role, 120);
  const portfolioUrl = cleanText(body.portfolio_url, 300);
  const location = cleanText(body.location, 120);
  const message = cleanText(body.message, 4000);
  const pageUrl = cleanText(body.pageUrl, 300);
  const consent = isTruthyConsent(body.gdpr_consent);

  // Server-side validation
  if (!isValidEmail(email)) {
    return res.status(400).json({ error: 'Please enter a valid email address.' });
  }

  if (!consent) {
    return res.status(400).json({ error: 'Please confirm your UK GDPR consent before submitting.' });
  }

  if (formType !== 'newsletter') {
    if (name.length < 2) {
      return res.status(400).json({ error: 'Please enter your full name (at least 2 characters).' });
    }
    if (message.length < 10) {
      return res.status(400).json({ error: 'Please share a brief summary (at least 10 characters).' });
    }
  }

  if (portfolioUrl && !/^https?:\/\/.+/i.test(portfolioUrl)) {
    return res.status(400).json({ error: 'Portfolio or CV URL must begin with http:// or https://.' });
  }

  const resendApiKey = process.env.RESEND_API_KEY;
  const toEmail = process.env.CONTACT_TO_EMAIL;
  const fromEmail = process.env.CONTACT_FROM_EMAIL || 'Eluxo Website <onboarding@resend.dev>';

  if (!resendApiKey || !toEmail) {
    return res.status(503).json({
      error: 'Email delivery is not configured yet on this deployment (missing RESEND_API_KEY or CONTACT_TO_EMAIL).'
    });
  }

  const labels = {
    contact: 'New Website Enquiry',
    quote: 'New Project Quote Request',
    careers: 'New Careers Application',
    newsletter: 'New Insights Newsletter Subscription'
  };

  const subjectParts = [`[Eluxo ${formType.toUpperCase()}]`, labels[formType]];
  if (service) subjectParts.push(`— ${service}`);
  else if (role) subjectParts.push(`— ${role}`);
  else if (name) subjectParts.push(`— ${name}`);

  const rows = [
    ['Form Type', formType],
    ['Name', name],
    ['Email', email],
    ['Company', company],
    ['Phone / WhatsApp', phone],
    ['Service', service],
    ['Package Tier', packageTier],
    ['Budget Range', budget],
    ['Timeline', timeline],
    ['Role / Area of Interest', role],
    ['Location / Timezone', location],
    ['Portfolio / LinkedIn / CV', portfolioUrl],
    ['Message / Details', message],
    ['Source Page', pageUrl],
    ['Submitted At (UTC)', new Date().toISOString()]
  ].filter(([, val]) => Boolean(val));

  const textBody = rows.map(([k, v]) => `${k}: ${v}`).join('\n');
  const htmlRows = rows
    .map(
      ([k, v]) =>
        `<tr><td style="padding:8px 12px;border:1px solid #e2e8f0;font-weight:700;background:#f8fafc;width:190px;vertical-align:top;">${escapeHtml(
          k
        )}</td><td style="padding:8px 12px;border:1px solid #e2e8f0;white-space:pre-wrap;">${escapeHtml(v)}</td></tr>`
    )
    .join('');

  const htmlBody = `
    <div style="font-family:system-ui,-apple-system,sans-serif;color:#111827;max-width:680px;">
      <h2 style="margin:0 0 12px;color:#111827;">${escapeHtml(labels[formType])}</h2>
      <p style="margin:0 0 16px;color:#475569;font-size:14px;">Received via eluxo.co.uk (Shazram Limited).</p>
      <table style="border-collapse:collapse;width:100%;font-size:14px;">${htmlRows}</table>
    </div>
  `;

  try {
    const resendRes = await fetch('https://api.resend.com/emails', {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${resendApiKey}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        from: fromEmail,
        to: toEmail.split(',').map((item) => item.trim()).filter(Boolean),
        reply_to: email,
        subject: subjectParts.join(' '),
        html: htmlBody,
        text: textBody
      })
    });

    if (!resendRes.ok) {
      const errData = await resendRes.json().catch(() => ({}));
      console.error('Resend API error:', resendRes.status, errData);
      return res.status(502).json({
        error: 'We could not deliver your enquiry via the mail provider right now. Please try email or WhatsApp.'
      });
    }

    const successMessages = {
      contact: 'Thank you — your enquiry has been sent. We will reply within one UK working day.',
      quote: 'Thank you — your project quote request has been received. We will review and respond within one UK working day.',
      careers: 'Thank you — your application has been received by our team.',
      newsletter: 'Subscribed — thank you for joining Eluxo practical insights.'
    };

    return res.status(200).json({
      ok: true,
      message: successMessages[formType] || successMessages.contact
    });
  } catch (err) {
    console.error('Unexpected form submission error:', err);
    return res.status(500).json({ error: 'Unexpected server error while sending your message.' });
  }
};
