"""Offline regression check. Pass the Strata Control directory and Qwen4 chat template."""
import json
from pathlib import Path
import sys
import unittest


class ToolRoundTrip(unittest.TestCase):
    def test_xml_complete_and_streamed(self):
        schema = {"name": "configure", "parameters": {"properties": {
            "active": {"type": "boolean"}, "label": {"type": "string"},
        }}}
        for token, expected in (("False", False), ("True", True), ("true", True),
                                ('"False"', False), ("no", "no")):
            text = ("<tool_call>\n<function=configure>\n<parameter=active>\n"
                    + token + "\n</parameter>\n<parameter=label>\nFalse\n</parameter>\n"
                    "<parameter=unknown>\nFalse\n</parameter>\n</function>\n</tool_call>")
            for step in (1, 9, len(text)):
                for stream in (False, True):
                    with self.subTest(token=token, step=step, stream=stream):
                        parser = frontend.OutputParser(thinking=False, tools=[schema], stream_tools=stream)
                        events = []
                        for i in range(0, len(text), step):
                            events.extend(parser.feed(text[i:i + step]))
                        events.extend(parser.finish())
                        call, = [event.call for event in events if event.kind == "tool_call"]
                        self.assertEqual(call.arguments, {"active": expected, "label": "False", "unknown": "False"})
                        self.assertIs(type(call.arguments["active"]), type(expected))
                        if stream:
                            raw = "".join(e.text for e in events if e.kind == "tool_args")
                            self.assertEqual(json.loads(raw), call.arguments)

    def test_json_call(self):
        schema = {"parameters": {"properties": {"active": {"type": "boolean"}}}}
        body = '{"name":"configure","arguments":{"active":"False","label":"True"}}'
        call = frontend.json_tool_call(body, {"configure": schema})
        self.assertIs(call.arguments["active"], False)
        self.assertEqual(call.arguments["label"], "True")

    def test_parallel_results(self):
        calls = [{"id": key, "function": {"name": key, "arguments": "{}"}} for key in ("a", "b")]
        messages = [{"role": "user", "content": "Check both"},
                    {"role": "assistant", "content": "", "tool_calls": calls},
                    {"role": "tool", "tool_call_id": "b", "content": "SECOND_RESULT"},
                    {"role": "tool", "tool_call_id": "a", "content": "FIRST_RESULT"}]
        template = frontend.ChatTemplate(template_path)
        for key, sorted_results in (("a", True), ("unknown", False)):
            messages[-1]["tool_call_id"] = key
            history, tools, kwargs = frontend.openai_to_messages({"messages": messages})
            prompt = template.render(history, tools=tools, **kwargs)
            self.assertEqual(prompt.index("FIRST_RESULT") < prompt.index("SECOND_RESULT"), sorted_results)


if __name__ == "__main__":
    control, template_path = sys.argv[1:]
    sys.path.insert(0, str(Path(control).resolve()))
    from serve import frontend
    unittest.main(argv=sys.argv[:1])
