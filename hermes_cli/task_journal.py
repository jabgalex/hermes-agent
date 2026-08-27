"""Durable, local task journal used for best-effort task recovery.

The journal is deliberately stdlib-only and independent of providers, MCP, and
compression.  It is observability/state support: a journal failure must never
abort the agent loop.
"""
from __future__ import annotations

import json
import os
import re
import threading
import time
import uuid
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Dict, List, Optional

from hermes_constants import get_hermes_home

_SECRET_KEY = re.compile(r"(api[_-]?key|auth|authorization|credential|password|secret|token|cookie|dsn|connection[_-]?string)", re.I)
_SECRET_TEXT = re.compile(
    r"(?i)(bearer\s+|(?:api[_-]?key|token|password|secret|credential)\s*[:=]\s*)([^\s,;\"']+)"
)
_REDACTED = "[REDACTED]"


def _safe(value: Any, key: str = "") -> Any:
    if key and _SECRET_KEY.search(key):
        return _REDACTED
    if isinstance(value, str):
        return _SECRET_TEXT.sub(lambda match: match.group(1) + _REDACTED, value)
    if isinstance(value, dict):
        return {str(k): _safe(v, str(k)) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_safe(v) for v in value]
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return repr(value)


class TaskJournal:
    """Append-only JSONL journal with a materialized task state file."""

    def __init__(self, root: Optional[os.PathLike[str] | str] = None) -> None:
        self.root = Path(root) if root is not None else get_hermes_home() / "tasks"
        self.root.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()

    def _dir(self, task_id: str) -> Path:
        if not task_id or not re.fullmatch(r"[A-Za-z0-9_.:-]+", task_id):
            raise ValueError("task_id must be a non-empty safe identifier")
        path = self.root / task_id
        path.mkdir(parents=True, exist_ok=True)
        path.chmod(0o700)
        return path

    @contextmanager
    def _file_lock(self, directory: Path):
        import fcntl

        lock_path = directory / ".journal.lock"
        with lock_path.open("a+", encoding="utf-8") as lock_stream:
            lock_path.chmod(0o600)
            fcntl.flock(lock_stream.fileno(), fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(lock_stream.fileno(), fcntl.LOCK_UN)

    def _append(self, task_id: str, event: str, **fields: Any) -> Dict[str, Any]:
        with self._lock:
            directory = self._dir(task_id)
            with self._file_lock(directory):
                record = {"event_id": uuid.uuid4().hex, "timestamp": time.time(), "event": event}
                record.update({str(k): _safe(v, str(k)) for k, v in fields.items()})
                with (directory / "journal.jsonl").open("a", encoding="utf-8") as stream:
                    stream.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n")
                    stream.flush()
                    os.fsync(stream.fileno())
                (directory / "journal.jsonl").chmod(0o600)
                state = self.load(task_id, create=False) or {"task_id": task_id}
                state.update({"task_id": task_id, "updated_at": record["timestamp"], "last_event": event})
                if event == "task_started":
                    state.update({"status": "running", "session_id": record.get("session_id"), "objective": record.get("objective")})
                elif event == "checkpoint_created":
                    state["last_checkpoint"] = record.get("step_id")
                elif event in {"task_completed", "task_failed", "task_cancelled", "session_recovered"}:
                    state["status"] = {"task_completed": "completed", "task_failed": "failed", "task_cancelled": "cancelled", "session_recovered": "recovering"}[event]
                if "step_id" in record:
                    state["step_id"] = record["step_id"]
                self._write_state(directory / "task.json", state)
                return record

    @staticmethod
    def _write_state(path: Path, state: Dict[str, Any]) -> None:
        temporary = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
        temporary.write_text(json.dumps(_safe(state), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temporary.chmod(0o600)
        os.replace(temporary, path)

    def start(self, task_id: str, *, session_id: Optional[str] = None, objective: Optional[str] = None) -> Dict[str, Any]:
        return self._append(task_id, "task_started", session_id=session_id, objective=objective)

    def record(self, task_id: str, event: str, **fields: Any) -> Dict[str, Any]:
        return self._append(task_id, event, **fields)

    def checkpoint(self, task_id: str, step_id: str, **fields: Any) -> Dict[str, Any]:
        return self._append(task_id, "checkpoint_created", step_id=step_id, **fields)

    def finish(self, task_id: str, *, status: str, **fields: Any) -> Dict[str, Any]:
        event = {"completed": "task_completed", "failed": "task_failed", "cancelled": "task_cancelled"}.get(status)
        if event is None:
            raise ValueError("status must be completed, failed, or cancelled")
        return self._append(task_id, event, **fields)

    def events(self, task_id: str) -> List[Dict[str, Any]]:
        path = self._dir(task_id) / "journal.jsonl"
        if not path.exists():
            return []
        result: List[Dict[str, Any]] = []
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                result.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        return result

    def load(self, task_id: str, *, create: bool = True) -> Optional[Dict[str, Any]]:
        if not task_id or not re.fullmatch(r"[A-Za-z0-9_.:-]+", task_id):
            raise ValueError("task_id must be a non-empty safe identifier")
        path = self._dir(task_id) / "task.json" if create else self.root / task_id / "task.json"
        if not path.exists():
            return None
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return None

    def recover(self, task_id: str) -> Dict[str, Any]:
        state = self.load(task_id)
        if not state:
            raise FileNotFoundError(task_id)
        if state.get("status") in {"completed", "failed", "cancelled"}:
            return state
        events = self.events(task_id)
        step_id = next((event.get("step_id") for event in reversed(events) if event.get("step_id")), state.get("step_id"))
        self._append(task_id, "session_recovered", step_id=step_id)
        return self.load(task_id) or state
