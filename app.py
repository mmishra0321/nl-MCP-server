"""
Streamlit entrypoint (kept at repo root for Streamlit Community Cloud).
"""
import bootstrap  # noqa: F401 — must run before mcp_server imports

import os

import streamlit as st

from mcp_server.config import (
    credentials_configured,
    is_deployed,
    load_streamlit_secrets,
    materialize_credentials_file,
)
from mcp_server.tools import append_to_doc, create_email_draft

load_streamlit_secrets()
if is_deployed() or os.environ.get("GOOGLE_CREDENTIALS_JSON"):
    os.environ.setdefault("IS_DEPLOYED", "true")
materialize_credentials_file()

st.set_page_config(
    page_title="Google Docs + Gmail MCP",
    page_icon="🚀",
    layout="wide",
)

st.title("Google Docs + Gmail MCP Server")
st.caption("Human-in-the-loop tools: append to Google Docs and create Gmail drafts.")

with st.sidebar:
    st.header("Status")
    if credentials_configured():
        st.success("Google credentials configured")
    else:
        st.error("Missing credentials")
        st.markdown(
            "Set `GOOGLE_CREDENTIALS_JSON` and `GOOGLE_TOKEN_JSON` in "
            "[Streamlit secrets](https://docs.streamlit.io/develop/concepts/connections/secrets-management). "
            "Generate `token.json` locally with `python auth.py`."
        )
    if is_deployed():
        st.info("Running in deployed mode (no browser OAuth)")

tab_doc, tab_email, tab_tools = st.tabs(
    ["Append to Google Doc", "Create Gmail Draft", "Available tools"]
)

with tab_doc:
    st.subheader("append_to_doc")
    doc_id = st.text_input("Google Doc ID", key="doc_id")
    doc_content = st.text_area("Content to append", height=200, key="doc_content")
    st.markdown("**Preview payload**")
    st.json({"doc_id": doc_id, "content": doc_content})

    if st.button("Approve & append to doc", type="primary", key="run_doc"):
        if not credentials_configured():
            st.stop()
        with st.spinner("Appending to document..."):
            result = append_to_doc(doc_id=doc_id, content=doc_content)
        if result.get("status") == "success":
            st.success(result.get("message", "Done"))
        else:
            st.error(result.get("message", "Failed"))
        st.json(result)

with tab_email:
    st.subheader("create_email_draft")
    email_to = st.text_input("To", key="email_to")
    email_subject = st.text_input("Subject", key="email_subject")
    email_body = st.text_area("Body", height=200, key="email_body")
    st.json({"to": email_to, "subject": email_subject, "body": email_body})

    if st.button("Approve & create draft", type="primary", key="run_email"):
        if not credentials_configured():
            st.stop()
        with st.spinner("Creating Gmail draft..."):
            result = create_email_draft(
                to=email_to,
                subject=email_subject,
                body=email_body,
            )
        if result.get("status") == "success":
            st.success(result.get("message", "Done"))
            if result.get("draft_id"):
                st.write(f"Draft ID: `{result['draft_id']}`")
        else:
            st.error(result.get("message", "Failed"))
        st.json(result)

with tab_tools:
    st.subheader("MCP-style tool registry")
    st.json(
        [
            {
                "name": "append_to_doc",
                "description": "Append timestamped content to a Google Doc",
            },
            {
                "name": "create_email_draft",
                "description": "Create a Gmail draft (does not send email)",
            },
        ]
    )
    st.markdown(
        "Production API: deploy FastAPI to Railway — see `DEPLOYMENT.md`. "
        "Local: `PYTHONPATH=src uvicorn mcp_server.api.server:app --reload`"
    )
