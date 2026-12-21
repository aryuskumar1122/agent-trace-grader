import json, time
from advisor import benchmark
from router import model_id
from pathlib import Path

if __name__ == "__main__":
    start = time.monotonic()
    report = {"model": model_id(), "passed": 0, "completed": 0, "planned": 3}
    try:
        for ok in benchmark():
            report["passed"] += int(ok)
            report["completed"] += 1
    except Exception as exc:
        report["error"] = type(exc).__name__
    report["seconds"] = round(time.monotonic() - start, 2)
    Path("live-report.json").write_text(json.dumps(report, indent=2))
    print(report)
    raise SystemExit(int(report["passed"] != 3))
