#!/usr/bin/env python3
"""Prove the kit's Go lint configuration (tool-configs/go/.golangci.yml).

    python tests/tool-configs/go/check.py

1. good/ (a small idiomatic module with tests) must pass golangci-lint with zero findings, and deadcode must report
   nothing unreachable from its main package.
2. bad/ (one package per rule) must produce every finding listed in bad/expected.txt, and every fixture folder must
   have at least one expected finding.
3. bad/ag16deadexport/ (its own module) must make deadcode report the exported function that only a test calls.
Exit code 0 when all hold, 1 otherwise. Needs golangci-lint 2.x and deadcode on PATH (README.md).
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONFIG = HERE.parent.parent.parent / "tool-configs" / "go" / ".golangci.yml"
FAILURES: list[str] = []


def run(cmd: list[str], cwd: Path) -> tuple[int, str, str, float]:
    start = time.perf_counter()
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return proc.returncode, proc.stdout, proc.stderr, time.perf_counter() - start


def lint(module: Path) -> tuple[int, list[dict], float]:
    cmd = ["golangci-lint", "run", "-c", str(CONFIG), "--path-mode=abs",
           "--output.json.path=stdout", "--output.text.path=stderr", "./..."]
    code, out, err, seconds = run(cmd, module)
    first = out.splitlines()[0] if out.strip() else ""
    if not first.startswith("{"):
        FAILURES.append(f"golangci-lint gave no JSON in {module.name} (exit {code}):\n{err[-2000:]}")
        return code, [], seconds
    return code, json.loads(first).get("Issues") or [], seconds


def folder(issue: dict, module: Path) -> str:
    return Path(issue["Pos"]["Filename"]).resolve().relative_to(module).parts[0]


def check_good() -> None:
    module = HERE / "good"
    code, issues, seconds = lint(module)
    print(f"good: golangci-lint exit {code}, {len(issues)} findings, {seconds:.1f} s")
    if code != 0 or issues:
        for i in issues:
            FAILURES.append(f"good: unexpected finding {i['Pos']['Filename']}:{i['Pos']['Line']} "
                            f"({i['FromLinter']}) {i['Text']}")
        if not issues:
            FAILURES.append(f"good: golangci-lint exit {code}")
    code, out, err, seconds = run(["deadcode", "./..."], module)
    print(f"good: deadcode exit {code}, {seconds:.1f} s")
    if code != 0 or out.strip() or err.strip():
        FAILURES.append(f"good: deadcode reported:\n{out}{err}")


def check_bad() -> None:
    module = HERE / "bad"
    code, issues, seconds = lint(module)
    print(f"bad: golangci-lint exit {code}, {len(issues)} findings, {seconds:.1f} s")
    expected = []
    for line in (module / "expected.txt").read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            name, linter, text = line.split(" ", 2)
            expected.append((name, linter, text))
    for name, linter, text in expected:
        if not any(folder(i, module) == name and i["FromLinter"] == linter and text in i["Text"] for i in issues):
            FAILURES.append(f"bad/{name}: no {linter} finding containing {text!r}")
    covered = {name for name, _, _ in expected}
    for d in sorted(p for p in module.iterdir() if p.is_dir() and not (p / "go.mod").exists()):
        if d.name not in covered:
            FAILURES.append(f"bad/{d.name}: no line in expected.txt")
    code, out, err, _ = run(["deadcode", "./..."], module / "ag16deadexport")
    if "unreachable func: Goodbye" not in out:
        FAILURES.append(f"bad/ag16deadexport: deadcode did not report Goodbye:\n{out}{err}")


def main() -> int:
    for tool in ("golangci-lint", "deadcode", "go"):
        if not shutil.which(tool):
            print(f"FAIL {tool} not found on PATH (see README.md)")
            return 1
    print(run(["golangci-lint", "--version"], HERE)[1].strip())
    check_good()
    check_bad()
    for failure in FAILURES:
        print("FAIL " + failure)
    print("PASS" if not FAILURES else f"{len(FAILURES)} failure(s)")
    return 0 if not FAILURES else 1


if __name__ == "__main__":
    sys.exit(main())
