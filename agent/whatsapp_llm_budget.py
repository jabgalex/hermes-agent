"""Hard per-event LLM budget for WhatsApp turns.

The budget is carried by a ContextVar so every synchronous/asynchronous Relay
path in the same event shares one atomic counter, including auxiliary calls.
"""
from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field
from threading import Lock
from typing import Iterator


class WhatsAppLLMBudgetExceeded(RuntimeError):
    """Raised before a physical provider attempt exceeds the event budget."""


@dataclass
class _Budget:
    max_calls: int
    calls: int = 0
    lock: Lock = field(default_factory=Lock, repr=False)

    def consume(self) -> int:
        with self.lock:
            if self.calls >= self.max_calls:
                raise WhatsAppLLMBudgetExceeded(
                    f"WhatsApp event LLM budget exhausted ({self.max_calls} calls)"
                )
            self.calls += 1
            return self.calls


_current_budget: ContextVar[_Budget | None] = ContextVar(
    "hermes_whatsapp_llm_budget", default=None
)
_registry_lock = Lock()
_budgets_by_session: dict[str, _Budget] = {}


@contextmanager
def whatsapp_llm_budget(
    max_calls: int = 2, *, session_id: str | None = None
) -> Iterator[_Budget]:
    """Install a hard budget for the current WhatsApp event."""
    if max_calls < 1:
        raise ValueError("max_calls must be positive")
    budget = None
    if session_id:
        with _registry_lock:
            budget = _budgets_by_session.get(session_id)
    if budget is None:
        budget = _Budget(max_calls=max_calls)
        if session_id:
            with _registry_lock:
                _budgets_by_session[session_id] = budget
    token = _current_budget.set(budget)
    try:
        yield budget
    finally:
        _current_budget.reset(token)
        if session_id:
            with _registry_lock:
                if _budgets_by_session.get(session_id) is budget:
                    _budgets_by_session.pop(session_id, None)


def ensure_whatsapp_llm_budget(session_id: str, max_calls: int = 2) -> _Budget:
    """Create/preserve an event budget before pre-agent enrichment."""
    if not session_id:
        raise ValueError("session_id is required")
    with _registry_lock:
        budget = _budgets_by_session.get(session_id)
        if budget is None:
            budget = _Budget(max_calls=max_calls)
            _budgets_by_session[session_id] = budget
        return budget


@contextmanager
def whatsapp_llm_budget_scope(session_id: str) -> Iterator[_Budget]:
    """Bind an already-registered event budget without owning its cleanup."""
    budget = ensure_whatsapp_llm_budget(session_id)
    token = _current_budget.set(budget)
    try:
        yield budget
    finally:
        _current_budget.reset(token)


def consume_whatsapp_llm_call(session_id: str | None = None) -> int | None:
    """Reserve one physical provider attempt, or no-op outside WhatsApp."""
    budget = _current_budget.get()
    if budget is None and session_id:
        with _registry_lock:
            budget = _budgets_by_session.get(session_id)
    return budget.consume() if budget is not None else None


def current_whatsapp_llm_budget() -> _Budget | None:
    return _current_budget.get()
