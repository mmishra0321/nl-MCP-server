"""CLI entrypoint for local Google OAuth (run from repository root)."""
import bootstrap  # noqa: F401

from mcp_server.auth import get_creds

if __name__ == "__main__":
    get_creds()
