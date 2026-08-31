import asyncio
import threading
import unittest

from agent.relay_llm import execute, execute_current, execute_current_async
from agent.whatsapp_llm_budget import (
    WhatsAppLLMBudgetExceeded,
    current_whatsapp_llm_budget,
    ensure_whatsapp_llm_budget,
    whatsapp_llm_budget,
    whatsapp_llm_budget_scope,
)


class WhatsAppLLMBudgetTests(unittest.TestCase):
    def test_hard_two_call_budget_and_one_retry_equivalent(self):
        calls = []
        with whatsapp_llm_budget(2) as budget:
            self.assertEqual(budget.calls, 0)
            execute_current({}, lambda request: calls.append("first") or "ok", name="x", model_name="m")
            execute_current({}, lambda request: calls.append("retry") or "ok", name="x", model_name="m")
            with self.assertRaises(WhatsAppLLMBudgetExceeded):
                execute_current({}, lambda request: calls.append("forbidden") or "ok", name="x", model_name="m")
            self.assertEqual(calls, ["first", "retry"])
            self.assertEqual(budget.calls, 2)

    def test_budget_isolated_and_removed_after_context(self):
        self.assertIsNone(current_whatsapp_llm_budget())
        with whatsapp_llm_budget(2):
            self.assertIsNotNone(current_whatsapp_llm_budget())
        self.assertIsNone(current_whatsapp_llm_budget())

    def test_async_path_shares_same_budget(self):
        async def callback(_request):
            return "ok"

        async def run():
            with whatsapp_llm_budget(2) as budget:
                await execute_current_async({}, callback, name="x", model_name="m")
                await execute_current_async({}, callback, name="x", model_name="m")
                with self.assertRaises(WhatsAppLLMBudgetExceeded):
                    await execute_current_async({}, callback, name="x", model_name="m")
                return budget.calls
        self.assertEqual(asyncio.run(run()), 2)

    def test_without_context_is_unlimited(self):
        calls = []
        for _ in range(3):
            execute_current({}, lambda request: calls.append(1), name="x", model_name="m")
        self.assertEqual(len(calls), 3)

    def test_session_registry_covers_worker_thread(self):
        results = []
        with whatsapp_llm_budget(2, session_id="event-1") as budget:
            def worker():
                results.append(execute(
                    {}, lambda request: "ok", session_id="event-1",
                    name="x", model_name="m"
                ))

            first = threading.Thread(target=worker)
            second = threading.Thread(target=worker)
            first.start(); second.start()
            first.join(); second.join()
            self.assertEqual(results, ["ok", "ok"])
            with self.assertRaises(WhatsAppLLMBudgetExceeded):
                execute_current({}, lambda request: "blocked", name="x", model_name="m")
            self.assertEqual(budget.calls, 2)

    def test_pre_agent_scope_is_reused_and_main_context_cleans_it(self):
        pre = ensure_whatsapp_llm_budget("event-vision")
        with whatsapp_llm_budget_scope("event-vision") as scoped:
            self.assertIs(scoped, pre)
            execute_current({}, lambda request: "ok", name="x", model_name="m")
        with whatsapp_llm_budget(session_id="event-vision") as main:
            self.assertIs(main, pre)
        self.assertIsNone(current_whatsapp_llm_budget())

if __name__ == "__main__":
    unittest.main()
