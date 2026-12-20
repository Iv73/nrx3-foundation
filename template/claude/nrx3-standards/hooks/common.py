"""Shared helpers for the nrx3 standards hooks.

The hooks read the JSON event Claude Code sends on stdin, decide, and answer with an exit code and, when useful,
JSON on stdout. See the Claude Code hooks reference (https://code.claude.com/docs/en/hooks).

Every agent is judged on its own work. Inside a subagent, Claude Code adds `agent_id` and `agent_type` to the event
(checked on Claude Code 2.1.346); the main agent has none. The hooks keep, per session:
- one list of edited files per agent (`edited-<agent>`): a subagent's stop checks what that subagent wrote, and the
  main agent never checks a file another agent is still working on;
- the state of the working tree when the main agent last finished (`baseline.json`: HEAD and a hash of each changed
  file): the main agent is checked only on what changed since, so the human's own unfinished work never blocks it;
- for a subagent in a git worktree, the commit it started from (`start-<agent>`): its committed work is still its own;
- the files a subagent left red when it gave up (`gaveup-<agent>`): reported to the main agent, not charged to it.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HOOKS_DIR = Path(__file__).resolve().parent
KIT_DIR = HOOKS_DIR.parent
CONFIG_PATH = KIT_DIR / "config.json"

IS_WINDOWS = os.name == "nt"

# File extension -> kind of file the hooks handle. ".sql" files are handled when the project enables "tsql" or
# "postgresql" (config.json "programmingLanguages"); the SQLFluff dialect comes from "sqlDialect".
EXTENSIONS = {
    ".cs": "csharp",
    ".go": "go",
    ".rs": "rust",
    ".ts": "ts-js", ".tsx": "ts-js", ".mts": "ts-js", ".cts": "ts-js",
    ".js": "ts-js", ".jsx": "ts-js", ".mjs": "ts-js", ".cjs": "ts-js",
    ".sql": "sql",
}
# Web files formatted by Prettier and linted by ESLint only in Angular projects (templates and styles).
ANGULAR_EXTRA = {".html", ".css", ".scss"}

# Language categories of the charter (AGENTS.md, AG-06), in display order.
HUMAN_LANGUAGE_CATEGORIES = {
    "code": "code and identifiers",
    "comments": "comments in code",
    "tests": "automated tests",
    "references": "working documents: References",
    "intent": "working documents: Intent",
    "technicalDocs": "technical documentation",
    "userDocs": "user documentation",
    "humanCommunication": "communication with the human",
    "commits": "commit messages",
    "ui": "user interface",
}
LIFECYCLES = ("pre-release", "released")

# Files of the kit and of the project's standards configuration: only an explicit human decision changes them.
PROTECTED_PATHS = (
    ".claude/nrx3-standards/",
    ".claude/rules/nrx3-standards/",
    ".claude/agents/standards-reviewer.md",
    ".claude/agents/developer.md",
    ".claude/skills/architecture-design/",
    ".claude/settings.json",
    ".claude/settings.local.json",
)

DEFAULT_CONFIG = {
    "programmingLanguages": [],
    "lifecycle": None,
    "humanLanguages": {key: None for key in HUMAN_LANGUAGE_CATEGORIES},
    "docs": {"specs": None, "decisions": None, "projectMap": "docs/project-map.md", "references": None,
             "intent": None},
    "verifyCommands": [],
    "allowedHistoryNames": [],
    "allowedHistoryPatterns": [],
    "requirements": {"docs": [], "idPattern": "", "testGlobs": []},
    "translations": {"globs": [], "exemptKeys": []},
    "sqlDialect": "tsql",
    "migrations": [],
    "missingTool": "warn",
    "maxStopBlocks": 3,
    "typeCheck": True,
    "commandTimeoutSeconds": 300,
    "lintOnEdit": True,
    "askCommands": ["git push"],
    "exclude": [],
    "generated": [],
    "eslintRulesOff": {},
}

# The names knip and dependency-cruiser configurations go by; the stop check uses the project's own.
KNIP_CONFIGS = ["knip.json", "knip.jsonc", ".knip.json", ".knip.jsonc", "knip.ts", "knip.js", "knip.config.ts",
               "knip.config.js"]
DEPCRUISE_CONFIGS = [".dependency-cruiser.cjs", ".dependency-cruiser.js", ".dependency-cruiser.mjs",
                    ".dependency-cruiser.json", "dependency-cruiser.config.mjs",
                    "dependency-cruiser.config.cjs", "dependency-cruiser.config.js"]

MAX_TOOL_OUTPUT = 3000
MAX_TOTAL_OUTPUT = 9000


def read_event() -> dict:
    raw = sys.stdin.buffer.read().decode("utf-8", errors="replace")
    try:
        return json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        return {}


def load_config() -> dict:
    config = dict(DEFAULT_CONFIG)
    try:
        config.update(json.loads(CONFIG_PATH.read_text(encoding="utf-8")))
    except (OSError, json.JSONDecodeError):
        pass
    return config


def project_dir(event: dict) -> Path:
    """The working tree the agent works in.

    A subagent started in a git worktree (`.claude/worktrees/<name>`) gets the main project in CLAUDE_PROJECT_DIR but
    its worktree in the event's `cwd`: its files, its git status and its tools are the worktree's.
    """
    cwd = event.get("cwd")
    if cwd and Path(cwd).is_dir():
        try:
            out = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=cwd, capture_output=True, text=True,
                                 timeout=30)
            if out.returncode == 0 and out.stdout.strip():
                return Path(out.stdout.strip()).resolve()
        except (OSError, subprocess.SubprocessError):
            pass
    env = os.environ.get("CLAUDE_PROJECT_DIR")
    if env:
        return Path(env).resolve()
    # The kit lives in <project>/.claude/nrx3-standards/hooks.
    return KIT_DIR.parent.parent


def language_of(path: Path, config: dict) -> str | None:
    """Language key for a file, or None when the kit does not handle it in this project."""
    ext = path.suffix.lower()
    languages = set(config.get("programmingLanguages", []))
    lang = EXTENSIONS.get(ext)
    if lang == "ts-js" and not languages & {"ts-js", "angular", "react"}:
        return None
    if lang == "sql" and not languages & {"tsql", "postgresql"}:
        return None
    if lang and lang not in ("ts-js", "sql") and lang not in languages:
        return None
    if lang is None and ext in ANGULAR_EXTRA and "angular" in languages:
        return "ts-js"
    return lang


def _glob_to_regex(pattern: str) -> re.Pattern:
    out = []
    i = 0
    while i < len(pattern):
        c = pattern[i]
        if pattern.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
            continue
        if pattern.startswith("**", i):
            out.append(".*")
            i += 2
            continue
        if c == "*":
            out.append("[^/]*")
        elif c == "?":
            out.append("[^/]")
        else:
            out.append(re.escape(c))
        i += 1
    return re.compile("^" + "".join(out) + "$", re.IGNORECASE)


def relative(path: Path, root: Path) -> str | None:
    try:
        return path.resolve().relative_to(root).as_posix()
    except ValueError:
        return None


# The kit's tool configurations, wherever they sit: weakening one needs the human (AG-36), so an edit is shown to them.
PROTECTED_NAMES = frozenset({
    "eslint.config.mjs", "eslint.config.js", "eslint.config.cjs", "eslint.config.ts", "eslint.config.mts",
    ".prettierrc.json", ".prettierignore", ".jscpd.json", "tsconfig.nrx3.json", ".golangci.yml", ".golangci.yaml",
    ".globalconfig", *KNIP_CONFIGS, *DEPCRUISE_CONFIGS,
    "nrx3-tests.globalconfig", "Directory.Build.props", "Directory.Build.targets", "clippy.toml", "rustfmt.toml",
    ".sqlfluff", ".squawk.toml", ".editorconfig",
})
# Files the project changes often, where only some edits weaken a tool: those edits are shown to the human.
# file name pattern -> words that, in the changed text, mean the edit touches a check.
GUARDED_CONTENT = {
    re.compile(r"^package\.json$"): re.compile(r"\b(lint|eslint|prettier|knip|jscpd|depcruise|dependency-cruiser|"
                                                r"typecheck|tsc)\b", re.I),
    re.compile(r"^tsconfig(\.[\w-]+)?\.json$"): re.compile(r"\b(strict\w*|noImplicit\w*|noUnused\w*|noUnchecked\w*|"
                                                           r"exactOptional\w*|noFallthrough\w*|noPropertyAccess\w*|"
                                                           r"allowUnreachable\w*|allowUnused\w*|skipLibCheck|checkJs|"
                                                           r"extends|useUnknownInCatchVariables|noImplicitReturns)\b"),
    re.compile(r"^Cargo\.toml$"): re.compile(r"\blints\b|clippy|\b(allow|warn|deny|forbid)\b"),
}


def is_protected(rel_path: str | None) -> bool:
    if rel_path is None:
        return False
    return rel_path.rsplit("/", 1)[-1] in PROTECTED_NAMES or any(
        rel_path == p.rstrip("/") or rel_path.startswith(p) for p in PROTECTED_PATHS)


def guarded_words(rel_path: str | None) -> re.Pattern | None:
    """For a file where only some edits weaken a check, the words that mark such an edit."""
    if rel_path is None:
        return None
    name = rel_path.rsplit("/", 1)[-1]
    return next((words for pattern, words in GUARDED_CONTENT.items() if pattern.match(name)), None)


def is_kit_instructions(rel_path: str | None) -> bool:
    """AGENTS.md and CLAUDE.md, whose block between the kit's markers belongs to the kit."""
    return rel_path is not None and rel_path.rsplit("/", 1)[-1] in ("AGENTS.md", "CLAUDE.md")


def glob_regex(pattern: str) -> re.Pattern:
    """The regular expression of a config glob (`**/` any folders, `*` within a name), matched on a relative path."""
    return _glob_to_regex(pattern)


def is_generated(path: Path, root: Path, config: dict) -> bool:
    """Files a tool writes (`generated` in config.json): never formatted or linted; migrations still get Squawk."""
    rel = relative(path, root)
    return rel is not None and any(_glob_to_regex(p).match(rel) for p in config.get("generated", []))


def is_excluded(path: Path, root: Path, config: dict) -> bool:
    try:
        rel = path.resolve().relative_to(root).as_posix()
    except ValueError:
        return True  # outside the project: never touch it
    return any(_glob_to_regex(p).match(rel) for p in config.get("exclude", []))


def find_up(start: Path, root: Path, predicate) -> Path | None:
    """First directory from start up to root (inclusive) for which predicate(dir) is true."""
    current = start if start.is_dir() else start.parent
    root = root.resolve()
    while True:
        if predicate(current):
            return current
        if current == root or current.parent == current:
            return None
        current = current.parent


def node_bin(package_dir: Path, name: str) -> str | None:
    """The package's tool, looked up the way Node resolves modules: in node_modules here, then in each parent folder.

    A worktree under `.claude/worktrees/` has no node_modules of its own and uses the main project's.
    """
    starts = [package_dir]
    main = main_tree_path(package_dir)
    if main is not None:
        starts.append(main)  # <repo>/.claude/worktrees/<name>/web -> <repo>/web
    for start in starts:
        for folder in [start, *start.parents]:
            for candidate in ([name + ".cmd", name] if IS_WINDOWS else [name]):
                path = folder / "node_modules" / ".bin" / candidate
                if path.exists():
                    return str(path)
    return None


def main_tree_path(path: Path) -> Path | None:
    """For a path inside an agent worktree (<repo>/.claude/worktrees/<name>/...), the same path in the main tree."""
    parts = path.resolve().parts
    for index in range(len(parts) - 2):
        if parts[index] == ".claude" and parts[index + 1] == "worktrees":
            return Path(*parts[:index], *parts[index + 3:])
    return None


def package_of(file: Path, root: Path) -> Path | None:
    """The folder of the package.json that owns a file."""
    return find_up(file, root, lambda d: (d / "package.json").exists())


def which(name: str) -> str | None:
    return shutil.which(name)


def run(cmd: list[str], cwd: Path, timeout: int) -> tuple[int, str]:
    try:
        proc = subprocess.run(
            cmd, cwd=str(cwd), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL, timeout=timeout,
        )
        return proc.returncode, proc.stdout.decode("utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        return 124, f"timed out after {timeout}s: {' '.join(cmd)}"
    except OSError as error:
        return 127, f"could not run {cmd[0]}: {error}"


def trim(text: str, limit: int = MAX_TOOL_OUTPUT) -> str:
    text = text.strip()
    return text if len(text) <= limit else text[:limit] + "\n... (output truncated)"


STATE_ROOT = Path(tempfile.gettempdir()) / "nrx3-standards"
STATE_MAX_AGE_SECONDS = 14 * 24 * 3600
# A subagent that has not edited for this long without reaching its stop was stopped or crashed: its files become the
# main agent's again.
ABANDONED_AFTER_SECONDS = 3600


def state_dir(event: dict) -> Path:
    session = re.sub(r"[^A-Za-z0-9_-]", "_", str(event.get("session_id", "no-session")))[:80]
    folder = STATE_ROOT / session
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def remove_old_state() -> None:
    """Delete the state of sessions untouched for two weeks."""
    if not STATE_ROOT.is_dir():
        return
    now = time.time()
    for folder in STATE_ROOT.iterdir():
        try:
            if folder.is_dir() and now - folder.stat().st_mtime > STATE_MAX_AGE_SECONDS:
                shutil.rmtree(folder, ignore_errors=True)
        except OSError:
            pass


def notice_once(event: dict, key: str) -> bool:
    """True the first time a notice key is seen in this session."""
    marker = state_dir(event) / ("notice-" + re.sub(r"[^A-Za-z0-9_-]", "_", key))
    if marker.exists():
        return False
    marker.write_text("1", encoding="utf-8")
    return True


def agent_key(event: dict) -> str:
    """The agent that sent the event: the subagent's id, or "main" for the main agent."""
    return re.sub(r"[^A-Za-z0-9_-]", "_", str(event.get("agent_id") or "main"))[:80]


def is_subagent(event: dict) -> bool:
    return bool(event.get("agent_id"))


def _edits_file(event: dict, agent: str | None = None) -> Path:
    return state_dir(event) / f"edited-{agent or agent_key(event)}"


def _read_list(path: Path) -> list[str]:
    try:
        return list(dict.fromkeys(l for l in path.read_text(encoding="utf-8").splitlines() if l))
    except OSError:
        return []


def record_edit(event: dict, path: str, root: Path) -> None:
    """Remember that this agent changed a file since its last accepted stop, and where a subagent started from."""
    if is_subagent(event):
        start = state_dir(event) / f"start-{agent_key(event)}"
        if not start.exists():
            start.write_text(json.dumps({"root": str(root), "head": head(root)}), encoding="utf-8")
    with open(_edits_file(event), "a", encoding="utf-8") as handle:
        handle.write(path + "\n")


def edited_files(event: dict, agent: str | None = None) -> list[str]:
    return _read_list(_edits_file(event, agent))


def other_agents(event: dict) -> tuple[set[str], set[str], dict[str, list[str]]]:
    """(files other agents are still working on, files of agents that stopped answering, files given up per agent)."""
    mine = _edits_file(event).name
    busy: set[str] = set()
    abandoned: set[str] = set()
    now = time.time()
    for path in state_dir(event).glob("edited-*"):
        if path.name == mine:
            continue
        files = {str(Path(p).resolve()) for p in _read_list(path)}
        try:
            stale = now - path.stat().st_mtime > ABANDONED_AFTER_SECONDS
        except OSError:
            stale = False
        (abandoned if stale else busy).update(files)
    given_up = {path.name[len("gaveup-"):]: _read_list(path) for path in state_dir(event).glob("gaveup-*")}
    return busy, abandoned, given_up


def clear_edits(event: dict) -> None:
    _edits_file(event).unlink(missing_ok=True)
    (state_dir(event) / f"start-{agent_key(event)}").unlink(missing_ok=True)


def give_up_edits(event: dict) -> None:
    """A subagent stops red: its files are set aside for the main agent to report, not charged to anyone."""
    edits = _edits_file(event)
    if edits.exists():
        edits.replace(state_dir(event) / f"gaveup-{agent_key(event)}")
    (state_dir(event) / f"start-{agent_key(event)}").unlink(missing_ok=True)


def clear_given_up(event: dict) -> None:
    for path in state_dir(event).glob("gaveup-*"):
        path.unlink(missing_ok=True)


def git(args: list[str], root: Path, timeout: int = 60) -> tuple[int, str]:
    return run(["git", "-c", "core.quotepath=off", *args], root, timeout)


def head(root: Path) -> str | None:
    code, out = git(["rev-parse", "--verify", "-q", "HEAD"], root)
    return out.strip() if code == 0 and out.strip() else None


def file_hash(path: Path) -> str | None:
    try:
        return hashlib.sha1(path.read_bytes()).hexdigest()
    except OSError:
        return None


def changed_files(root: Path, timeout: int = 60) -> list[Path] | None:
    """Files changed in the working tree (modified, added, untracked), or None outside a git repository."""
    code, out = run(["git", "status", "--porcelain=v1", "-z", "--untracked-files=all"], root, timeout)
    if code != 0:
        return None
    files = []
    entries = out.split("\0")
    i = 0
    while i < len(entries):
        entry = entries[i]
        i += 1
        if len(entry) < 4:
            continue
        status, name = entry[:2], entry[3:]
        if status[0] in "RC":  # renamed or copied: the next entry is the old name
            i += 1
        if "D" in status:
            continue
        path = (root / name).resolve()
        if path.is_file():
            files.append(path)
    return files


def _baseline_path(event: dict) -> Path:
    return state_dir(event) / "baseline.json"


def load_baseline(event: dict, root: Path) -> dict | None:
    """The working tree when the main agent last finished, or None when unknown (no SessionStart in this session)."""
    try:
        data = json.loads(_baseline_path(event).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    return data if data.get("root") == str(root) else None


def save_baseline(event: dict, root: Path, dirty: list[Path], skip: set[str] | None = None) -> None:
    """Record HEAD and the content of each changed file, except those still being worked on (`skip`)."""
    skip = skip or set()
    files = {}
    for path in dirty:
        resolved = str(path.resolve())
        if resolved not in skip:
            files[resolved] = file_hash(path)
    _baseline_path(event).write_text(json.dumps({"root": str(root), "head": head(root), "files": files}),
                                     encoding="utf-8")


def base_ref(event: dict, root: Path) -> str:
    """The commit an agent's work is compared with: where a subagent started, else where the main agent last stopped."""
    try:
        start = json.loads((state_dir(event) / f"start-{agent_key(event)}").read_text(encoding="utf-8"))
        if start.get("root") == str(root) and start.get("head"):
            return start["head"]
    except (OSError, json.JSONDecodeError):
        pass
    baseline = load_baseline(event, root)
    if baseline and baseline.get("head"):
        return baseline["head"]
    return "HEAD"


def emit(payload: dict) -> None:
    sys.stdout.write(json.dumps(payload))
    sys.stdout.flush()
