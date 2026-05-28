import base64
import logging
from datetime import datetime
from email.mime.text import MIMEText

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from mcp_server.auth import get_creds

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)


def create_message(to: str, subject: str, body: str):
    """Create a base64-encoded email message."""
    message = MIMEText(body)
    message["to"] = to
    message["subject"] = subject
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
    return {"raw": raw}


def create_email_draft(to: str, subject: str, body: str):
    """Create a Gmail draft."""
    try:
        logger.info("Starting create_email_draft")

        if not to or not subject or not body:
            logger.error("Missing required email fields")
            return {
                "status": "error",
                "message": "to, subject, and body are required",
            }

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        formatted_body = f"""
[{timestamp}]

{body}
"""

        creds = get_creds()
        logger.info("Credentials loaded")

        service = build("gmail", "v1", credentials=creds)
        logger.info("Gmail service initialized")

        message = create_message(to, subject, formatted_body)

        try:
            draft = service.users().drafts().create(
                userId="me",
                body={"message": message},
            ).execute()

            logger.info("Email draft created successfully")

            return {
                "status": "success",
                "message": "Draft created",
                "draft_id": draft.get("id"),
            }

        except HttpError as e:
            logger.error("Gmail API error: %s", e)
            return {
                "status": "error",
                "message": "Gmail API error",
                "details": str(e),
            }

        except Exception as e:
            logger.error("Execution error: %s", e)
            return {
                "status": "error",
                "message": "Failed during draft creation",
                "details": str(e),
            }

    except Exception as e:
        logger.error("Unexpected error: %s", e)
        return {
            "status": "error",
            "message": "Unexpected error occurred",
            "details": str(e),
        }
