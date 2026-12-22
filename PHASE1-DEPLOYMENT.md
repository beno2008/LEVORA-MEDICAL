# LEVORA MEDICAL — Phase 1 standalone AI deployment

The standalone PWA now uses a same-origin server endpoint at `/api/levora-ai` for question generation. The API key is never stored in `levora.html`, `pwa/index.html`, the service worker, manifest, localStorage, IndexedDB, or exported backups.

## Recommended deployment: Vercel

1. Deploy this project directory as the Vercel project root.
2. In Vercel Project Settings -> Environment Variables, create:
   - `ANTHROPIC_API_KEY` = your Claude Developer API key (required)
   - `LEVORA_AI_MODEL` = `claude-sonnet-5-6` (optional; this is the default)
   - `LEVORA_AI_MAX_TOKENS` = `8000` (optional)
3. Redeploy after adding/changing environment variables.
4. Open the HTTPS deployment URL. `/` is rewritten to `pwa/index.html`; `/api/levora-ai` stays server-side.
5. If moving from another Levora origin/device, use the existing **Export Full Backup JSON** there, then **Import Backup JSON** here. Do not clear the old browser data until the import has been verified.

## Security design

- The browser sends lecture excerpts to the same-origin `/api/levora-ai` endpoint.
- Only the server function reads `ANTHROPIC_API_KEY` from the host environment.
- The server calls the Claude Messages API with `Authorization: Bearer ...`.
- Responses are `no-store` and the function does not log prompts or keys.
- Cross-origin requests are rejected, request size is capped, and a light per-IP in-memory rate limit is applied.
- No API credential is shipped to the browser or included in Levora backups.

Same-origin checking/rate limiting reduce accidental abuse but are not a complete user-authentication system. For a publicly shared multi-user deployment, add host-level authentication or stronger durable rate limiting before sharing the URL widely.

## Claude Artifacts

Inside Claude Artifacts the app continues to prefer `claude.use('sample')`. It first tries `sample.json()` and, if that fails for a non-permission reason, falls back to the normal text `sample()` call and parses its JSON. The external backend is not used when the Claude capability is present.

## What Phase 1 changes

- Adds a secure standalone question-generation provider.
- Adds real error diagnostics instead of collapsing all chunk errors into “0 valid questions”.
- Generates questions in smaller batches (max 5 per model response), retries a failed batch once, normalizes common JSON variations, rejects malformed questions, removes duplicate question text, and requires the exact requested question count before a quiz can start.
- Does not change the Levora persistent data schema, XP rules, quiz result schema, achievements, navigation, lecture records, backups, or reward keys.

## Not changed in Phase 1

Standalone OCR and AI extraction of learning objectives/terms remain Claude-Artifact-only, exactly as they were before Phase 1. Phase 1 only repairs question generation.

## Estimated operating cost (22 Dec 2026 pricing)

Current Claude Sonnet 5.6 API list price is $2 / 1M input tokens and $10 / 1M output tokens. Levora now asks for at most 5 questions per model response. A rough upper-middle estimate for one full 12,000-character lecture chunk plus five MCQs with Arabic explanations is around 3,000–3,500 input tokens and 1,000–2,000 output tokens, or roughly $0.02–$0.03 per 5-question batch. Actual tokenization and answer length vary.

Approximate personal-use examples using that rough batch estimate:
- Mini / Review (10 questions): about $0.04–$0.06
- Hard (20 questions): about $0.08–$0.12
- Boss Normal (20 questions): about $0.08–$0.12
- Boss Hard (30 questions): about $0.12–$0.18
- Boss Legendary (40 questions): about $0.16–$0.24

These are planning estimates, not guarantees. Shorter excerpts and shorter explanations cost less; retries cost more.

Vercel Hobby is currently $0/month and suitable only for personal/non-commercial use; current included limits are far above a single-user Levora deployment. Vercel Pro is currently $20/month before additional usage. AI API charges are separate from Vercel hosting.
