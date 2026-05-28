import logging
import os

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from mcp_server.config.deploy import is_deployed, materialize_credentials_file
from mcp_server.tools import append_to_doc, create_email_draft

materialize_credentials_file()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)

app = FastAPI(title="Google MCP Server")


class AppendDocInput(BaseModel):
    doc_id: str
    content: str


class EmailInput(BaseModel):
    to: str
    subject: str
    body: str


def approve(action: str, payload: dict) -> bool:
    """Local manual approval; auto-approve in deployment."""
    if os.getenv("AUTO_APPROVE", "false").lower() == "true" or is_deployed():
        logger.info("%s auto-approved (deployment env)", action)
        return True

    try:
        print("\n-----------------------------")
        print(f"ACTION: {action}")
        print(f"PAYLOAD: {payload}")
        print("-----------------------------")

        decision = input("Approve? (y/n): ").strip().lower()

        if decision == "y":
            logger.info("%s approved", action)
            return True

        logger.warning("%s rejected", action)
        return False

    except Exception as e:
        logger.error("Approval error: %s", e)
        return False


@app.get("/tools")
def list_tools():
    return [
        {
            "name": "append_to_doc",
            "description": "Append content to Google Doc",
        },
        {
            "name": "create_email_draft",
            "description": "Create Gmail draft",
        },
    ]


@app.post("/append_to_doc")
def run_append(data: AppendDocInput):
    try:
        logger.info("Received request for append_to_doc")

        if not approve("append_to_doc", data.model_dump()):
            return {
                "status": "rejected",
                "message": "User rejected the action",
            }

        result = append_to_doc(doc_id=data.doc_id, content=data.content)
        logger.info("append_to_doc executed successfully")
        return result

    except Exception as e:
        logger.error("Error in append_to_doc: %s", e)
        raise HTTPException(status_code=500, detail=str(e)) from e


@app.post("/create_email_draft")
def run_email(data: EmailInput):
    try:
        logger.info("Received request for create_email_draft")

        if not approve("create_email_draft", data.model_dump()):
            return {
                "status": "rejected",
                "message": "User rejected the action",
            }

        result = create_email_draft(
            to=data.to,
            subject=data.subject,
            body=data.body,
        )
        logger.info("create_email_draft executed successfully")
        return result

    except Exception as e:
        logger.error("Error in create_email_draft: %s", e)
        raise HTTPException(status_code=500, detail=str(e)) from e


@app.get("/")
def root():
    return {"message": "Google MCP Server is running 🚀"}
