'use strict';

const MAX_PROMPT_CHARS = 30000;
const WINDOW_MS = 10 * 60 * 1000;
const MAX_REQUESTS_PER_WINDOW = 60;
const buckets = new Map();

const questionSchema = {
  type: 'array',
  minItems: 1,
  maxItems: 5,
  items: {
    type: 'object',
    properties: {
      q: { type: 'string', minLength: 8 },
      o: { type: 'array', minItems: 4, maxItems: 4, items: { type: 'string', minLength: 1 } },
      a: { type: 'integer', minimum: 0, maximum: 3 },
      ex: { type: 'string', minLength: 1 },
      mx: { type: 'string', minLength: 1 }
    },
    required: ['q', 'o', 'a', 'ex', 'mx'],
    additionalProperties: false
  }
};

function json(res, status, body) {
  res.statusCode = status;
  res.setHeader('content-type', 'application/json; charset=utf-8');
  res.setHeader('cache-control', 'no-store');
  res.end(JSON.stringify(body));
}

function sameOrigin(req) {
  const origin = req.headers && req.headers.origin;
  if (!origin) return true;
  try {
    const host = String((req.headers['x-forwarded-host'] || req.headers.host || '')).split(',')[0].trim();
    return new URL(origin).host === host;
  } catch (_) {
    return false;
  }
}

function clientKey(req) {
  return String((req.headers && (req.headers['x-forwarded-for'] || req.headers['x-real-ip'])) || 'unknown').split(',')[0].trim();
}

function rateAllowed(req) {
  const now = Date.now(), key = clientKey(req), old = buckets.get(key);
  if (!old || now - old.start >= WINDOW_MS) {
    buckets.set(key, { start: now, count: 1 });
    return true;
  }
  old.count++;
  return old.count <= MAX_REQUESTS_PER_WINDOW;
}

function bodyOf(req) {
  if (req.body && typeof req.body === 'object') return req.body;
  if (typeof req.body === 'string') {
    try { return JSON.parse(req.body); } catch (_) { return null; }
  }
  return null;
}

module.exports = async function handler(req, res) {
  if (req.method !== 'POST') return json(res, 405, { error: 'POST required.' });
  if (!sameOrigin(req)) return json(res, 403, { error: 'Cross-origin AI requests are not allowed.' });
  if (!rateAllowed(req)) return json(res, 429, { error: 'Too many AI requests. Try again later.' });

  const key = process.env.ANTHROPIC_API_KEY;
  if (!key) return json(res, 503, { error: 'Standalone AI backend is not configured. Set ANTHROPIC_API_KEY on the host.' });

  const body = bodyOf(req);
  const prompt = body && typeof body.prompt === 'string' ? body.prompt.trim() : '';
  if (!prompt) return json(res, 400, { error: 'Missing prompt.' });
  if (prompt.length > MAX_PROMPT_CHARS) return json(res, 413, { error: 'AI request is too large.' });

  const model = process.env.LEVORA_AI_MODEL || 'claude-sonnet-5-6';
  const apiUrl = process.env.ANTHROPIC_API_URL || 'https://api.anthropic.com/v1/messages';
  const maxTokens = Math.max(1024, Math.min(12000, Number(process.env.LEVORA_AI_MAX_TOKENS || 8000) || 8000));

  let upstream;
  try {
    upstream = await fetch(apiUrl, {
      method: 'POST',
      headers: {
        'authorization': `Bearer ${key}`,
        'anthropic-version': '2026-10-21',
        'content-type': 'application/json'
      },
      body: JSON.stringify({
        model,
        max_tokens: maxTokens,
        messages: [{ role: 'user', content: prompt }],
        output_config: {
          format: {
            type: 'json_schema',
            schema: questionSchema
          }
        }
      })
    });
  } catch (e) {
    return json(res, 502, { error: 'Could not reach the AI provider: ' + String(e && e.message || e) });
  }

  let payload = null;
  try { payload = await upstream.json(); } catch (_) {}
  if (!upstream.ok) {
    const detail = payload && payload.error && payload.error.message ? payload.error.message : `HTTP ${upstream.status}`;
    return json(res, 502, { error: 'AI provider error: ' + detail });
  }

  if (!payload || payload.stop_reason !== 'end_turn') {
    return json(res, 502, { error: 'AI response did not finish normally (stop_reason=' + String(payload && payload.stop_reason || 'unknown') + ').' });
  }

  const text = Array.isArray(payload.content)
    ? payload.content.filter(x => x && x.type === 'text' && typeof x.text === 'string').map(x => x.text).join('\n').trim()
    : '';
  if (!text) return json(res, 502, { error: 'AI provider returned no JSON text.' });

  let result;
  try { result = JSON.parse(text); }
  catch (_) { return json(res, 502, { error: 'AI provider returned malformed JSON despite structured output.' }); }

  return json(res, 200, {
    result,
    provider: 'anthropic',
    model,
    usage: payload.usage || null
  });
};

module.exports._test = { questionSchema, sameOrigin, rateAllowed, bodyOf };
