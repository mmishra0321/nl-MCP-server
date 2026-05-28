"""Shared deployment helpers for Railway, Render, and Streamlit Cloud."""
import os

from mcp_server.config.paths import CREDENTIALS_PATH, TOKEN_PATH


def is_deployed() -> bool:
    """True when running in a non-interactive cloud environment."""
    return bool(
        os.environ.get("RENDER")
        or os.environ.get("RAILWAY_ENVIRONMENT")
        or os.environ.get("IS_DEPLOYED", "").lower() in ("1", "true", "yes")
        or os.environ.get("STREAMLIT_SERVER_ENV")
    )


def load_streamlit_secrets() -> None:
    """Copy Streamlit secrets into os.environ for auth and API layers."""
    try:
        import streamlit as st
    except ImportError:
        return

    if not hasattr(st, "secrets"):
        return

    keys = (
        "GOOGLE_CREDENTIALS_JSON",
        "GOOGLE_TOKEN_JSON",
        "IS_DEPLOYED",
        "AUTO_APPROVE",
    )
    try:
        for key in keys:
            try:
                os.environ[key] = str(st.secrets[key])
            except KeyError:
                continue
    except Exception:
        pass


def materialize_credentials_file() -> None:
    """Write credentials.json at project root from GOOGLE_CREDENTIALS_JSON."""
    creds_json = os.environ.get("GOOGLE_CREDENTIALS_JSON")
    if creds_json:
        CREDENTIALS_PATH.write_text(creds_json)


def credentials_configured() -> bool:
    """Whether Google credentials are available via env or local files."""
    if os.environ.get("GOOGLE_TOKEN_JSON") and (
        os.environ.get("GOOGLE_CREDENTIALS_JSON") or CREDENTIALS_PATH.exists()
    ):
        return True
    return TOKEN_PATH.exists() and CREDENTIALS_PATH.exists()
