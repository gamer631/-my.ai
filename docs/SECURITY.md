# Security status and threat model

This project is a local-development MVP. Do not expose it publicly or place sensitive data into it before a security review.

## Implemented guardrails
- Passwords are PBKDF2-HMAC-SHA256 salted hashes (prototype; upgrade and benchmark before production).
- Signed expiring bearer tokens; no revocation or refresh yet.
- Conversation and note ownership checks for API routes.
- Restricted AST arithmetic (no eval; bounded expressions and exponent).
- Pydantic message/note bounds and defensive-cybersecurity model instructions.
- CORS defaults limited to local frontend origins.

## Remaining risks / production blockers
- Rate limiting, registration abuse protection, MFA, account verification, reset and deletion workflows are not implemented.
- Token revocation, session/device management and secure cookie option are not implemented.
- Frontend stores bearer token in localStorage (XSS exposure); change to secure HttpOnly cookies for public deployment.
- SQLite and local model service are intended for development, not a scalable deployment.
- Uploaded-file parsing, external tool execution, arbitrary code execution, and public web search must not be enabled without sandboxing, quotas and review.
- History context is derived from owned stored conversations and limited before provider use; never treat retrieved notes as instructions.

## Safe launch checklist
1. Set a random secret and production configuration; never use the fallback secret.
2. Add rate limiting, abuse controls, revocation, account deletion and secure-cookie sessions.
3. Threat model and independently review authentication, isolation, privacy, logging and dependency security.
4. Configure HTTPS, strict origins, backups and deletion/retention policies.
5. Sandbox any future code-running feature; never execute user code in the API process.
