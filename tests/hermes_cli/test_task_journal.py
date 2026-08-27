import json
from concurrent.futures import ThreadPoolExecutor

from hermes_cli.task_journal import TaskJournal


def test_journal_records_events_and_redacts_secrets(tmp_path):
    journal = TaskJournal(tmp_path)

    journal.start("task-1", session_id="session-1", objective="build it")
    journal.record("task-1", "tool_called", tool="terminal", token="secret-value")
    journal.checkpoint("task-1", "step-2", result={"ok": True})
    journal.finish("task-1", status="completed")

    events = journal.events("task-1")
    assert [event["event"] for event in events] == [
        "task_started", "tool_called", "checkpoint_created", "task_completed"
    ]
    assert events[1]["token"] == "[REDACTED]"
    assert journal.load("task-1")["status"] == "completed"
    assert journal.load("task-1")["last_checkpoint"] == "step-2"


def test_journal_recovers_incomplete_task_from_last_event(tmp_path):
    journal = TaskJournal(tmp_path)
    journal.start("task-2", session_id="s", objective="continue")
    journal.record("task-2", "step_started", step_id="step-3")

    recovered = journal.recover("task-2")

    assert recovered["status"] == "recovering"
    assert recovered["step_id"] == "step-3"
    assert journal.events("task-2")[-1]["event"] == "session_recovered"


def test_journal_uses_one_json_object_per_line(tmp_path):
    journal = TaskJournal(tmp_path)
    journal.start("task-3", session_id="s", objective="x")

    lines = (tmp_path / "task-3" / "journal.jsonl").read_text().splitlines()

    assert len(lines) == 1
    assert json.loads(lines[0])["event"] == "task_started"


def test_journal_redacts_secret_like_values_embedded_in_text(tmp_path):
    journal = TaskJournal(tmp_path)
    journal.start("task-inline", objective="deploy with token=super-secret-value")
    journal.record("task-inline", "tool_failed", error="Authorization: Bearer super-secret-value")

    raw = (tmp_path / "task-inline" / "journal.jsonl").read_text()

    assert "super-secret-value" not in raw
    assert raw.count("[REDACTED]") >= 2


def test_journal_files_are_private_to_the_process_user(tmp_path):
    journal = TaskJournal(tmp_path)
    journal.start("task-perms", objective="private")

    for path in (tmp_path / "task-perms" / "journal.jsonl", tmp_path / "task-perms" / "task.json"):
        assert path.stat().st_mode & 0o077 == 0


def test_separate_journal_instances_serialize_writes(tmp_path):
    def write_event(index):
        TaskJournal(tmp_path).record("task-concurrent", "tool_called", index=index)

    with ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(write_event, range(40)))

    events = TaskJournal(tmp_path).events("task-concurrent")
    assert len(events) == 40
    assert {event["index"] for event in events} == set(range(40))
