# MyAI — problem-solving platform MVP
Domains: coding, mathematics, science, research, business and defensive cybersecurity.
## Windows setup
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn api.app:app --host 127.0.0.1 --port 8000
```
Open API docs at http://127.0.0.1:8000/docs. Static frontend: `python -m http.server 5173 --directory frontend`, then http://127.0.0.1:5173.
Register using POST /register in Swagger, login via POST /login, then use Bearer auth for chat. API supports accounts, conversation storage, chat, feedback, domain routing, and a bounded arithmetic helper. The frontend remains a simple UI; authentication interaction is currently done through API docs.
## Model
Default is transparent demo mode. Ollama mode: install Ollama, pull a model appropriate for available RAM, set `MYAI_PROVIDER=ollama` and `MYAI_MODEL` before starting the server.
## Dataset
Phase 1 data generation and split pipeline. Tests: `python -m pytest -q`.
## Security
Do not expose this MVP to the internet without HTTPS, secrets, rate limits, privacy/deletion policy, abuse protection and security review. Not production-ready.
