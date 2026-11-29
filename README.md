# MyAI — Phase 1 + AI Engine MVP
A zero-cost-first specialist problem-solving platform starter for coding, mathematics, science, research, business and cybersecurity.

## Windows quick start
1. Install Python 3.11+.
2. Clone: `git clone https://github.com/gamer631/-my.ai.git` and `cd -my.ai`.
3. Create environment: `py -3.11 -m venv .venv`, then activate with `.venv\\Scripts\\Activate.ps1`.
4. Install: `python -m pip install -r requirements.txt`.
5. Start API: `python -m uvicorn api.app:app --host 127.0.0.1 --port 8000`.
6. In a second terminal start web: `python -m http.server 5173 --directory frontend`.
7. Open http://127.0.0.1:5173 .

The API starts in offline demo mode and does not require a provider key. Demo mode is not a generative AI model. Optional local inference: install Ollama, pull a suitable model (for example `ollama pull qwen2.5:3b` if your hardware can handle it), set `MYAI_PROVIDER=ollama`, set `MYAI_MODEL`, then restart API. Model performance and RAM requirements vary; this small local model may run slowly on CPU.
API docs: http://127.0.0.1:8000/docs
Phase 1 dataset commands: `python -m myai.cli generate --count 500 --out data/raw/tasks.jsonl`; `python -m myai.cli prepare --input data/raw/tasks.jsonl`; `python -m myai.cli verify`.
Tests: `python -m pytest -q`.
Knowledge retrieval MVP searches Markdown files in `knowledge/`; add notes there. No file-upload endpoint is enabled.
Security note: keep the API bound to localhost for development. Before public exposure, implement authentication, rate limits, abuse controls, privacy handling, security review and deployment hardening. The cybersecurity assistant is educational and defensive; only test systems with explicit authorization.
