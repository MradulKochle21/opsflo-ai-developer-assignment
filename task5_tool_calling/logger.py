"""Appends one JSON object per line for every step of a request."""

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_PATH = "logs/execution_logs.jsonl"


class ExecutionLog:
    """The log of one request. All its lines share a request_id."""

    def __init__(self, request_id: str):
        self.request_id = request_id
        self.entries: list[dict] = []
        self._path = Path(os.getenv("TOOL_LOG_PATH") or DEFAULT_PATH)
        self._path.parent.mkdir(parents=True, exist_ok=True)

    def write(self, event: str, **details: Any) -> None:
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
            "request_id": self.request_id,
            "event": event,
            **details,
        }
        self.entries.append(entry)
        with self._path.open("a", encoding="utf-8") as file:
            file.write(json.dumps(entry, ensure_ascii=False) + "\n")
