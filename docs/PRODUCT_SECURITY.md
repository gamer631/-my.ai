# Product security checklist
This repository is an MVP, not production-ready.
- Deploy only behind HTTPS, reverse proxy, restrictive CORS, rate limiting and monitoring.
- Set a random high-entropy MYAI_SECRET and never use the development default.
- Configure backups, retention/deletion, privacy policy, abuse response and incident plan.
- Protect account creation against abuse; consider verification and throttling.
- Review model terms, data rights and retention before public launch.
- Uploaded files and retrieval content require malware scanning, size limits, parser isolation and prompt-injection defenses before upload support is enabled.
- Arithmetic helper is limited AST-based arithmetic; never extend to arbitrary eval.
- Cybersecurity capabilities should be authorization-bound, restricted and logged; do not enable intrusive testing on public targets.
