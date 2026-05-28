# 🚀 Google Docs + Gmail MCP Server

A lightweight MCP-style server that integrates with Google Docs and Gmail.

This project demonstrates how to build **structured AI tool interfaces with approval gating**, inspired by the Model Context Protocol (MCP).

---

## ✨ Features

- 📄 Append structured content to Google Docs  
- 📧 Create Gmail drafts  
- 🔐 OAuth-based Google authentication  
- 🧠 MCP-style tool interface  
- ✅ Human-in-the-loop approval before execution  
- 🧩 Modular and extensible design  

---

## Deploy to Railway (production)

Full step-by-step guide: **[DEPLOYMENT.md](DEPLOYMENT.md)**

1. Run `python auth.py` locally → get `token.json`
2. Deploy repo to Railway from GitHub
3. Set `AUTO_APPROVE`, `GOOGLE_CREDENTIALS_JSON`, `GOOGLE_TOKEN_JSON`
4. Generate a public domain → use as your API base URL:

   `https://<your-service>.up.railway.app`

5. Call tools:

   - `GET /tools`
   - `POST /append_to_doc`
   - `POST /create_email_draft`

---

## How to Use in Your Project

1. Run the API locally:

   ```bash
   PYTHONPATH=src uvicorn mcp_server.api.server:app --reload
   ```

2. Call tools via HTTP (same paths as production).

3. Point your agent or scripts at the Railway base URL after deploy.

---
## 📁 Project Structure


```
nl-mcp-server/
├── app.py                      # Streamlit UI entrypoint
├── auth.py                     # OAuth CLI entrypoint
├── bootstrap.py                # Adds src/ to PYTHONPATH for entrypoints
├── pyproject.toml
├── requirements.txt
├── railway.toml / render.yaml
├── .streamlit/
├── credentials.json            # not committed (repo root)
├── token.json                  # not committed (repo root)
├── DEPLOYMENT.md              # Railway deployment (primary)
└── src/
    └── mcp_server/
        ├── api/
        │   └── server.py       # FastAPI REST API
        ├── auth/
        │   └── google.py       # Google OAuth
        ├── config/
        │   ├── deploy.py       # Cloud env / credentials materialization
        │   └── paths.py        # Project root paths
        └── tools/
            ├── docs.py         # append_to_doc
            └── gmail.py        # create_email_draft
```

---

## ⚙️ Setup

### 1. Clone the repository

```bash
git clone https://github.com/mmishra0321/nl-MCP-server.git
cd nl-MCP-server
```

### 2. Create virtual environment

```
python3 -m venv venv
source venv/bin/activate
```

###  3. Install dependencies

```
pip install -r requirements.txt
```

### 4. 🔑 Google API Setup

1. Go to Google Cloud Console
2. Create a new project
3. Enable:

   * Google Docs API
   * Gmail API
4. Configure OAuth Consent Screen
5. Create OAuth Credentials (Desktop App)
6. Download `credentials.json`
7. Place it in project root

---

### 5. 🔐 Run OAuth

```
python auth.py
```
- Opens browser for login
- Generates token.json

### 6. ▶️ Run API locally

```bash
PYTHONPATH=src uvicorn mcp_server.api.server:app --reload
```

- API: http://127.0.0.1:8000  
- Interactive docs: http://127.0.0.1:8000/docs  

### 7. ▶️ Deploy to Railway

See **[DEPLOYMENT.md](DEPLOYMENT.md)** for GitHub deploy, environment variables, and post-deploy `curl` tests.

### Optional — local Streamlit UI

```bash
streamlit run app.py
```

For manual testing only; production uses the Railway FastAPI URL.


## 🧪 How to Test

### Append to Google Doc

Endpoint: `POST /append_to_doc`

Example:

```json
{
  "doc_id": "YOUR_DOC_ID",
  "content": "Hello from MCP 🚀"
}
```

---

### Create Email Draft

Endpoint: `POST /create_email_draft`

Example:

```json
{
  "to": "test@example.com",
  "subject": "Test Draft",
  "body": "This is a test email"
}
```


### 🔄 Workflow

```
Request → Approval → Tool Execution → Response
```

- Every action requires manual approval
- Ensures safe and controlled execution

### ⚠️ Important Notes

Do NOT commit:
- credentials.json
- token.json

Local runs: approval prompt in terminal (`y/n`)
Railway: set `AUTO_APPROVE=true` (see DEPLOYMENT.md)

---

## ⚠️ Approval Flow

Every action requires manual approval in terminal:

```
ACTION: append_to_doc
PAYLOAD: {...}
Approve? (y/n):
```

Type:

```
y
```

---

## 🧠 MCP Design

This project demonstrates:

* Structured tool calls
* Separation of generation and execution
* Human approval before tool execution

---

## ❗ Notes

* No emails are sent automatically (draft only)
* Google Doc must have edit access
* Token is stored locally


---

## 📄 License

Apache License
