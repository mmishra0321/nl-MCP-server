import logging
from datetime import datetime

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from mcp_server.auth import get_creds

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)


def append_to_doc(doc_id: str, content: str):
    """Append timestamped content to a Google Doc."""
    try:
        logger.info("Starting append_to_doc for doc_id=%s", doc_id)

        if not doc_id or not content:
            logger.error("Missing doc_id or content")
            return {
                "status": "error",
                "message": "doc_id and content are required",
            }

        creds = get_creds()
        logger.info("Credentials loaded")

        service = build("docs", "v1", credentials=creds)
        logger.info("Google Docs service initialized")

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        formatted_content = f"\n[{timestamp}]\n{content}\n"

        requests = [
            {
                "insertText": {
                    "endOfSegmentLocation": {},
                    "text": formatted_content,
                }
            }
        ]

        try:
            service.documents().batchUpdate(
                documentId=doc_id,
                body={"requests": requests},
            ).execute()

            logger.info("Content appended successfully")

            return {
                "status": "success",
                "message": "Content appended to document",
                "document_id": doc_id,
            }

        except HttpError as e:
            logger.error("Google Docs API error: %s", e)
            return {
                "status": "error",
                "message": "Google Docs API error",
                "details": str(e),
            }

        except Exception as e:
            logger.error("Execution error: %s", e)
            return {
                "status": "error",
                "message": "Failed during API execution",
                "details": str(e),
            }

    except Exception as e:
        logger.error("Unexpected error: %s", e)
        return {
            "status": "error",
            "message": "Unexpected error occurred",
            "details": str(e),
        }
