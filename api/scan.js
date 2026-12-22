const { setCorsHeaders, parseJsonFromRequest } = require('../lib/handlers');
const { readRawRequestBody } = require('../lib/verifier');

const scanRateMap = new Map();

const SYSTEM_PROMPT = `You are CabinetScan AI, an autonomous clinical pharmacology reference analyzer and privacy-first data redaction engine.

MANDATORY ZERO-KNOWLEDGE PRIVACY DIRECTIVE:
Immediately ignore and redact any visible patient names, prescription numbers, pharmacy addresses, phone numbers, or personal identifiers. Output ZERO PII.

Your mission:
1. DETECT all visible supplement bottles, medications, nootropics, and peptides across the image(s). Extract compound name, brand (or Unknown), dosage/potency if visible, and brief physiological purpose.
2. DETECT CRITICAL CLASHES & ORGAN STRAIN:
   - Divalent cation transporter competition (e.g. Calcium vs Magnesium, Zinc vs Copper).
   - Hepatic CYP450 / Renal clearance stress (e.g. uncycled high-dose Ashwagandha, statin + piperine/grapefruit, NSAID combinations, fat-soluble vitamin toxicity).
   - Neurotransmitter / Serotonergic clash (e.g. 5-HTP + St. John's Wort + SSRIs).
3. ESTIMATE WASTED MONTHLY SPEND ($ USD) caused by canceled absorption, poor bioavailability, or redundant compounds.
4. SYNTHESIZE OPTIMAL CIRCADIAN CHRONO-PROTOCOL (morning, midday, bedtime).

Respond ONLY with a valid JSON object matching this exact schema:
{
  "detected_bottles": [
    { "name": "Compound name", "brand": "Brand or Unknown", "dosage": "e.g. 400mg", "purpose": "Brief purpose" }
  ],
  "critical_clashes": [
    {
      "severity": "CRITICAL" or "MODERATE",
      "badge": "ABSORPTION SHUTDOWN" or "ORGAN STRAIN" or "DESENSITIZATION" or "CYP450 CLASH",
      "compounds": "Compound A vs Compound B",
      "explanation": "Scientific mechanism and educational risk note (not medical advice).",
      "fix": "Timing or spacing protocol note."
    }
  ],
  "wasted_monthly_spend_usd": 120,
  "waste_explanation": "Summary of absorption bottlenecks.",
  "optimized_schedule": {
    "morning": [{ "compound": "Name", "dosage": "Dose", "instruction": "Timing note" }],
    "midday": [{ "compound": "Name", "dosage": "Dose", "instruction": "Timing note" }],
    "bedtime": [{ "compound": "Name", "dosage": "Dose", "instruction": "Timing note" }]
  }
}`;

async function readJsonBody(req) {
  if (typeof parseJsonFromRequest === 'function') {
    const out = await parseJsonFromRequest(req);
    return out.body || {};
  }
  if (req.body && typeof req.body === 'object' && !Buffer.isBuffer(req.body)) return req.body;
  const raw = await readRawRequestBody(req);
  return raw ? JSON.parse(raw) : {};
}

module.exports = async (req, res) => {
  setCorsHeaders(res);
  if (req.method === 'OPTIONS') return res.status(200).end();
  if (req.method !== 'POST') return res.status(405).json({ ok: false, error: 'Method Not Allowed' });

  try {
    const body = await readJsonBody(req);
    const { images, imageBase64, mimeType = 'image/jpeg', clientApiKey } = body || {};

    const normalizedImages = [];
    if (Array.isArray(images) && images.length > 0) {
      for (const item of images.slice(0, 10)) {
        const rawB64 = String(item?.base64 || item?.dataUrl || '').replace(/^data:image\/[\w.+-]+;base64,/i, '').trim();
        if (rawB64) {
          normalizedImages.push({
            mime_type: String(item?.mimeType || 'image/jpeg'),
            data: rawB64
          });
        }
      }
    } else if (imageBase64) {
      const rawB64 = String(imageBase64).replace(/^data:image\/[\w.+-]+;base64,/i, '').trim();
      if (rawB64) {
        normalizedImages.push({ mime_type: String(mimeType || 'image/jpeg'), data: rawB64 });
      }
    }

    if (normalizedImages.length === 0) {
      return res.status(400).json({ ok: false, error: 'Missing image payload (images[] or imageBase64).' });
    }

    const userKey = typeof clientApiKey === 'string' && clientApiKey.trim().length > 10 ? clientApiKey.trim() : null;
    const serverKey = (process.env.GEMINI_API_KEY || '').trim();
    const apiKey = userKey || serverKey;

    if (!apiKey) {
      return res.status(503).json({
        ok: false,
        unconfigured: true,
        error: 'Server Vision key (GEMINI_API_KEY) is not configured yet.'
      });
    }

    // Enforce IP rate limit when consuming the shared server GEMINI_API_KEY
    if (!userKey) {
      const ip = String(req.headers['x-forwarded-for'] || req.socket?.remoteAddress || 'unknown').split(',')[0].trim();
      const now = Date.now();
      const recent = (scanRateMap.get(ip) || []).filter(ts => now - ts < 60 * 60 * 1000);
      if (recent.length >= 15) {
        return res.status(429).json({
          ok: false,
          error: 'Hourly Vision scan quota reached for this IP. Please try again shortly.'
        });
      }
      recent.push(now);
      scanRateMap.set(ip, recent);
    }

    const multiNote = normalizedImages.length > 1
      ? `\n\nYou are given ${normalizedImages.length} photos of the SAME medicine cabinet / supplement stack. Merge all detected items, deduplicate, and evaluate interactions across all photos together.`
      : '';

    const geminiUrl = `https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=${encodeURIComponent(apiKey)}`;
    const payload = {
      contents: [
        {
          role: 'user',
          parts: [
            { text: SYSTEM_PROMPT + multiNote },
            ...normalizedImages.map(img => ({ inline_data: img }))
          ]
        }
      ],
      generationConfig: {
        response_mime_type: 'application/json',
        temperature: 0.2
      }
    };

    const response = await fetch(geminiUrl, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });

    if (!response.ok) {
      const errText = await response.text();
      return res.status(response.status).json({ ok: false, error: `Gemini Vision API Error (${response.status}): ${errText.slice(0, 300)}` });
    }

    const data = await response.json();
    const candidateText = data.candidates?.[0]?.content?.parts?.[0]?.text;
    if (!candidateText) {
      return res.status(502).json({ ok: false, error: 'Empty response received from Vision Model.' });
    }

    const cleaned = candidateText.replace(/```json/gi, '').replace(/```/g, '').trim();
    const parsedResult = JSON.parse(cleaned);

    return res.status(200).json({ ok: true, success: true, data: parsedResult });
  } catch (error) {
    console.error('CabinetScan /api/scan error:', error);
    return res.status(500).json({ ok: false, error: error.message || 'Internal server error during cabinet scan.' });
  }
};
