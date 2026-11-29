# Security status and threat model
Development/local MVP only. Do not expose it publicly or use sensitive data before an independent review.
## Guardrails
- PBKDF2 salted password hashes; signed expiring bearer tokens.
- User-bound conversation, note and document endpoints.
- Restricted arithmetic AST parser; no eval.
- TXT/Markdown uploads only, UTF-8, max 100 KB; no parser for binary formats.
- Context retrieval from owner-scoped stored notes/documents.
## Risks / production blockers
- No rate limits, registration abuse protection, MFA, reset, verification, account deletion or token revocation.
- Token stored in localStorage; XSS could expose it. Prefer secure HttpOnly cookie sessions before public deployment.
- No upload scanning; text content is untrusted and may contain prompt injection. Retrieval is not instruction authority.
- SQLite and local model service are development-only; no production deployment review.
- No sandboxed code execution. Do not add arbitrary execution tools to the API process.
## Safe launch checklist
1. Random secret and fail-closed production config.
2. Rate limiting, abuse controls, revocation and secure cookie sessions.
3. Independent review of authentication, ownership isolation, privacy and logging.
4. HTTPS, strict origins, backups and deletion/retention policy.
5. Sandboxed execution if ever added; separate unprivileged process and quotas.


## Token logout and revocation

Tokens now include a unique identifier (JTI), and authenticated logout records its expiry in SQLite. The database checks revocation during authenticated requests. Revocation records are retained until expiration; use the pruning helper periodically. This prototype still needs production deployment hardening and review.
