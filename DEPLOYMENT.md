# Railway Deployment Plan — nl-mcp-server

This document walks through deploying the FastAPI-based MCP server to [Railway](https://railway.app).

## 1. Prerequisites

- `token.json` generated locally via `python auth.py` or `python -c "from mcp_server.auth import get_creds; get_creds()"` (requires `credentials.json` at repo root)
- `credentials.json` present locally
- Both files are git-ignored (see `.gitignore`) — they will be pushed to Railway as **environment variables**, never committed
- A Railway account and either the Railway CLI (`npm i -g @railway/cli`) or access to the Railway dashboard

## 2. Code/config changes (already applied)

### a. Platform-agnostic deployment detection
- `src/mcp_server/auth/google.py` treats `RENDER`, `RAILWAY_ENVIRONMENT`, `STREAMLIT_SERVER_ENV`, or `IS_DEPLOYED` as cloud — no interactive OAuth
- `src/mcp_server/api/server.py` auto-approves when `AUTO_APPROVE=true` or deployed

### b. Railway service config
- `railway.toml` — `uvicorn mcp_server.api.server:app` on `$PORT`, health check on `/`
- `PYTHONPATH=src` in start commands; `bootstrap.py` loads `src/` for `app.py` / `auth.py`

### c. Secrets hygiene
- `.gitignore` already excludes `credentials.json`, `token.json`, and `.env`

## 3. Deploy steps

### Option A — CLI

```bash
railway login
railway init                    # create a new project
railway link                    # if pulling into an existing project
railway variables set AUTO_APPROVE=true
railway variables set GOOGLE_CREDENTIALS_JSON="$(cat credentials.json)"
railway variables set GOOGLE_TOKEN_JSON="$(cat token.json)"
railway up                      # deploy from the local working directory
```

### Option B — Dashboard

1. **New Project** → **Deploy from GitHub repo** → select this repo
2. **Variables** tab → add the three env vars below
3. **Settings → Networking** → **Generate Domain** to get a public `*.up.railway.app` URL
4. Push to `main` (or trigger a redeploy) — Railway auto-builds via Nixpacks using `requirements.txt`

## 4. Required environment variables

| Variable | Value | Notes |
|---|---|---|
| `AUTO_APPROVE` | `true` | Skips the manual y/n approval prompt that exists for local runs |
| `GOOGLE_CREDENTIALS_JSON` | *full contents of `credentials.json`* | Written to repo root on cold start by `mcp_server.config.deploy` |
| `GOOGLE_TOKEN_JSON` | *full contents of `token.json`* | Loaded by `mcp_server.auth.google` — never written to disk in deployed mode |
| `PYTHON_VERSION` | `3.11.9` | Optional — only needed if you don't keep `.python-version` |

`PORT` and `RAILWAY_ENVIRONMENT` are injected automatically by Railway.

## 5. Post-deploy verification

```bash
APP=https://<your-service>.up.railway.app

curl $APP/                     # → {"message":"Google MCP Server is running 🚀"}
curl $APP/tools                # → list of two tools

curl -X POST $APP/append_to_doc \
  -H "Content-Type: application/json" \
  -d '{"doc_id":"<doc-id>","content":"hello from railway"}'

curl -X POST $APP/create_email_draft \
  -H "Content-Type: application/json" \
  -d '{"to":"you@example.com","subject":"test","body":"hi"}'
```

Tail logs with `railway logs` and watch for credential-load issues on cold start.

## 6. Token-refresh consideration

Railway containers are **ephemeral** — each redeploy resets the filesystem. Token refresh only writes to disk locally (`mcp_server/config/paths.py` → repo-root `token.json`), so `GOOGLE_TOKEN_JSON` is the source of truth in the cloud.

- **Simple path**: rely on Google's long-lived refresh token. Re-run `python auth.py` locally and update `GOOGLE_TOKEN_JSON` in Railway when needed
- **Robust path**: attach a Railway Volume and persist `token.json` at the repo root mount

For a hobby/dev MCP server, the simple path is sufficient.

## 7. Optional cleanups

- `render.yaml` can stay (harmless on Railway) or be deleted if you're abandoning Render
- Update `README.md` to reference Railway as the deployment target
