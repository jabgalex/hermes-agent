from hermes_cli import lifecycle
from hermes_cli import plugins
from hermes_cli import task_journal


def test_lifecycle_persists_task_start_and_completion(monkeypatch, tmp_path):
    journal = task_journal.TaskJournal(tmp_path)
    monkeypatch.setattr(task_journal, "TaskJournal", lambda: journal)
    monkeypatch.setattr(plugins, "invoke_hook", lambda *args, **kwargs: [])

    lifecycle.invoke_hook(
        "pre_llm_call",
        task_id="task-hook",
        session_id="session-hook",
        objective="ship safely",
    )
    lifecycle.invoke_hook("on_session_finalize", task_id="task-hook", completed=True)

    assert journal.load("task-hook")["status"] == "completed"
    assert [event["event"] for event in journal.events("task-hook")] == [
        "task_started", "task_completed"
    ]


def test_finalize_session_records_task_completion(monkeypatch, tmp_path):
    journal = task_journal.TaskJournal(tmp_path)
    monkeypatch.setattr(task_journal, "TaskJournal", lambda: journal)
    monkeypatch.setattr(plugins, "invoke_hook", lambda *args, **kwargs: [])
    monkeypatch.setattr(lifecycle, "observe_lifecycle", lambda *args, **kwargs: None, raising=False)

    lifecycle.finalize_session(task_id="task-finalize", completed=True)

    state = journal.load("task-finalize")
    assert state is not None
    assert state["status"] == "completed"


def test_has_hook_advertises_task_journal(monkeypatch):
    monkeypatch.setattr(lifecycle, "_record_task_journal", lambda *args, **kwargs: None)
    monkeypatch.setattr(plugins, "has_hook", lambda *args, **kwargs: False)

    assert lifecycle.has_hook("pre_llm_call") is True
    assert lifecycle.has_hook("on_session_finalize") is True
