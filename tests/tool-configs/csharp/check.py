#!/usr/bin/env python3
"""Prove tool-configs/csharp: the good set builds with zero findings, every bad file fails with its rule.

    python tests/tool-configs/csharp/check.py           # from the kit root
    python tests/tool-configs/csharp/check.py --keep    # keep the scratch copy to inspect it

The script copies good/ and bad/ to a scratch folder, puts the kit's C# configuration files at the root of each
(the way the installer puts them at a project's root), then:
1. good/: `dotnet build` must succeed with no warning and no error, `dotnet format --verify-no-changes` must change
   nothing, and `dotnet test` must pass;
2. bad/: `dotnet build` must fail, and each .cs file must produce every rule ID its first line lists:
   `// Expect: ID[, ID] (kit rule)` from `dotnet build`, `// Expect (dotnet format): ID (kit rule)` from
   `dotnet format --verify-no-changes` (for the few IDE rules the build does not run). Other findings in the same
   file are printed, not counted.
Exit code 0 when everything holds, 1 otherwise.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent.parent.parent
CONFIGS = KIT / "tool-configs" / "csharp"
CONFIG_FILES = [".editorconfig", ".globalconfig", "nrx3-tests.globalconfig", "Directory.Build.props",
                "Directory.Build.targets"]
DIAGNOSTIC = re.compile(r"(?P<file>[^\\/(]+\.cs)\(\d+,\d+\): (?P<level>error|warning) (?P<id>[A-Za-z]+\d+):")
EXPECT = re.compile(r"^//\s*Expect(?P<format>\s*\(dotnet format\))?:\s*(?P<ids>[A-Za-z0-9, ]+?)\s*(\(|$)")


def run(cmd: list[str], cwd: Path) -> tuple[int, str, float]:
    start = time.perf_counter()
    proc = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, encoding="utf-8", errors="replace")
    return proc.returncode, proc.stdout + proc.stderr, time.perf_counter() - start


def prepare(name: str, scratch: Path) -> Path:
    target = scratch / name
    shutil.copytree(HERE / name, target, ignore=shutil.ignore_patterns("bin", "obj"))
    for config in CONFIG_FILES:
        shutil.copy2(CONFIGS / config, target / config)
    return target


def diagnostics(output: str) -> dict[str, set[str]]:
    found: dict[str, set[str]] = {}
    for match in DIAGNOSTIC.finditer(output):
        found.setdefault(match.group("file"), set()).add(match.group("id"))
    return found


def check_good(root: Path, failures: list[str]) -> None:
    solution = "Good.slnx"
    code, out, seconds = run(["dotnet", "build", solution], root)
    found = diagnostics(out)
    print(f"good: dotnet build exit {code}, {sum(len(v) for v in found.values())} findings, {seconds:.1f} s "
          "(first build, restore included)")
    if code != 0 or found:
        failures.append("good: dotnet build is not clean:\n" + "\n".join(
            line for line in out.splitlines() if ": error " in line or ": warning " in line))
    run(["dotnet", "build", solution, "--no-restore"], root)
    code, out, seconds = run(["dotnet", "build", solution, "--no-restore", "--no-incremental"], root)
    print(f"good: dotnet build --no-incremental (warm) exit {code}, {seconds:.1f} s")
    code, out, seconds = run(["dotnet", "format", solution, "--verify-no-changes"], root)
    print(f"good: dotnet format --verify-no-changes exit {code}, {seconds:.1f} s")
    if code != 0:
        failures.append("good: dotnet format would change files:\n" + out)
    code, out, seconds = run(["dotnet", "test", solution, "--no-build"], root)
    print(f"good: dotnet test exit {code}, {seconds:.1f} s")
    if code != 0:
        failures.append("good: dotnet test failed:\n" + out[-3000:])


def check_bad(root: Path, failures: list[str]) -> int:
    code, out, seconds = run(["dotnet", "build", "Bad.slnx"], root)
    print(f"bad: dotnet build exit {code}, {seconds:.1f} s")
    if code == 0:
        failures.append("bad: dotnet build succeeded; it must fail")
    found = diagnostics(out)
    code, out, seconds = run(["dotnet", "format", "Bad.slnx", "--verify-no-changes", "--no-restore"], root)
    print(f"bad: dotnet format --verify-no-changes exit {code}, {seconds:.1f} s")
    found_by_format = diagnostics(out)
    checked = 0
    for source in sorted(root.rglob("*.cs")):
        if "obj" in source.parts or "bin" in source.parts:
            continue
        first = source.read_text(encoding="utf-8").splitlines()[0]
        match = EXPECT.match(first)
        if not match:
            failures.append(f"bad: {source.name} has no '// Expect: ID' first line")
            continue
        expected = {i.strip() for i in match.group("ids").split(",") if i.strip()}
        got = (found_by_format if match.group("format") else found).get(source.name, set())
        missing = expected - got
        extra = got - expected
        checked += 1
        status = "ok  " if not missing else "FAIL"
        note = f"  (also: {', '.join(sorted(extra))})" if extra else ""
        tool = "dotnet format" if match.group("format") else "dotnet build"
        print(f"{status} {source.name}: {tool} expects {', '.join(sorted(expected))}"
              + (f"; missing {', '.join(sorted(missing))}" if missing else "") + note)
        if missing:
            failures.append(f"bad: {source.name} did not report {', '.join(sorted(missing))}")
    return checked


def main() -> int:
    if not shutil.which("dotnet"):
        print("SKIP: dotnet (.NET SDK) not on PATH")
        return 1
    keep = "--keep" in sys.argv
    scratch = Path(tempfile.mkdtemp(prefix="nrx3-csharp-"))
    failures: list[str] = []
    try:
        code, out, _ = run(["dotnet", "--version"], scratch)
        print(f".NET SDK {out.strip()}")
        check_good(prepare("good", scratch), failures)
        checked = check_bad(prepare("bad", scratch), failures)
    finally:
        if keep:
            print(f"scratch kept: {scratch}")
        else:
            # A build server may still hold a file for a moment; the folder is in the temp directory anyway.
            shutil.rmtree(scratch, ignore_errors=True)
    print()
    if failures:
        print("\n\n".join(failures))
        print(f"\nFAIL: {len(failures)} problem(s)")
        return 1
    print(f"PASS: good set clean, {checked} bad files each failed with their rule")
    return 0


if __name__ == "__main__":
    sys.exit(main())
