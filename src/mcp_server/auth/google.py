import json
import os

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

from mcp_server.config.deploy import is_deployed, materialize_credentials_file
from mcp_server.config.paths import CREDENTIALS_PATH, TOKEN_PATH

materialize_credentials_file()

SCOPES = [
    "https://www.googleapis.com/auth/documents",
    "https://www.googleapis.com/auth/gmail.compose",
]


def get_creds():
    creds = None

    env_token = os.environ.get("GOOGLE_TOKEN_JSON")
    if env_token:
        creds = Credentials.from_authorized_user_info(json.loads(env_token), SCOPES)
    elif TOKEN_PATH.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)

    deployed = is_deployed()

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if deployed:
                raise Exception(
                    "Missing GOOGLE_TOKEN_JSON env var or token is totally invalid."
                )

            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS_PATH), SCOPES
            )
            creds = flow.run_local_server(port=0)

        if not deployed:
            TOKEN_PATH.write_text(creds.to_json())

    return creds
