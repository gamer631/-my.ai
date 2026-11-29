# MyAI roadmap
- [x] Dataset pipeline, splits, benchmark leakage safeguards
- [x] FastAPI API and domain routing
- [x] Demo mode and Ollama adapter
- [x] Responsive static frontend
- [x] Basic Markdown lexical retrieval
- [x] Registration and token prototype
- [x] SQLite conversation history and feedback
- [x] Restricted arithmetic helper and tests
- [x] Evaluation checks and user-scoped private notes
- [x] Docker development setup
- [x] Arithmetic parser bounds and security documentation
- [x] User-owned document storage (plain TXT/Markdown, bounded) and lexical chunk retrieval
- [x] Chat list, reopen and owner-scoped deletion endpoints/UI
- [ ] Conversation title improvements and account management
- [x] Basic in-memory per-IP API rate limiting (120 requests/minute; single-process only)\n- [x] Production-mode secret validation\n- [ ] Verification and deletion workflow
- [x] Experimental hashed token/phrase vector ranking blended with lexical retrieval (not pretrained embeddings)
- [x] Bounded PDF/DOCX text ingestion (2 MB upload, 30-page PDF cap)
- [ ] Evaluator and expert-review pipeline
- [ ] LoRA fine tuning and evaluation benchmarks
- [x] Structured domain task planning helpers and heuristic evaluation API
- [ ] Tool orchestration, monitoring and safety policy
- [x] Optional Brave Search provider module (API wiring pending)
- [ ] Rate limiting and production-secret guard API integration
- [ ] Production deployment, incident response and privacy review

- [x] Streaming API and frontend incremental display (basic)

- [x] Persistent owner-scoped knowledge chunk indexing and retrieval endpoint (hashed-vector + lexical ranking; no external embedding required)
