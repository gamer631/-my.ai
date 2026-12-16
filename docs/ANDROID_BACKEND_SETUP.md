# Android app: connect to the MyAI API

The Android app talks to this repository's FastAPI backend. It does not contain an AI-provider key or a bundled model. You must deploy the API to a reachable server before remote AI chat can work.

## 1. Run the backend for local testing

From the repository root:

```bash
python -m pip install -r requirements.txt
export MYAI_SECRET="$(python -c 'import secrets; print(secrets.token_urlsafe(48))')"
export MYAI_ENV=development
export MYAI_PROVIDER=demo
python -m uvicorn api.app:app --host 0.0.0.0 --port 8000
```

On Windows PowerShell, set the variables with `$env:MYAI_SECRET`, `$env:MYAI_ENV`, and `$env:MYAI_PROVIDER` before starting Uvicorn.

For a physical Android phone, expose the development server through a trusted HTTPS development tunnel or reverse proxy and enter that HTTPS URL in the app. The Android client deliberately rejects plain HTTP, including private LAN URLs. Do not expose the development server directly to the public internet.

## 2. Configure a real model

The API defaults to `MYAI_PROVIDER=demo`; it returns clearly labeled demo guidance and is not model inference. For an OpenAI-compatible hosted model, set the provider credentials on the API server (never in the Android app):\n\n```bash\nMYAI_PROVIDER=openai\nOPENAI_API_KEY=your-server-side-secret\nOPENAI_MODEL=gpt-4o-mini\n# Optional OpenAI-compatible endpoint override (must be HTTPS)\nOPENAI_BASE_URL=https://api.openai.com/v1/chat/completions\n```\n\nThe backend supports streamed responses through the same provider. Protect the server environment and rotate provider keys if exposed.\n\nFor Ollama, install Ollama on a server that can reach the model and set:

```bash
MYAI_PROVIDER=ollama
MYAI_MODEL=qwen2.5:3b
OLLAMA_URL=http://127.0.0.1:11434/api/chat
```

Keep Ollama bound to a trusted private interface or behind a secured network. Do not expose an unauthenticated Ollama port to the public internet. The Android app calls the MyAI API, not Ollama directly.

## 3. Production deployment requirements

- Deploy the FastAPI app behind HTTPS.
- Set `MYAI_ENV=production` and a unique `MYAI_SECRET` with at least 32 characters.
- Use persistent protected storage for the SQLite database; ephemeral server filesystems will lose accounts and conversations on restart.
- Restrict registration with `MYAI_DISABLE_REGISTER=true` after creating accounts, if appropriate.
- Configure backups, monitoring, request limits, and a trusted model host before public launch. The repository's current API is an MVP and is not a security-audited production service.
- Never put provider keys, server secrets, or signing credentials in the Android app or Git repository.

## 4. Sign in from Android

1. Install the debug APK.
2. Enter the API base URL (without a trailing slash), username, and password.
3. Select **CREATE ACCOUNT** for a new account, or **SIGN IN** for an existing account.
4. Once connected, messages use the authenticated `POST /chat` endpoint. Use **SIGN OUT** to clear the locally stored bearer token.

The app stores the server URL, username, and bearer token in Android app-private preferences. The token is not written to the repository. Android app-private storage is removed when the app is uninstalled or its app data is cleared.

## Current Android limitations

- Voice input is user-initiated and requires an installed Android speech-recognition service. Nepali recognition depends on device/service language support.
- Text-to-speech uses voices installed on the device.
- There is no always-on wake-word listener, background microphone service, accessibility automation, or remote device-control capability.
- Conversation messages are stored by the backend when connected; the current UI's visible message list is session-only and is not yet a conversation-history browser.
- The APK is a debug build. A signed release requires a user-owned signing key and a tested release configuration.
