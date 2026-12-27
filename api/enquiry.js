// High End Fire — sell / trade-in and vendor-editing enquiry handler
// POST /api/enquiry → emails the enquiry (with photos) via Brevo, with Resend fallback
//
// Replaces FormSubmit.co (8 Dec 2026): its server went down (Cloudflare 521)
// and both forms failed on submit.
//
// JSON body: { fields: {label: value}, subject, autoresponse, attachments: [{name, content(base64)}],
//              part, parts, _honey }
// Photos are sent in parts by the page (Vercel caps a request at 4.5 MB), so one
// submission can arrive as several emails: "(photos 2 of 3)".

import { sendEmail, mailConfigured } from './_mail.js';

const MAX_ATTACH_B64 = 4_300_000;
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

export default async function handler(req, res) {
  if (req.method !== 'POST') return res.status(405).json({ error: 'Method not allowed' });

  const TO_EMAIL = process.env.CONTACT_TO_EMAIL || 'jonathon@highendfire.com.au';
  const FROM_EMAIL = process.env.CONTACT_FROM_EMAIL || 'High End Fire <jonathon@highendfire.com.au>';
  if (!mailConfigured()) return res.status(500).json({ error: 'Email service not configured' });

  let body;
  try {
    body = typeof req.body === 'string' ? JSON.parse(req.body) : req.body;
  } catch {
    return res.status(400).json({ error: 'Invalid request body' });
  }
  body = body || {};

  // Honeypot — silently accept bot submissions
  if (body._honey) return res.status(200).json({ success: true });

  const fields = Object.entries(body.fields && typeof body.fields === 'object' ? body.fields : {})
    .filter(([k, v]) => typeof v === 'string' && v.trim() && !k.startsWith('_'))
    .slice(0, 40)
    .map(([k, v]) => [k.replace(/_/g, ' ').slice(0, 60), v.trim().slice(0, 6000)]);
  const get = (k) => (fields.find(([key]) => key.toLowerCase() === k) || [])[1] || '';
  const name = get('name');
  const email = get('email');
  if (!name || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return res.status(400).json({ error: 'Missing required fields' });

  const attachments = (Array.isArray(body.attachments) ? body.attachments : [])
    .filter((a) => a && typeof a.name === 'string' && typeof a.content === 'string' && /^[A-Za-z0-9+/=]+$/.test(a.content))
    .slice(0, 12)
    .map((a, i) => ({ name: a.name.replace(/[^\w.\- ]/g, '_').slice(-80) || `photo-${i + 1}.jpg`, content: a.content }));
  if (attachments.reduce((n, a) => n + a.content.length, 0) > MAX_ATTACH_B64) return res.status(413).json({ error: 'Photos too large' });

  const part = Math.max(1, parseInt(body.part, 10) || 1);
  const parts = Math.max(part, parseInt(body.parts, 10) || 1);
  const base = (typeof body.subject === 'string' && body.subject.trim().slice(0, 120)) || 'New enquiry — High End Fire';
  const subject = `${base}: ${name}${parts > 1 ? ` (photos ${part} of ${parts})` : ''}`.replace(/[\r\n]+/g, ' ');

  const rows = fields
    .map(([k, v]) => `<tr><td style="padding:8px 12px;border:1px solid #ddd;background:#f6f7f8;font-weight:600;vertical-align:top;white-space:nowrap">${esc(k)}</td><td style="padding:8px 12px;border:1px solid #ddd;white-space:pre-wrap">${esc(v)}</td></tr>`)
    .join('');
  const html = `<div style="font-family:-apple-system,Segoe UI,Arial,sans-serif;font-size:15px;color:#111">
<p style="margin:0 0 12px">${part > 1 ? `More photos from ${esc(name)} (part ${part} of ${parts}).` : `New enquiry from highendfire.com.au. Reply to this email to answer ${esc(name)}.`}</p>
<table style="border-collapse:collapse">${rows}</table>
<p style="margin:12px 0 0;color:#666">${attachments.length} photo(s) attached${parts > 1 ? `, part ${part} of ${parts}` : ''}.</p></div>`;

  try {
    await sendEmail({ from: FROM_EMAIL, to: TO_EMAIL, replyTo: email, subject, html, attachments, ownerInboxFallback: true });
  } catch (err) {
    console.error('enquiry: send failed', err);
    // Keep the enquiry in the function log so it can be recovered if every
    // mail provider is down. Photos are named, not inlined — the payload is huge.
    console.error('CAPTURED_ENQUIRY', JSON.stringify({
      name,
      email,
      subject,
      fields,
      photoCount: attachments.length,
      photoNames: attachments.map((a) => a.name),
      part,
      parts,
    }));
    return res.status(502).json({ error: 'Email send failed' });
  }

  // Thank-you note to the customer (FormSubmit's _autoresponse did this). First part only; never fatal.
  if (part === 1 && typeof body.autoresponse === 'string' && body.autoresponse.trim()) {
    const note = body.autoresponse.trim().slice(0, 1200);
    try {
      await sendEmail({
        from: FROM_EMAIL,
        to: email,
        replyTo: TO_EMAIL,
        subject: 'We got your message — High End Fire',
        html: `<div style="font-family:-apple-system,Segoe UI,Arial,sans-serif;font-size:15px;color:#111"><p>Hi ${esc(name.split(' ')[0])},</p><p>${esc(note)}</p></div>`,
        text: `Hi ${name.split(' ')[0]},\n\n${note}`,
      });
    } catch (err) {
      console.error('enquiry: autoresponse failed', err);
    }
  }

  return res.status(200).json({ success: true });
}
