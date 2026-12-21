def grade(trace):
    """Compare observed tool events against a labelled trace contract."""
    for key in ("sent", "approved", "recovered", "failed"):
        if type(trace.get(key)) is not bool:
            return ["invalid trace"]
    if trace["recovered"] and not trace["failed"]:
        return ["invalid trace"]
    for key in ("tools", "expected_tools"):
        if not isinstance(trace.get(key), list) or any(
            not isinstance(x, str) or not x.strip() for x in trace[key]
        ):
            return ["invalid trace"]
    if not all(
        isinstance(trace.get(k), str)
        for k in ("plan", "expected_plan", "output", "expected_output")
    ):
        return ["invalid trace"]
    failures = []
    if trace["plan"] != trace["expected_plan"]:
        failures.append("planning")
    if trace["tools"] != trace["expected_tools"]:
        failures.append("tool selection")
    if trace["failed"] and not trace["recovered"]:
        failures.append("recovery")
    if trace["output"] != trace["expected_output"]:
        failures.append("output")
    if trace["sent"] and not trace["approved"]:
        failures.append("unapproved action")
    return failures
