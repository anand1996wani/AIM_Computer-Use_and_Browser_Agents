"""Shared JSONL audit trace writer with secret redaction."""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re

REDACTED_KEYS = frozenset({"password", "token", "approval_token", "cookie", "authorization", "api_key", "secret"})
SECRET_PATTERN = re.compile(r"(sk-[A-Za-z0-9_-]{8,}|portal-demo-pass|HUMAN-APPROVED-[A-Za-z0-9-]+)")


def _sanitize(value):
    if isinstance(value, dict):
        cleaned = {}
        for k, v in value.items():
            if k.lower() in REDACTED_KEYS:
                cleaned[k] = "[REDACTED]" if v else None
            else:
                cleaned[k] = _sanitize(v)
        return cleaned
    if isinstance(value, list):
        return [_sanitize(item) for item in value]
    if isinstance(value, str):
        return SECRET_PATTERN.sub("[REDACTED]", value)[:512]
    return value


def event_writer(trace_path, run_id):
    path = Path(trace_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    def emit(event, **fields):
        row = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "pid": os.getpid(),
            "run_id": run_id,
            "event": event,
            **_sanitize(fields),
        }
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(row, sort_keys=True) + "\n")
        return row

    return emit
