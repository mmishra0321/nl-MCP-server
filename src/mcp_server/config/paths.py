"""Project paths for credentials and tokens (always at repository root)."""
from pathlib import Path

# src/mcp_server/config/paths.py -> repo root is three levels up
PROJECT_ROOT = Path(__file__).resolve().parents[3]

CREDENTIALS_PATH = PROJECT_ROOT / "credentials.json"
TOKEN_PATH = PROJECT_ROOT / "token.json"
