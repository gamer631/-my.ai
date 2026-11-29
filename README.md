# MyAI — specialist problem-solving platform
Domains: coding, mathematics, science, research, business, defensive cybersecurity, logic and writing.
## Windows setup
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:MYAI_SECRET="use-a-long-random-secret"
python -m uvicorn api.app:app --host 127.0.0.1 --port 8000
```
Open API docs at http://127.0.0.1:8000/docs. Run frontend: `python -m http.server 5173 --directory frontend` and visit http://127.0.0.1:5173.
Register/login in the UI. Chats and user-owned notes are saved in SQLite. Add private notes to provide lexical retrieval context.
## Optional Ollama model
Install Ollama and pull an appropriate model, then set `MYAI_PROVIDER=ollama` and `MYAI_MODEL` in the environment before running API.
## Tests
`python -m pytest -q`
## Docker
`docker compose up --build` starts local development services. Not a production deployment.
## Security notice
Development MVP only. No rate limiting, password reset, verification, token revocation, full account deletion, vector retrieval, upload parsing or public deployment security review. Keep localhost only until hardening is complete. Set a strong secret and protect stored data.
