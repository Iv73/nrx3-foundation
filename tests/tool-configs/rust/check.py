#!/usr/bin/env python3
"""Proves the kit's Rust tool configuration: the good crate passes, each bad fixture fails with its rule.

    python tests/tool-configs/rust/check.py            # scratch crates in a temporary folder
    python tests/tool-configs/rust/check.py --keep     # keep the scratch folder to inspect it

The crates are assembled from the kit files themselves (tool-configs/rust/cargo-lints.toml, clippy.toml,
rustfmt.toml), so the test always checks the configuration the kit ships.
Each bad/*.rs file states the lint codes it must produce on its first line: `//! expect: code[, code...]`.
The check requires exactly those codes, no other one, so a fixture also proves the configuration is precise.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONFIG = HERE.parents[2] / "tool-configs" / "rust"
EXPECT_PREFIX = "//! expect:"


def manifest(name: str) -> str:
    lints = (CONFIG / "cargo-lints.toml").read_text(encoding="utf-8")
    return f'[package]\nname = "{name}"\nversion = "0.1.0"\nedition = "2024"\npublish = false\n\n{lints}'


def make_crate(root: Path, name: str) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    (root / "Cargo.toml").write_text(manifest(name), encoding="utf-8")
    for config in ("clippy.toml", "rustfmt.toml"):
        shutil.copy(CONFIG / config, root / config)
    return root


def run(cmd: list[str], cwd: Path, env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8", check=False)


def clippy_codes(crate: Path, env: dict[str, str]) -> tuple[int, set[str], str]:
    """Runs Clippy on every target and returns its exit code, the lint codes reported and the rendered messages."""
    proc = run(["cargo", "clippy", "--quiet", "--all-targets", "--message-format=json", "--", "-D", "warnings"],
               crate, env)
    codes: set[str] = set()
    rendered: list[str] = []
    for line in proc.stdout.splitlines():
        message = json.loads(line)
        if message.get("reason") != "compiler-message":
            continue
        diagnostic = message["message"]
        if diagnostic.get("code"):
            codes.add(diagnostic["code"]["code"])
        rendered.append(diagnostic.get("rendered") or "")
    return proc.returncode, codes, "".join(rendered) + proc.stderr


def check_good(work: Path, env: dict[str, str]) -> bool:
    crate = make_crate(work / "good", "nrx3_rust_good")
    for folder in ("src", "tests"):
        shutil.copytree(HERE / "good" / folder, crate / folder)
    fmt = run(["cargo", "fmt", "--check"], crate, env)
    started = time.perf_counter()
    status, codes, output = clippy_codes(crate, env)
    elapsed = time.perf_counter() - started
    ok = fmt.returncode == 0 and status == 0 and not codes
    print(f"{'PASS' if ok else 'FAIL'} good crate: fmt exit {fmt.returncode}, clippy exit {status}, "
          f"findings {sorted(codes)}, clippy {elapsed:.1f} s")
    if not ok:
        print(fmt.stdout + fmt.stderr + output)
    return ok


def check_bad(work: Path, env: dict[str, str], fixture: Path) -> bool:
    first_line = fixture.read_text(encoding="utf-8").splitlines()[0]
    if not first_line.startswith(EXPECT_PREFIX):
        print(f"FAIL {fixture.name}: first line must be '{EXPECT_PREFIX} code[, code...]'")
        return False
    expected = {code.strip() for code in first_line.removeprefix(EXPECT_PREFIX).split(",")}
    crate = make_crate(work / fixture.stem, f"bad_{fixture.stem}")
    (crate / "src").mkdir()
    shutil.copy(fixture, crate / "src" / "lib.rs")
    status, codes, output = clippy_codes(crate, env)
    ok = status != 0 and codes == expected
    print(f"{'PASS' if ok else 'FAIL'} bad/{fixture.name}: expected {sorted(expected)}, got {sorted(codes)}")
    if not ok:
        print(output)
    return ok


def check_unused_dependency(work: Path, env: dict[str, str]) -> bool | None:
    """AG-16: cargo-machete reports a dependency nothing uses. None when cargo-machete is not installed."""
    machete = shutil.which("cargo-machete")
    if not machete:
        print("SKIP unused dependency (AG-16): cargo-machete is not on PATH")
        return None
    helper = work / "machete" / "helper"
    (helper / "src").mkdir(parents=True)
    (helper / "Cargo.toml").write_text('[package]\nname = "helper"\nversion = "0.1.0"\nedition = "2024"\n',
                                       encoding="utf-8")
    (helper / "src" / "lib.rs").write_text("//! Helper.\n", encoding="utf-8")
    app = make_crate(work / "machete" / "app", "app")
    with (app / "Cargo.toml").open("a", encoding="utf-8") as cargo_toml:
        cargo_toml.write('\n[dependencies]\nhelper = { path = "../helper" }\n')
    (app / "src").mkdir()
    (app / "src" / "lib.rs").write_text("//! Depends on helper without using it.\n", encoding="utf-8")
    bad = run([machete, str(app)], work, env)
    good = run([machete, str(work / "good")], work, env)
    ok = bad.returncode == 1 and "helper" in bad.stdout and good.returncode == 0
    print(f"{'PASS' if ok else 'FAIL'} unused dependency (AG-16): cargo-machete exit {bad.returncode} on the unused "
          f"dependency, exit {good.returncode} on the good crate")
    if not ok:
        print(bad.stdout + bad.stderr + good.stdout + good.stderr)
    return ok


def main() -> int:
    keep = "--keep" in sys.argv[1:]
    if not shutil.which("cargo"):
        print("SKIP cargo is not on PATH")
        return 0
    work = Path(tempfile.mkdtemp(prefix="nrx3-rust-"))
    # One target folder for every scratch crate: the standard library is analysed once.
    env = {**os.environ, "CARGO_TARGET_DIR": str(work / "target")}
    try:
        results = [check_good(work, env)]
        results += [check_bad(work, env, fixture) for fixture in sorted((HERE / "bad").glob("*.rs"))]
        machete = check_unused_dependency(work, env)
        if machete is not None:
            results.append(machete)
    finally:
        if keep:
            print(f"scratch kept in {work}")
        else:
            shutil.rmtree(work, ignore_errors=True)
    print(f"{results.count(True)} passed, {results.count(False)} failed")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
