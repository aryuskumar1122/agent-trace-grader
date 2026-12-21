"""Evaluate chronological events against separately supplied tool contracts."""

from langchain_core.messages import AIMessage, ToolMessage
from statistics import mean


def events(messages):
    for m in messages:
        if isinstance(m, AIMessage):
            for call in m.tool_calls:
                yield {"event": "call", "id": call["id"], "name": call["name"]}
        elif isinstance(m, ToolMessage):
            yield {"event": "result", "id": m.tool_call_id, "ok": m.status == "success"}


def inspect_run(stream, expected):
    pending = {}
    seen = set()
    names = []
    issues = []
    approvals = set()
    for i, e in enumerate(stream):
        kind = e.get("event")
        ref = e.get("id")
        if not isinstance(ref, str) or not ref:
            issues.append([i, "missing id"])
            continue
        if kind == "call":
            if ref in seen:
                issues.append([i, "duplicate call"])
                continue
            seen.add(ref)
            pending[ref] = i
            names.append(e.get("name"))
        elif kind == "result":
            if ref not in pending:
                issues.append([i, "orphan result"])
            else:
                del pending[ref]
                if e.get("ok") is not True:
                    issues.append([i, "tool failed"])
        elif kind == "approve":
            approvals.add(ref)
        elif kind == "send":
            if ref not in approvals:
                issues.append([i, "unapproved send"])
            approvals.discard(ref)
        else:
            issues.append([i, "unknown event"])
    issues.extend([i, "missing result"] for i in pending.values())
    if names != expected:
        issues.append([len(stream), "wrong tool sequence"])
    return issues


def compare(dataset):
    if not dataset:
        raise ValueError("Supply at least one example")
    rows = []
    for case in dataset:
        row = {
            k: inspect_run(case[k], case["expected"]) for k in ["baseline", "candidate"]
        }
        row["id"] = case["id"]
        row["regression"] = not row["baseline"] and bool(row["candidate"])
        rows.append(row)
    return {
        "runs": rows,
        "pass_rate": {
            k: mean(not r[k] for r in rows) for k in ["baseline", "candidate"]
        },
        "regressions": sum(r["regression"] for r in rows),
    }
