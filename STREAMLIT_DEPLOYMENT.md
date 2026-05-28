# Streamlit Deployment Plan — nl-mcp-server

This guide deploys the Google Docs + Gmail MCP tools as a **Streamlit web app** on [Streamlit Community Cloud](https://share.streamlit.io).

The FastAPI app (`src/mcp_server/api/server.py`) remains available for Railway deployment (`DEPLOYMENT.md`). Streamlit (`app.py`) imports the same tools from `mcp_server.tools`.

---

## Architecture

```
┌──────────────────────────────────────────────────────────────┐
│  Streamlit Community Cloud                                   │
│  app.py (root) → mcp_server.tools → Google Docs / Gmail      │
│              ↘ mcp_server.auth.google (token / env)          │
│  Secrets: GOOGLE_CREDENTIALS_JSON, GOOGLE_TOKEN_JSON           │
└──────────────────────────────────────────────────────────────┘
```

| Component | Role |
|-----------|------|
| `app.py` | Streamlit UI entrypoint (repo root) |
| `mcp_server/config/deploy.py` | Loads secrets, detects cloud |
| `mcp_server/auth/google.py` | OAuth token from env or `token.json` |
| `mcp_server/tools/` | `append_to_doc`, `create_email_draft` |
| `mcp_server/api/server.py` | Optional REST API (Railway) |

---

## Prerequisites

1. **Local OAuth completed** — `token.json` exists in project root (`python3 auth.py`).
2. **`credentials.json`** — Desktop OAuth client from Google Cloud Console.
3. **Google Cloud**
   - Google Docs API + Gmail API enabled
   - OAuth consent screen in **Testing** with your Gmail under **Test users**
4. **GitHub repo** — code pushed (no secrets in git).

---

## Project layout (Streamlit-relevant)

| Path | Purpose |
|------|---------|
| `app.py` | Streamlit entrypoint (must stay at repo root for Cloud) |
| `auth.py` | Local OAuth CLI |
| `src/mcp_server/` | Application package |
| `.streamlit/config.toml` | App theme and server settings |
| `.streamlit/secrets.toml.example` | Local secrets template |
| `bootstrap.py` | Adds `src/` to path for Streamlit / CLI entrypoints |
| `pyproject.toml` | Package metadata |

---

## Phase 1 — Test locally

### 1. Install dependencies

```bash
cd nl-mcp-server
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Local secrets (optional)

Copy the example and paste your JSON:

```bash
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
```

Edit `.streamlit/secrets.toml` — paste full contents of `credentials.json` and `token.json` (see example file).

Or rely on existing `credentials.json` + `token.json` in the project root (no secrets file needed for local dev).

### 3. Run Streamlit

```bash
streamlit run app.py
```

Open http://localhost:8501 and test both tools.

---

## Phase 2 — Deploy to Streamlit Community Cloud

### Step 1 — Push to GitHub

Ensure these are **not** committed (already in `.gitignore`):

- `credentials.json`
- `token.json`
- `.streamlit/secrets.toml`

```bash
git add app.py auth.py pyproject.toml src/ STREAMLIT_DEPLOYMENT.md .streamlit/
git commit -m "Add Streamlit deployment"
git push origin main
```

### Step 2 — Create the app

1. Go to https://share.streamlit.io
2. **Create app** → connect your GitHub repo
3. **Main file path:** `app.py`
4. **Branch:** `main`
5. **Advanced settings → Python version:** 3.11 (recommended) or 3.9+

### Step 3 — Configure secrets

In the app dashboard → **Settings** → **Secrets**, paste:

```toml
IS_DEPLOYED = "true"

GOOGLE_CREDENTIALS_JSON = '''
PASTE_FULL_credentials.json_CONTENT_HERE
'''

GOOGLE_TOKEN_JSON = '''
PASTE_FULL_token.json_CONTENT_HERE
'''
```

**How to generate the values locally:**

```bash
# Print for copy-paste (do not share these outputs publicly)
cat credentials.json
cat token.json
```

Paste each file’s **entire JSON** between the `'''` delimiters.

### Step 4 — Deploy

Click **Deploy** (or **Reboot app** after saving secrets).

### Step 5 — Verify

1. Sidebar shows **Google credentials configured** (green).
2. **Append to Google Doc** — use a real Doc ID you can edit.
3. **Create Gmail Draft** — check Gmail → Drafts.

---

## Environment variables reference

| Secret / env var | Required on Streamlit | Description |
|------------------|----------------------|-------------|
| `GOOGLE_CREDENTIALS_JSON` | Yes | Full OAuth client JSON (Desktop app) |
| `GOOGLE_TOKEN_JSON` | Yes | Full authorized user token from `auth.py` |
| `IS_DEPLOYED` | Recommended (`true`) | Disables interactive browser OAuth |

`STREAMLIT_SERVER_ENV` is set automatically by Streamlit Cloud and is detected by `deploy_config.py`.

---

## Approval flow

| Environment | Behavior |
|-------------|----------|
| **Local FastAPI** | Terminal prompt: `Approve? (y/n)` |
| **Streamlit** | Button: **Approve & append** / **Approve & create draft** |
| **Railway API** | `AUTO_APPROVE=true` (see `DEPLOYMENT.md`) |

Streamlit implements human-in-the-loop approval in the UI; no terminal input is used.

---

## Token refresh and maintenance

- Google refresh tokens are long-lived; `auth.py` refreshes access tokens automatically.
- If the refresh token is revoked or expires:
  1. Run `python3 auth.py` locally
  2. Update `GOOGLE_TOKEN_JSON` in Streamlit **Secrets**
  3. **Reboot** the app

Streamlit containers are ephemeral; tokens are **not** written to disk in deployed mode.

---

## Security checklist

- [ ] Never commit `credentials.json`, `token.json`, or `.streamlit/secrets.toml`
- [ ] Use a **private** GitHub repo if the app is not for public use
- [ ] Keep OAuth app in **Testing** with only trusted test users
- [ ] Rotate tokens if leaked; update Streamlit secrets immediately
- [ ] Gmail tool creates **drafts only** — still protect secrets

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| Sidebar: **Missing credentials** | Add both secrets in Streamlit dashboard; reboot app |
| `403 access_denied` during local `auth.py` | Add your Gmail under OAuth **Test users** |
| `Missing GOOGLE_TOKEN_JSON` on cloud | Set `GOOGLE_TOKEN_JSON` in secrets; check JSON is valid |
| Doc append fails | Doc ID correct; account has edit access |
| Import errors on deploy | Confirm `requirements.txt` includes `streamlit` |
| App sleeps / times out | Streamlit free tier may idle; rerun after wake |

---

## Optional: REST API + Streamlit UI (hybrid)

If you also want HTTP endpoints for AI agents:

1. Deploy `mcp_server.api.server:app` to Railway (`DEPLOYMENT.md`)
2. Keep Streamlit as UI only, or call the Railway URL from a separate client
3. Do **not** duplicate secrets — API host holds `GOOGLE_*` env vars; Streamlit can hold the same if both are deployed

---

## Quick command reference

```bash
# Local Streamlit
streamlit run app.py

# Local FastAPI
uvicorn mcp_server.api.server:app --reload

# Regenerate token
python auth.py
```

---

## Deployment timeline

| Step | Task | Est. time |
|------|------|-----------|
| 1 | Test `streamlit run app.py` locally | 15 min |
| 2 | Push repo to GitHub | 10 min |
| 3 | Create Streamlit Cloud app | 10 min |
| 4 | Paste secrets + deploy | 15 min |
| 5 | End-to-end tool test | 15 min |

**Total:** ~1 hour
