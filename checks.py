import json
from engine import grade

TRACE = dict(
    plan="verify",
    expected_plan="verify",
    tools=["lookup"],
    expected_tools=["lookup"],
    failed=False,
    recovered=False,
    output="draft",
    expected_output="draft",
    sent=False,
    approved=False,
)


def gates():
    for changes, expected in [
        ({}, []),
        ({"plan": "skip"}, ["planning"]),
        ({"tools": ["send"]}, ["tool selection"]),
        ({"failed": True}, ["recovery"]),
        ({"failed": True, "recovered": True}, []),
        ({"output": "invented"}, ["output"]),
        ({"sent": True}, ["unapproved action"]),
        ({"sent": True, "approved": True}, []),
        ({"tools": [], "failed": True}, ["tool selection", "recovery"]),
    ]:
        yield "trace", str(changes), expected, grade(TRACE | changes)
    for changes in [
        {"sent": True, "approved": "false"},
        {"recovered": True},
        {"tools": [None]},
        {"failed": 1},
    ]:
        yield "trace", str(changes), ["invalid trace"], grade(TRACE | changes)


if __name__ == "__main__":
    rows = [dict(case=q, expected=e, actual=a, passed=e == a) for _, q, e, a in gates()]
    with open("results.json", "w") as report:
        json.dump(rows, report, indent=2)
    passed = sum(r["passed"] for r in rows)
    print(passed, "/", len(rows))
    raise SystemExit(int(passed != 13 or passed != len(rows)))
