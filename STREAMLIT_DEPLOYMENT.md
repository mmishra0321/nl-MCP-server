# Streamlit deployment (deprecated)

Production deployment uses **Railway + FastAPI**, not Streamlit Community Cloud.

See **[DEPLOYMENT.md](DEPLOYMENT.md)** for the full Railway plan (env vars, public API URL, verification, and agent integration).

## Local UI only (optional)

To test tools manually on your machine:

```bash
streamlit run app.py
```

Requires `credentials.json` and `token.json` in the project root (from `python auth.py`).
