"""Offline tests. Pass the patched Strata Control directory as the only argument."""
import copy
from pathlib import Path
import sys
import unittest


class ToolGuidance(unittest.TestCase):
    def setUp(self):
        self.request = {
            "model": "qwen4-35b-strata",
            "tools": [{"type": "function", "function": {"name": "status", "parameters": {"type": "object"}}}],
            "messages": [{"role": "user", "content": "Check status"}],
        }

    def check_policy(self, expected):
        original = copy.deepcopy(self.request)
        messages, _, _ = frontend.openai_to_messages(self.request)
        policy = {"role": "system", "content": frontend.DEFAULT_TOOL_GUIDANCE}
        self.assertEqual(messages.count(policy), int(expected))
        if expected:
            self.assertEqual(messages[0], policy)
        self.assertEqual(self.request, original)

    def test_automatic_tools(self):
        self.check_policy(True)
        self.request["messages"].extend([
            {"role": "assistant", "tool_calls": [{"id": "a", "function": {"name": "status", "arguments": "{}"}}]},
            {"role": "tool", "tool_call_id": "a", "content": "Success"},
            {"role": "user", "content": "Explain the result"},
        ])
        for choice in ("auto", {"type": "auto"}):
            self.request["tool_choice"] = choice
            self.check_policy(True)

    def test_explicit_policy(self):
        for role in ("system", "developer"):
            for index in (0, 1):
                with self.subTest(role=role, index=index):
                    self.request["messages"].insert(index, {"role": role, "content": "Use client policy"})
                    self.check_policy(False)
                    self.request["messages"].pop(index)

    def test_other_requests(self):
        for choice in ("none", {"type": "none"}, "required", {"type": "function", "function": {"name": "status"}}):
            self.request["tool_choice"] = choice
            self.check_policy(False)
        self.request.pop("tool_choice")
        self.request["model"] = "another-model"
        self.check_policy(False)
        self.request["model"] = "qwen4-35b-strata"
        self.request.pop("tools")
        self.check_policy(False)


if __name__ == "__main__":
    sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
    from serve import frontend
    unittest.main(argv=sys.argv[:1])
