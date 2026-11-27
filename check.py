"""Run a rollback contract against an isolated working directory."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time


def run(config_path):
    config = json.loads(config_path.read_text(encoding="utf-8"))
    steps = ("baseline", "write", "rollback_read")
    for step in steps:
        args = config[step]
        if not isinstance(args, list) or not args or not all(isinstance(arg, str) for arg in args):
            raise ValueError(f"{step} must contain a command argument list")
    events = []
    with tempfile.TemporaryDirectory(prefix="backread-") as directory:
        for step in steps:
            command = [sys.executable if arg == "{python}" else arg for arg in config[step]]
            start = time.monotonic()
            try:
                result = subprocess.run(command, cwd=config_path.parent,
                    env={**os.environ, "BACKREAD_STATE": directory}, capture_output=True,
                    text=True, timeout=30, encoding="utf-8", errors="replace")
                code, output = result.returncode, (result.stdout + result.stderr).strip()
            except (OSError, subprocess.TimeoutExpired) as exc:
                code, output = 2, str(exc)
            events.append(dict(step=step, code=code, output=output,
                               milliseconds=round((time.monotonic()-start)*1000)))
            if code:
                break
    return {"contract": config_path.name, "passed": all(e["code"] == 0 for e in events), "events": events}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("contract", type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    report = run(args.contract.resolve())
    data = json.dumps(report, indent=2)
    print(data)
    if args.report:
        args.report.write_text(data + "\n", encoding="utf-8")
    sys.exit(0 if report["passed"] else 1)
