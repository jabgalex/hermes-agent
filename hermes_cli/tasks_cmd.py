"""CLI commands for inspecting and recovering durable task journals."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from hermes_cli.task_journal import TaskJournal


def _journal(args: Any) -> TaskJournal:
    root = getattr(args, "root", None)
    return TaskJournal(root) if root is not None else TaskJournal()


def _task_ids(root: Path) -> list[str]:
    if not root.exists():
        return []
    return sorted(
        path.name for path in root.iterdir()
        if path.is_dir() and (path / "task.json").is_file()
    )


def _emit(value: Any, as_json: bool) -> None:
    if as_json:
        print(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True))


def cmd_tasks(args: Any) -> int | None:
    """Dispatch ``hermes tasks list|show|recover``."""
    journal = _journal(args)
    action = getattr(args, "tasks_action", None) or "list"
    as_json = bool(getattr(args, "json", False))

    if action == "list":
        rows = []
        for task_id in _task_ids(journal.root):
            state = journal.load(task_id, create=False)
            if state is not None:
                rows.append(state)
        if as_json:
            _emit(rows, True)
            return 0
        if not rows:
            print("No task journal entries found.")
            return 0
        print("TASK ID                 STATUS       UPDATED              OBJECTIVE")
        for state in rows:
            objective = str(state.get("objective") or "").replace("\n", " ")
            print(
                f"{state.get('task_id', '-'):<24} "
                f"{state.get('status', '-'):<12} "
                f"{state.get('updated_at', '-')!s:<20} "
                f"{objective}"
            )
        return 0

    task_id = getattr(args, "task_id", None)
    if not task_id:
        print(f"Usage: hermes tasks {action} TASK_ID", file=sys.stderr)
        return 2

    if action == "show":
        state = journal.load(task_id, create=False)
        if state is None:
            print(f"Task '{task_id}' not found.", file=sys.stderr)
            return 1
        payload = {"task": state, "events": journal.events(task_id)}
        if as_json:
            _emit(payload, True)
        else:
            print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
        return 0

    if action == "recover":
        try:
            state = journal.recover(task_id)
        except FileNotFoundError:
            print(f"Task '{task_id}' not found.", file=sys.stderr)
            return 1
        if as_json:
            _emit(state, True)
        else:
            print(f"Recovered {task_id}: {state.get('status', '-')}")
            if state.get("step_id"):
                print(f"Resume step: {state['step_id']}")
        return 0

    print(f"Unknown tasks action: {action}", file=sys.stderr)
    return 2
