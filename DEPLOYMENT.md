# Railway Deployment Plan — nl-mcp-server

Deploy the **FastAPI REST API** (`mcp_server.api.server`) to [Railway](https://railway.app). This is the supported production path for agents, scripts, and remote tool calls.

> **Note:** Streamlit (`app.py`) is optional for **local** UI testing only. Do not deploy Streamlit for production MCP/API use — use Railway + FastAPI instead.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│  Railway                                                         │
│  https://<your-service>.up.railway.app                          │
│                                                                  │
│  uvicorn → mcp_server.api.server (FastAPI)                       │
│         → mcp_server.tools (Docs + Gmail)                        │
│         → mcp_server.auth.google (env-based OAuth token)         │
│                                                                  │
│  Env: GOOGLE_CREDENTIALS_JSON, GOOGLE_TOKEN_JSON, AUTO_APPROVE   │
└─────────────────────────────────────────────────────────────────┘
         ▲
         │  HTTPS (REST, not native MCP transport)
         │
   Your agent / script / HTTP client
```

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/` | GET | Health check |
| `/tools` | GET | List available tools |
| `/append_to_doc` | POST | Append content to a Google Doc |
| `/create_email_draft` | POST | Create a Gmail draft |

Interactive API docs: `https://<your-service>.up.railway.app/docs`

---

## 1. Prerequisites

### Google Cloud

1. Create a project in [Google Cloud Console](https://console.cloud.google.com).
2. Enable **Google Docs API** and **Gmail API**.
3. Configure **OAuth consent screen** (Testing mode is fine for personal use).
4. Add your Gmail under **Test users**.
5. Create **OAuth client ID** → Application type: **Desktop app**.
6. Download `credentials.json` → place in repo root (git-ignored).

### Local OAuth (one time)

```bash
cd nl-mcp-server
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python auth.py
```

This creates `token.json` in the repo root. **Never commit** `credentials.json` or `token.json`.

### Accounts

- [Railway](https://railway.app) account
- GitHub repo connected (recommended): `https://github.com/mmishra0321/nl-MCP-server`

---

## 2. Repo configuration (already in place)

| File | Role |
|------|------|
| `railway.toml` | Start command, health check on `/` |
| `requirements.txt` | Python dependencies (Nixpacks build) |
| `src/mcp_server/api/server.py` | FastAPI app |
| `src/mcp_server/config/deploy.py` | Writes `credentials.json` from env; detects Railway |

**Start command** (from `railway.toml`):

```bash
PYTHONPATH=src uvicorn mcp_server.api.server:app --host 0.0.0.0 --port $PORT
```

**Cloud behavior:**

- `RAILWAY_ENVIRONMENT` is set automatically → no browser OAuth on the server.
- Set `AUTO_APPROVE=true` → skips terminal `y/n` approval (required for API/agents).

---

## 3. Deploy to Railway

### Option A — GitHub (recommended)

1. Go to [Railway Dashboard](https://railway.app/dashboard) → **New Project**.
2. **Deploy from GitHub repo** → select `nl-MCP-server`.
3. Railway detects `railway.toml` and `requirements.txt`.
4. Open the service → **Variables** → add variables from [section 4](#4-required-environment-variables).
5. **Settings → Networking** → **Generate Domain** → copy your public URL  
   Example: `https://nl-mcp-server-production.up.railway.app`
6. Push to `main` to trigger redeploys automatically.

### Option B — Railway CLI

```bash
npm i -g @railway/cli   # or: brew install railway

cd nl-mcp-server
railway login
railway init              # new project, or railway link for existing
railway variables set AUTO_APPROVE=true
railway variables set GOOGLE_CREDENTIALS_JSON="$(cat credentials.json)"
railway variables set GOOGLE_TOKEN_JSON="$(cat token.json)"
railway up
railway domain            # generate public URL if needed
```

---

## 4. Required environment variables

Set these in Railway → **your service** → **Variables**:

| Variable | Required | Value |
|----------|----------|--------|
| `AUTO_APPROVE` | Yes | `true` |
| `GOOGLE_CREDENTIALS_JSON` | Yes | Full JSON from `credentials.json` |
| `GOOGLE_TOKEN_JSON` | Yes | Full JSON from `token.json` |
| `PYTHON_VERSION` | Optional | `3.11.9` (if build needs a pin) |

**Copy values locally:**

```bash
# macOS/Linux — paste output into Railway Variables (raw JSON, one line is fine)
cat credentials.json
cat token.json
```

Railway injects automatically:

| Variable | Purpose |
|----------|---------|
| `PORT` | HTTP port for uvicorn |
| `RAILWAY_ENVIRONMENT` | Marks deployment as non-interactive |

Do **not** commit secrets to GitHub.

---

## 5. Post-deploy verification

Replace `APP` with your Railway domain:

```bash
export APP=https://your-service.up.railway.app

curl -s "$APP/"
# → {"message":"Google MCP Server is running 🚀"}

curl -s "$APP/tools"
# → [{"name":"append_to_doc",...},{"name":"create_email_draft",...}]

curl -s -X POST "$APP/append_to_doc" \
  -H "Content-Type: application/json" \
  -d '{"doc_id":"YOUR_DOC_ID","content":"Hello from Railway"}'

curl -s -X POST "$APP/create_email_draft" \
  -H "Content-Type: application/json" \
  -d '{"to":"you@example.com","subject":"Railway test","body":"Hello"}'
```

View logs:

```bash
railway logs
```

Open Swagger UI in a browser: `https://your-service.up.railway.app/docs`

---

## 6. Using the URL with clients and agents

This server exposes a **REST API**, not the native MCP wire protocol (stdio/SSE). Use the Railway URL as your **API base URL**:

```text
https://your-service.up.railway.app
```

**Examples for integration:**

| Client type | How to connect |
|-------------|----------------|
| **curl / Postman** | `POST $APP/append_to_doc` with JSON body |
| **Custom AI agent** | Register HTTP tools pointing at `$APP/tools` and the POST endpoints |
| **Cursor / Claude MCP panel** | Does **not** accept this URL directly unless you add an MCP adapter; use REST from your agent or run the API locally |

**Tool discovery:**

```bash
curl https://your-service.up.railway.app/tools
```

---

## 7. Token refresh and redeploys

Railway containers are **ephemeral** — the filesystem resets on redeploy.

- `GOOGLE_TOKEN_JSON` in Railway Variables is the source of truth in production.
- Access tokens refresh in memory; refreshed tokens are **not** persisted to disk in cloud mode.
- If auth breaks (revoked refresh token, expired consent):
  1. Run `python auth.py` locally.
  2. Update `GOOGLE_TOKEN_JSON` in Railway Variables.
  3. Redeploy or restart the service.

**Optional (advanced):** attach a [Railway Volume](https://docs.railway.app/guides/volumes) and persist `token.json` at the repo root.

---

## 8. Troubleshooting

| Symptom | Fix |
|---------|-----|
| Build fails | Check `requirements.txt`; set `PYTHON_VERSION=3.11.9` |
| Health check fails | Ensure service listens on `$PORT`; path `/` must return 200 |
| `500` / Google auth errors | Re-verify `GOOGLE_*` JSON in Variables (valid, complete JSON) |
| `403 access_denied` on local `auth.py` | Add Gmail to OAuth **Test users** |
| Doc append fails | Correct Doc ID; account has edit access |
| `User rejected the action` | Set `AUTO_APPROVE=true` on Railway |
| Wrong URL in client | Use Railway domain, not Streamlit `*.streamlit.app` |

---

## 9. Local development (before Railway)

```bash
source venv/bin/activate
export AUTO_APPROVE=false   # optional: test approval prompt
PYTHONPATH=src uvicorn mcp_server.api.server:app --reload
```

- API: http://127.0.0.1:8000  
- Docs: http://127.0.0.1:8000/docs  

Approval prompt appears in the terminal unless `AUTO_APPROVE=true`.

---

## 10. Optional: local Streamlit UI

For manual testing only (not deployed):

```bash
streamlit run app.py
```

Requires local `credentials.json` + `token.json` (or `.streamlit/secrets.toml`). Not used for production API access.

---

## 11. Render (alternative)

`render.yaml` is included for [Render](https://render.com) with the same env vars and start command. Railway is the documented primary target; use one platform, not both, unless you need a backup host.

---

## Quick checklist

- [ ] `credentials.json` and `token.json` created locally via `python auth.py`
- [ ] Railway project linked to GitHub repo
- [ ] Variables: `AUTO_APPROVE`, `GOOGLE_CREDENTIALS_JSON`, `GOOGLE_TOKEN_JSON`
- [ ] Public domain generated
- [ ] `curl $APP/` and `curl $APP/tools` succeed
- [ ] Test `POST /append_to_doc` and `POST /create_email_draft`
- [ ] Save `APP` URL for your agent integration

**Estimated time:** ~30–45 minutes (first deploy).
