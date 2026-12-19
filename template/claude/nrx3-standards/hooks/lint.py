"""nrx3 standards: the linter run on one file, right after an agent edits it (standards_edit.py).

Only tools fast enough to run after every edit are called here, on the edited file alone. Whole-project tools
(type checking, dead-code and duplication finders, builds, tests) run when the agent stops (standards_check.py and
the project's `verifyCommands`). A missing tool is never a finding: the stop check reports it once.
"""

from __future__ import annotations

from pathlib import Path

import common as c


def _eslint(file: Path, root: Path, timeout: int) -> list[str]:
    package = c.package_of(file, root)
    eslint = c.node_bin(package, "eslint") if package else None
    if not package or not eslint:
        return []
    rel = file.resolve().relative_to(package.resolve()).as_posix()
    code, output = c.run([eslint, "--no-warn-ignored", "--max-warnings=0", rel], package, timeout)
    if code == 0:
        return []
    return [f"eslint ({rel}):\n{c.trim(output, 2500)}"]


def _sqlfluff(file: Path, root: Path, config: dict, timeout: int) -> list[str]:
    tool = c.which("sqlfluff")
    if not tool:
        return []
    has_config = c.find_up(file, root, lambda d: (d / ".sqlfluff").exists()) is not None
    cmd = [tool, "lint", str(file)] + ([] if has_config else ["--dialect", config.get("sqlDialect", "tsql")])
    code, output = c.run(cmd, file.parent, timeout)
    return [] if code == 0 else [f"sqlfluff lint ({file.name}):\n{c.trim(output, 2500)}"]


def lint_file(file: Path, lang: str, root: Path, config: dict, event: dict) -> list[str]:
    """Findings for one edited file; an empty list when it is clean or no fast linter applies."""
    if not config.get("lintOnEdit", True):
        return []
    timeout = int(config.get("commandTimeoutSeconds", 300))
    if lang == "ts-js" and file.suffix.lower() in c.EXTENSIONS:
        return _eslint(file, root, timeout)
    if lang == "sql":
        return _sqlfluff(file, root, config, timeout)
    return []  # C#, Go and Rust tools work on a project, package or crate: they run at the stop check.
