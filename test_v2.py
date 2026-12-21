import unittest
from replay import events, inspect_run, compare, AIMessage, ToolMessage


class Tests(unittest.TestCase):
    def test_langchain(self):
        stream = list(
            events(
                [
                    AIMessage(
                        content="", tool_calls=[dict(name="search", args={}, id="1")]
                    ),
                    ToolMessage(content="found", tool_call_id="1"),
                ]
            )
        )
        self.assertFalse(inspect_run(stream, ["search"]))

    def test_late_approval(self):
        good = [dict(event=x, id="a") for x in ("approve", "send")]
        r = compare([dict(id="1", expected=[], baseline=good, candidate=good[::-1])])
        self.assertEqual(r["regressions"], 1)

    def test_reuse(self):
        self.assertEqual(
            inspect_run(
                [dict(event=x, id="a") for x in ("approve", "send", "send")], []
            ),
            [[2, "unapproved send"]],
        )

    def test_missing(self):
        self.assertEqual(
            inspect_run([dict(event="call", id="a", name="a")], ["a"]),
            [[0, "missing result"]],
        )
