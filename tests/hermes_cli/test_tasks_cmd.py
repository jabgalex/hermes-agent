import argparse
import json

from hermes_cli.task_journal import TaskJournal
from hermes_cli.tasks_cmd import cmd_tasks


def test_tasks_list_shows_sorted_task_states(tmp_path, capsys):
    journal = TaskJournal(tmp_path)
    journal.start("z-task", objective="last")
    journal.start("a-task", objective="first")
    journal.finish("a-task", status="completed")

    cmd_tasks(argparse.Namespace(tasks_action="list", json=False, root=tmp_path))

    output = capsys.readouterr().out
    assert output.index("a-task") < output.index("z-task")
    assert "completed" in output
    assert "running" in output


def test_tasks_show_json_includes_state_and_events(tmp_path, capsys):
    journal = TaskJournal(tmp_path)
    journal.start("task-show", session_id="session-1", objective="inspect")
    journal.checkpoint("task-show", "step-1", result={"ok": True})

    cmd_tasks(argparse.Namespace(tasks_action="show", task_id="task-show", json=True, root=tmp_path))

    payload = json.loads(capsys.readouterr().out)
    assert payload["task"]["objective"] == "inspect"
    assert payload["events"][-1]["event"] == "checkpoint_created"


def test_tasks_recover_updates_incomplete_task(tmp_path, capsys):
    journal = TaskJournal(tmp_path)
    journal.start("task-recover", objective="continue")
    journal.record("task-recover", "step_started", step_id="step-7")

    rc = cmd_tasks(argparse.Namespace(tasks_action="recover", task_id="task-recover", json=True, root=tmp_path))

    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["status"] == "recovering"
    assert payload["step_id"] == "step-7"


def test_tasks_recover_missing_task_returns_nonzero(tmp_path, capsys):
    rc = cmd_tasks(argparse.Namespace(tasks_action="recover", task_id="missing", json=False, root=tmp_path))

    assert rc == 1
    assert "not found" in capsys.readouterr().err
