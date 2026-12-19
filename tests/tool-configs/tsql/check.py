#!/usr/bin/env python3
"""Proves the kit's SQLFluff configuration for one SQL dialect: good/ passes, each bad/ fixture fails as stated.

    python tests/tool-configs/tsql/check.py                 # T-SQL (this folder)
    python tests/tool-configs/tsql/check.py <fixtures-dir>  # another dialect (tests/tool-configs/postgresql)

The fixtures folder is named after the kit's tool-configs folder (tsql, postgresql). The check copies
tool-configs/<name>/.sqlfluff and the fixtures into a temporary folder and runs sqlfluff there, as the stop hook
does from a project root (SQLFluff reads "templater" only from the folder it runs in or above).
Each bad/*.sql file states on its first line the rule codes it must produce: `-- expect: CODE[, CODE...]`.
The check requires exactly those codes and no other one, so a fixture also proves the configuration is precise.
Needs sqlfluff on PATH. Exit code 0 when everything holds, 1 otherwise.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parents[2]
EXPECT_PREFIX = "-- expect:"


def lint(sqlfluff: str, folder: str, cwd: Path) -> tuple[dict[str, set[str]], float]:
    started = time.perf_counter()
    proc = subprocess.run([sqlfluff, "lint", folder, "--format", "json"], cwd=str(cwd), capture_output=True,
                          text=True, encoding="utf-8", check=False)
    elapsed = time.perf_counter() - started
    if proc.returncode not in (0, 1) or not proc.stdout.strip():
        sys.exit(f"sqlfluff lint {folder} failed (exit {proc.returncode}):\n{proc.stderr}")
    found = {}
    for entry in json.loads(proc.stdout):
        found[Path(entry["filepath"]).as_posix()] = {v["code"] for v in entry["violations"]}
    return found, elapsed


def expected_codes(path: Path) -> set[str] | None:
    first = path.read_text(encoding="utf-8").splitlines()[0]
    if not first.startswith(EXPECT_PREFIX):
        return None
    return {code.strip() for code in first[len(EXPECT_PREFIX):].split(",") if code.strip()}


def main() -> int:
    fixtures = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE
    config = KIT / "tool-configs" / fixtures.name / ".sqlfluff"
    sqlfluff = shutil.which("sqlfluff")
    if not sqlfluff:
        print("sqlfluff not found on PATH (pip install sqlfluff)")
        return 1
    version = subprocess.run([sqlfluff, "--version"], capture_output=True, text=True, check=False).stdout.strip()
    print(f"{version}; config {config.relative_to(KIT).as_posix()}")

    failures = 0
    with tempfile.TemporaryDirectory(prefix="nrx3-sqlfluff-") as tmp:
        root = Path(tmp)
        shutil.copy(config, root / ".sqlfluff")
        shutil.copytree(fixtures / "good", root / "good")
        shutil.copytree(fixtures / "bad", root / "bad")

        good, seconds = lint(sqlfluff, "good", root)
        for name, codes in sorted(good.items()):
            if codes:
                failures += 1
                print(f"FAIL {name}: expected no finding, got {', '.join(sorted(codes))}")
        print(f"good: {len(good)} files linted in {seconds:.2f} s")

        bad, _ = lint(sqlfluff, "bad", root)
        for path in sorted((root / "bad").glob("*.sql")):
            name = path.relative_to(root).as_posix()
            expected, got = expected_codes(path), bad.get(name, set())
            if expected is None:
                failures += 1
                print(f"FAIL {name}: first line must be '{EXPECT_PREFIX} CODE[, CODE...]'")
            elif expected != got:
                failures += 1
                print(f"FAIL {name}: expected {', '.join(sorted(expected))}, got {', '.join(sorted(got)) or 'nothing'}")
            else:
                print(f"ok   {name}: {', '.join(sorted(got))}")

    total = len(good) + len(list((fixtures / "bad").glob("*.sql")))
    print(f"{total - failures} passed, {failures} failed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
