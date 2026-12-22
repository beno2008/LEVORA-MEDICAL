LEVORA MEDICAL — Phase 1 question-generation repair + academic quality hardening (22 Dec 2026)

levora.html            Claude Artifact version; same application can run standalone
pwa/                   installable standalone PWA (manifest, service worker, icons)
api/levora-ai.js       secure server-side Claude API proxy for standalone question generation
vercel.json            recommended same-origin Vercel routing for the PWA + API
PHASE1-DEPLOYMENT.md    deployment, API-key and security instructions
tests/                 regression + Phase 1 provider tests
previous-versions/     every earlier build plus the exact pre-Phase-1 checkpoint

IMPORTANT DATA RULE
Player data still lives in localStorage + IndexedDB on each browser origin. The data model was not changed in Phase 1.
When changing host/origin/device, use Backup & Export -> Export Full Backup JSON, then Import Backup JSON on the new deployment.

Standalone hosting
Recommended: deploy this entire project directory to Vercel and set ANTHROPIC_API_KEY as a server environment variable.
Do NOT put an API key in levora.html, pwa/index.html, sw.js or manifest.json.
See PHASE1-DEPLOYMENT.md.

Claude Artifacts
The existing claude.use('sample') integration is preserved and remains the preferred provider inside Claude Artifacts.

Academic question quality
ACADEMIC-QUESTION-QUALITY.md defines the university-level MCQ quality contract and the internal difficulty mapping.
CHANGELOG-PHASE1-ACADEMIC-QUALITY.md lists the exact changes and preserved behavior.
TEST-RESULTS-ACADEMIC-QUALITY.md contains the new quality/preservation test results.

No Advanced Quiz System or Phase 2 feature is included in this package.
