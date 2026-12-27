"""Web app for both tasks. Vercel runs this file; locally use: uvicorn app:app"""

import os
import time
from collections import defaultdict, deque
from pathlib import Path
from uuid import uuid4

# Vercel only allows writes to /tmp. This must be set before a file is opened.
if os.getenv("VERCEL"):
    os.environ.setdefault("DATABASE_PATH", "/tmp/maintenance.db")
    os.environ.setdefault("TOOL_LOG_PATH", "/tmp/execution_logs.jsonl")

from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from common.llm import LLMClient, LLMError
from task1_maintenance_agent.agent import process_complaint
from task1_maintenance_agent.database import list_complaints
from task1_maintenance_agent.models import ComplaintRecord
from task5_tool_calling.llm_handler import run
from task5_tool_calling.logger import ExecutionLog

WEB = Path(__file__).parent / "web"
REQUESTS_PER_MINUTE = 15

app = FastAPI(title="OpsFlo assignment")

_recent_requests: dict[str, deque[float]] = defaultdict(deque)


class ComplaintIn(BaseModel):
    complaint: str


class QueryIn(BaseModel):
    query: str


def limit_rate(request: Request) -> None:
    """Protect the LLM budget. The count is per server instance, which is enough for a demo."""
    caller = request.headers.get("x-real-ip") or (request.client.host if request.client else "")
    recent, now = _recent_requests[caller], time.monotonic()
    while recent and now - recent[0] > 60:
        recent.popleft()
    if len(recent) >= REQUESTS_PER_MINUTE:
        raise HTTPException(429, "Too many requests. Wait a minute and try again.")
    recent.append(now)


@app.post("/api/complaints")
def create_complaint(body: ComplaintIn, request: Request) -> ComplaintRecord:
    limit_rate(request)
    try:
        llm = LLMClient()
    except LLMError:
        llm = None  # Task 1 still works on keyword rules.
    try:
        return process_complaint(body.complaint, llm)
    except ValueError as error:
        raise HTTPException(422, str(error)) from error


@app.get("/api/complaints")
def get_complaints() -> list[ComplaintRecord]:
    return list_complaints()


@app.post("/api/tools")
def call_tools(body: QueryIn, request: Request) -> dict:
    limit_rate(request)
    log = ExecutionLog(uuid4().hex)
    try:
        response = run(body.query, LLMClient(), log)
    except ValueError as error:
        raise HTTPException(422, str(error)) from error
    except LLMError as error:
        log.write("error", message=str(error))
        raise HTTPException(502, "The language model is not available right now.") from error
    return {"response": response.model_dump(), "log": log.entries}


# Mounted last, so the API routes above win over files.
app.mount("/", StaticFiles(directory=WEB, html=True), name="web")
