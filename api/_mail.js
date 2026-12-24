// High End Fire — shared transactional email sender
//
// Primary: Brevo. highendfire.com.au is authenticated there (SPF + DKIM + DMARC),
// so mail sends from a real High End Fire address.
//
// Brevo's API sits behind Cloudflare and does go down (24 Dec 2026: 522/520 on
// api.brevo.com, sell-form enquiries bounced). sendEmail retries retryable
// Brevo failures, then falls back to Resend if RESEND_API_KEY is set.
// Resend's free plan cannot send as highendfire.com.au, so the fallback From
// is onboarding@resend.dev unless RESEND_FROM_EMAIL is set. Reply-To stays
// the customer, so hitting Reply still reaches them.

const BREVO_ENDPOINT = 'https://api.brevo.com/v3/smtp/email';
const RESEND_ENDPOINT = 'https://api.resend.com/emails';
const BREVO_ATTEMPTS = 3;
const ATTEMPT_TIMEOUT_MS = 8000;
const RETRY_DELAYS_MS = [400, 1200];
const RESEND_FALLBACK_FROM = 'High End Fire <onboarding@resend.dev>';

// Accepts either "Name <addr@example.com>" or a bare "addr@example.com"
// so the existing CONTACT_FROM_EMAIL / ORDER_FROM_EMAIL values keep working.
export function parseAddress(value) {
  const raw = String(value || '').trim();
  const angle = raw.match(/^\s*(.*?)\s*<\s*([^>]+?)\s*>\s*$/);
  if (angle) {
    const name = angle[1].replace(/^["']|["']$/g, '').trim();
    return name ? { name, email: angle[2] } : { email: angle[2] };
  }
  return { email: raw };
}

export function mailConfigured() {
  return Boolean((process.env.BREVO_API_KEY || '').trim() || (process.env.RESEND_API_KEY || '').trim());
}

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function isRetryableStatus(status) {
  return status === 408 || status === 429 || status >= 500;
}

function isRetryableError(err) {
  if (!err) return false;
  if (err.name === 'AbortError' || err.name === 'TimeoutError') return true;
  const msg = String(err.message || err);
  if (/Brevo (408|429|5\d\d)\b/.test(msg)) return true;
  if (/fetch failed|network|ECONNRESET|ETIMEDOUT|ENOTFOUND|socket/i.test(msg)) return true;
  return false;
}

async function fetchWithTimeout(url, options, timeoutMs) {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), timeoutMs);
  try {
    return await fetch(url, { ...options, signal: ctrl.signal });
  } finally {
    clearTimeout(timer);
  }
}

async function sendViaBrevo({ to, from, subject, html, text, replyTo, apiKey, attachments }) {
  const key = (apiKey || process.env.BREVO_API_KEY || '').trim();
  if (!key) throw new Error('BREVO_API_KEY not configured');

  const recipients = (Array.isArray(to) ? to : [to])
    .filter(Boolean)
    .map((addr) => parseAddress(addr));

  const payload = {
    sender: parseAddress(from),
    to: recipients,
    subject,
  };
  if (html) payload.htmlContent = html;
  if (text) payload.textContent = text;
  // Brevo requires at least one body; a bare subject would 400.
  if (!html && !text) payload.textContent = subject;
  if (replyTo) payload.replyTo = parseAddress(replyTo);
  // [{ name, content }] with content as base64
  if (attachments && attachments.length) payload.attachment = attachments;

  let lastErr;
  for (let attempt = 1; attempt <= BREVO_ATTEMPTS; attempt++) {
    try {
      const res = await fetchWithTimeout(BREVO_ENDPOINT, {
        method: 'POST',
        headers: {
          'api-key': key,
          'Content-Type': 'application/json',
          Accept: 'application/json',
        },
        body: JSON.stringify(payload),
      }, ATTEMPT_TIMEOUT_MS);

      if (!res.ok) {
        const body = await res.text().catch(() => '');
        const err = new Error(`Brevo ${res.status}: ${body}`);
        if (!isRetryableStatus(res.status) || attempt === BREVO_ATTEMPTS) throw err;
        lastErr = err;
        console.error(`Brevo send attempt ${attempt} failed (${res.status}), retrying`);
        await sleep(RETRY_DELAYS_MS[attempt - 1] || 1200);
        continue;
      }
      return res.json().catch(() => ({}));
    } catch (err) {
      lastErr = err;
      if (!isRetryableError(err) || attempt === BREVO_ATTEMPTS) throw err;
      console.error(`Brevo send attempt ${attempt} failed (${err.message || err}), retrying`);
      await sleep(RETRY_DELAYS_MS[attempt - 1] || 1200);
    }
  }
  throw lastErr;
}

async function postResend(key, payload) {
  const res = await fetchWithTimeout(RESEND_ENDPOINT, {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${key}`,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  }, ATTEMPT_TIMEOUT_MS);
  const body = await res.text().catch(() => '');
  if (!res.ok) throw new Error(`Resend ${res.status}: ${body}`);
  try { return JSON.parse(body); } catch { return {}; }
}

async function sendViaResend({ to, from, subject, html, text, replyTo, attachments, ownerInboxFallback }) {
  const key = (process.env.RESEND_API_KEY || '').trim();
  if (!key) throw new Error('RESEND_API_KEY not configured');

  const recipients = (Array.isArray(to) ? to : [to])
    .filter(Boolean)
    .map((addr) => parseAddress(addr).email);

  const preferredFrom = (process.env.RESEND_FROM_EMAIL || '').trim() || RESEND_FALLBACK_FROM;
  const payload = {
    from: preferredFrom,
    to: recipients,
    subject,
  };
  if (html) payload.html = html;
  if (text) payload.text = text;
  if (!html && !text) payload.text = subject;
  if (replyTo) payload.reply_to = parseAddress(replyTo).email;
  if (attachments && attachments.length) {
    payload.attachments = attachments.map((a) => ({ filename: a.name, content: a.content }));
  }

  try {
    return await postResend(key, payload);
  } catch (err) {
    const msg = String(err.message || err);
    // Unverified Resend accounts can only deliver to the account owner's inbox.
    // The error names that address; use it so the enquiry still reaches Jonathon.
    const own = msg.match(/own email address \(([^)]+)\)/i);
    const ownEmail = own && own[1] ? own[1].trim() : '';
    // Only shop-bound mail is redirected. A customer autoresponse must not land
    // in Jonathon's inbox just because Resend refused the customer's address.
    if (ownerInboxFallback && ownEmail && !recipients.some((addr) => addr.toLowerCase() === ownEmail.toLowerCase())) {
      console.error('Resend test mode: delivering to account inbox', ownEmail);
      return postResend(key, { ...payload, to: [ownEmail] });
    }
    // If a custom From is rejected, retry once with Resend's shared sender.
    if (preferredFrom !== RESEND_FALLBACK_FROM && /Resend 4\d\d/.test(msg)) {
      console.error('Resend rejected From, retrying with onboarding@resend.dev:', msg);
      return postResend(key, { ...payload, from: RESEND_FALLBACK_FROM });
    }
    throw err;
  }
}

export async function sendEmail(opts) {
  const brevoKey = (opts.apiKey || process.env.BREVO_API_KEY || '').trim();
  const resendKey = (process.env.RESEND_API_KEY || '').trim();

  if (brevoKey) {
    try {
      return await sendViaBrevo({ ...opts, apiKey: brevoKey });
    } catch (err) {
      if (!resendKey) throw err;
      console.error('Brevo send failed, falling back to Resend:', err.message || err);
    }
  }

  if (resendKey) return sendViaResend(opts);
  throw new Error('Email service not configured');
}
