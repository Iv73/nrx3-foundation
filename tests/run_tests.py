#!/usr/bin/env python3
"""Tests for the nrx3 standards kit: installer and hooks (session, guard, format, check).

    python tests/run_tests.py            # all languages whose tools are installed on this machine
    python tests/run_tests.py --keep     # keep the scratch project to inspect it

Each test feeds the hook the JSON event Claude Code would send, through the real launcher (bash launch.sh), and checks
the exit code and output. A language whose tools are missing is reported as SKIP, not as a pass. Run it on the
machine where the agents run (nrx3 method 1.4: test the hooks on the real machine).
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import time
import uuid
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
RESULTS: list[tuple[str, str, str]] = []


def record(status: str, name: str, detail: str = "") -> None:
    RESULTS.append((status, name, detail))
    print(f"{status:4} {name}" + (f"  -- {detail}" if detail else ""), flush=True)


def sh(cmd: list[str], cwd: Path, stdin: str = "", env: dict | None = None, timeout: int = 900):
    # On Windows, CreateProcess finds only .exe files: npm and npx are .cmd scripts that shutil.which resolves.
    cmd = [shutil.which(cmd[0]) or cmd[0], *cmd[1:]]
    proc = subprocess.run(cmd, cwd=str(cwd), input=stdin.encode(), capture_output=True, env=env, timeout=timeout)
    return proc.returncode, proc.stdout.decode("utf-8", "replace"), proc.stderr.decode("utf-8", "replace")


def write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    # LF on every platform: write_text would turn \n into CRLF on Windows, which gofmt reports as unformatted.
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(textwrap.dedent(text).lstrip("\n"))
    return path


def bash_exe() -> str:
    """Git Bash on Windows (what Claude Code uses for hooks), plain bash elsewhere.

    On Windows, the "bash" found on PATH can be WSL's bash.exe, which is not what Claude Code runs.
    """
    if os.name != "nt":
        return "bash"
    candidates = [os.environ.get("CLAUDE_CODE_GIT_BASH_PATH", ""),
                  r"C:\Program Files\Git\bin\bash.exe", r"C:\Program Files (x86)\Git\bin\bash.exe"]
    git = shutil.which("git")
    if git:
        candidates.append(str(Path(git).resolve().parent.parent / "bin" / "bash.exe"))
    for candidate in candidates:
        if candidate and Path(candidate).exists():
            return candidate
    sys.exit("Git Bash not found. Install Git for Windows or set CLAUDE_CODE_GIT_BASH_PATH.")


BASH = bash_exe()


class Project:
    def __init__(self, root: Path, env: dict):
        self.root = root
        self.env = env
        self.launcher = root / ".claude" / "nrx3-standards" / "hooks" / "launch.sh"

    def hook(self, mode: str, event: dict):
        env = dict(self.env, CLAUDE_PROJECT_DIR=str(self.root))
        return sh([BASH, str(self.launcher), mode], self.root, json.dumps(event), env)

    def format(self, file: Path, session: str, agent: str | None = None):
        event = {"session_id": session, "hook_event_name": "PostToolUse", "tool_name": "Edit",
                 "tool_input": {"file_path": str(file)}}
        if agent:
            event.update(agent_id=agent, agent_type="developer")
        return self.hook("edit", event)

    def check(self, session: str, active: bool = False, last_message: str = "", agent: str | None = None):
        event = {"session_id": session, "hook_event_name": "SubagentStop" if agent else "Stop",
                 "stop_hook_active": active, "last_assistant_message": last_message}
        if agent:
            event.update(agent_id=agent, agent_type="developer")
        return self.hook("check", event)

    def prompt(self):
        return self.hook("prompt", {"session_id": session(), "hook_event_name": "UserPromptSubmit", "prompt": "hi"})

    def session_start(self, source: str = "startup"):
        return self.hook("session", {"session_id": session(), "hook_event_name": "SessionStart", "source": source})

    def guard(self, tool: str, tool_input: dict):
        return self.hook("guard", {"session_id": session(), "hook_event_name": "PreToolUse", "tool_name": tool,
                                   "tool_input": tool_input})

    @property
    def config_path(self) -> Path:
        return self.root / ".claude" / "nrx3-standards" / "config.json"

    def set_config(self, **values) -> None:
        config = json.loads(self.config_path.read_text(encoding="utf-8"))
        config.update(values)
        self.config_path.write_text(json.dumps(config, indent=2), encoding="utf-8")

    def git_reset(self) -> None:
        sh(["git", "add", "-A"], self.root, env=self.env)
        sh(["git", "commit", "-q", "-m", "baseline", "--allow-empty"], self.root, env=self.env)


def session() -> str:
    return "test-" + uuid.uuid4().hex[:8]


def expect(name: str, ok: bool, detail: str = "") -> None:
    record("PASS" if ok else "FAIL", name, "" if ok else detail[:600])


def test_installer(tmp: Path, env: dict) -> Project:
    root = tmp / "project"
    root.mkdir()
    sh(["git", "init", "-q"], root, env=env)
    sh(["git", "config", "user.email", "test@example.com"], root, env=env)
    sh(["git", "config", "user.name", "test"], root, env=env)
    write(root / ".claude" / "settings.json", '{"permissions": {"deny": ["Read(./.env)"]}}')

    code, out, err = sh([sys.executable, str(KIT / "install.py"), "--target", str(root),
                         "--lifecycle", "pre-release", "--langs", "csharp,go,rust,react,tsql"], KIT, env=env)
    expect("installer runs", code == 0, out + err)
    settings = json.loads((root / ".claude" / "settings.json").read_text(encoding="utf-8"))
    expect("installer keeps existing settings", settings.get("permissions", {}).get("deny") == ["Read(./.env)"],
           json.dumps(settings))
    expect("installer adds the six kit hooks",
           {"SessionStart", "UserPromptSubmit", "PreToolUse", "PostToolUse", "Stop", "SubagentStop"}
           <= set(settings.get("hooks", {})), json.dumps(settings))
    agents_md = (root / "AGENTS.md").read_text(encoding="utf-8")
    claude_md = (root / "CLAUDE.md").read_text(encoding="utf-8")
    expect("installer writes the kit block into AGENTS.md and imports it from CLAUDE.md",
           "nrx3-standards:start" in agents_md and "WK-01" in agents_md and "@AGENTS.md" in claude_md, claude_md)
    expect("installer adds the developer and reviewer agents",
           (root / ".claude" / "agents" / "developer.md").exists()
           and (root / ".claude" / "agents" / "standards-reviewer.md").exists())
    expect("installer creates the project map", (root / "docs" / "project-map.md").exists())
    sh([sys.executable, str(KIT / "install.py"), "--target", str(root), "--lifecycle", "pre-release",
        "--langs", "csharp,go,rust,react,tsql"], KIT, env=env)
    settings = json.loads((root / ".claude" / "settings.json").read_text(encoding="utf-8"))
    expect("installer is idempotent (no duplicate hooks)", len(settings["hooks"]["Stop"]) == 1,
           json.dumps(settings["hooks"]))
    rules = root / ".claude" / "rules" / "nrx3-standards"
    expected = {"code-quality.md", "csharp-dev.md", "go-dev.md", "rust-dev.md", "ts-js-dev.md", "react-dev.md",
                "tsql-dev.md"}
    expect("installer copies only the chosen languages", {p.name for p in rules.glob("*.md")} == expected,
           str(sorted(p.name for p in rules.glob("*.md"))))
    config = json.loads((root / ".claude" / "nrx3-standards" / "config.json").read_text(encoding="utf-8"))
    expect("config lists languages (react adds ts-js)",
           config["programmingLanguages"] == ["csharp", "go", "rust", "ts-js", "react", "tsql"],
           str(config["programmingLanguages"]))
    expect("config records the lifecycle given to the installer", config["lifecycle"] == "pre-release",
           str(config["lifecycle"]))
    gitignore = (root / ".gitignore").read_text(encoding="utf-8") if (root / ".gitignore").exists() else ""
    expect("installer ignores personal settings and leaves no backup file",
           ".claude/settings.local.json" in gitignore and not list((root / ".claude").glob("*.bak*")), gitignore)
    fresh = tmp / "fresh"
    fresh.mkdir()
    code, out, err = sh([sys.executable, str(KIT / "install.py"), "--target", str(fresh), "--langs", "go"], KIT,
                        env=env)
    expect("installer refuses a first install without --lifecycle",
           code != 0 and "lifecycle" in (out + err) and not (fresh / "AGENTS.md").exists(), out + err)
    code, out, err = sh([sys.executable, str(KIT / "install.py"), "--target", str(root)], KIT, env=env)
    config = json.loads((root / ".claude" / "nrx3-standards" / "config.json").read_text(encoding="utf-8"))
    expect("installer update without --lifecycle and --langs keeps the project's",
           code == 0 and config["lifecycle"] == "pre-release"
           and config["programmingLanguages"] == ["csharp", "go", "rust", "ts-js", "react", "tsql"]
           and {p.name for p in rules.glob("*.md")} == expected, out + err)
    expect("installer keeps settings.json readable (no ASCII escapes)", "\\u00" not in
           (root / ".claude" / "settings.json").read_text(encoding="utf-8"))
    claude_md = (root / "CLAUDE.md").read_text(encoding="utf-8")
    expect("CLAUDE.md imports AGENTS.md once", claude_md.count("@AGENTS.md") == 1, claude_md[:300])
    bare = tmp / "bare"
    bare.mkdir()
    sh([sys.executable, str(KIT / "install.py"), "--target", str(bare), "--lifecycle", "released"], KIT, env=env)
    bare_rules = {p.name for p in (bare / ".claude" / "rules" / "nrx3-standards").glob("*.md")}
    expect("installer without --langs installs AGENTS.md and no coding rule",
           not bare_rules and (bare / "AGENTS.md").exists(), str(sorted(bare_rules)))
    code, out, err = sh([sys.executable, str(KIT / "install.py"), "--target", str(bare), "--lifecycle", "released",
                         "--langs", "tsql,postgresql"], KIT, env=env)
    expect("installer refuses two SQL dialects in one project", code != 0 and "one SQL dialect" in (out + err),
           out + err)
    for name in [".editorconfig", "rustfmt.toml", ".sqlfluff", "eslint.config.mjs", ".prettierrc.json"]:
        expect(f"installer adds tool config {name}", (root / name).exists())
    return Project(root, env)


def test_go(p: Project) -> None:
    if not (shutil.which("gofmt") and shutil.which("go")):
        return record("SKIP", "go", "gofmt / go not on PATH")
    write(p.root / "go.mod", "module example.com/demo\n\ngo 1.21\n")
    p.git_reset()
    f = write(p.root / "demo.go", 'package demo\nimport "fmt"\nfunc Hello( ) string {\nreturn fmt.Sprint("hi")}\n')
    code, out, _ = p.format(f, session())
    expect("go: format hook runs gofmt", code == 0 and "func Hello() string {" in f.read_text(), f.read_text())
    write(p.root / "demo.go", '// Package demo says hi.\npackage demo\n\nimport "fmt"\n\n// Hello says hi.\n'
                              'func Hello() string {\n\treturn fmt.Sprintf("%d", "hi")\n}\n')
    s = session()
    code, _, err = p.check(s)
    expect("go: stop hook blocks on a vet finding (printf)", code == 2 and "printf" in err.lower(), err)
    code, _, err = p.check(s, active=True)
    code, _, err = p.check(s, active=True)
    code, out, err = p.check(s, active=True)
    expect("go: stop hook lets Claude stop after 3 blocks and tells the user",
           code == 0 and "still red" in out, f"code={code} out={out} err={err}")
    write(p.root / "demo.go", '// Package demo says hi.\npackage demo\n\n// Hello says hi.\n'
                              'func Hello() string {\n\treturn "hi"\n}\n')
    code, out, err = p.check(session())
    expect("go: stop hook passes on clean code", code == 0, out + err)
    p.git_reset()


def test_rust(p: Project) -> None:
    if not (shutil.which("cargo") and shutil.which("rustfmt")):
        return record("SKIP", "rust", "cargo / rustfmt not on PATH")
    code, _, _ = sh(["cargo", "clippy", "--version"], p.root, env=p.env)
    if code != 0:
        return record("SKIP", "rust", "clippy not installed (rustup component add clippy)")
    write(p.root / "crate" / "Cargo.toml", '[package]\nname = "demo"\nversion = "0.1.0"\nedition = "2021"\n')
    p.git_reset()
    f = write(p.root / "crate" / "src" / "lib.rs", "pub fn add(a:i32,b:i32)->i32{a+b}\n")
    code, out, err = p.format(f, session())
    expect("rust: format hook runs rustfmt", "pub fn add(a: i32, b: i32) -> i32 {" in f.read_text(),
           f.read_text() + out + err)
    write(p.root / "crate" / "src" / "lib.rs",
          "/// Length.\npub fn len_of(v: &Vec<i32>) -> usize {\n    v.len()\n}\n")
    code, _, err = p.check(session())
    expect("rust: stop hook blocks on clippy warning (ptr_arg)", code == 2 and "clippy" in err, err)
    write(p.root / "crate" / "src" / "lib.rs", "/// Length.\npub fn len_of(v: &[i32]) -> usize {\n    v.len()\n}\n")
    code, out, err = p.check(session())
    expect("rust: stop hook passes on clean code", code == 0, out + err)
    shutil.rmtree(p.root / "crate" / "target", ignore_errors=True)
    p.git_reset()


def test_sql(p: Project) -> None:
    if not shutil.which("sqlfluff", path=p.env.get("PATH")):
        return record("SKIP", "sql", "sqlfluff not on PATH (pip install sqlfluff)")
    f = write(p.root / "db" / "q.sql", "select a+b from dbo.t\n")
    code, _, _ = p.format(f, session())
    expect("sql: format hook runs sqlfluff fix", "a + b" in f.read_text(), f.read_text())
    write(p.root / "db" / "q.sql", "SELECT a FROM dbo.t\nwhere a = 1\n")
    code, _, err = p.check(session())
    expect("sql: stop hook blocks on sqlfluff finding (inconsistent keyword case)", code == 2 and "sqlfluff" in err,
           err)
    write(p.root / "db" / "q.sql", "SELECT a FROM dbo.t\nWHERE a = 1\n")
    code, out, err = p.check(session())
    expect("sql: stop hook passes on clean code", code == 0, out + err)
    p.git_reset()


def test_ts(p: Project) -> None:
    if not shutil.which("npm"):
        return record("SKIP", "ts/react", "npm not on PATH")
    kit_tools = json.loads((KIT / "tool-configs" / "react" / "package.nrx3.json").read_text(encoding="utf-8"))
    write(p.root / "package.json", json.dumps({"name": "demo", "private": True, "type": "module",
                                               "scripts": kit_tools["scripts"]}) + "\n")
    write(p.root / "tsconfig.json", '{"extends": "./tsconfig.nrx3.json", "compilerOptions": {"jsx": "react-jsx"},'
                                    ' "include": ["src"]}\n')
    code, out, err = sh(["npm", "install", "--silent", "--no-audit", "--no-fund", "--save-dev", "--save-exact",
                         *[f"{name}@{version}" for name, version in kit_tools["devDependencies"].items()],
                         ], p.root, env=p.env)
    if code != 0:
        return record("SKIP", "ts/react", "npm install failed: " + (out + err)[-300:])
    write(p.root / ".gitignore", "node_modules/\n")
    p.git_reset()
    write(p.root / "src" / "index.ts", "export { eq } from './a';\n")
    f = write(p.root / "src" / "a.ts", 'export const x = "hi"\n')
    p.format(f, session())
    expect("ts: format hook runs prettier (single quotes, semicolon)", f.read_text().strip() == "export const x = 'hi';",
           f.read_text())
    write(p.root / "src" / "a.ts", "export function eq(a: number, b: number): boolean {\n  return a == b;\n}\n")
    code, _, err = p.check(session())
    expect("ts: stop hook blocks on eslint eqeqeq (TS-22)", code == 2 and "eqeqeq" in err, err)
    write(p.root / "src" / "App.tsx", textwrap.dedent("""\
        import { useState } from 'react';

        export function App({ show }: { show: boolean }) {
          if (!show) {
            return null;
          }
          const [n] = useState(0);
          return <p>{n}</p>;
        }
        """))
    write(p.root / "src" / "a.ts", "export function eq(a: number, b: number): boolean {\n  return a === b;\n}\n")
    code, _, err = p.check(session())
    expect("react: stop hook blocks on Rules of Hooks (RX-08)", code == 2 and "rules-of-hooks" in err, err)
    (p.root / "src" / "App.tsx").unlink()
    code, out, err = p.check(session())
    expect("ts: stop hook passes on clean code", code == 0, out + err)
    p.git_reset()
    kit_config = (p.root / "eslint.config.mjs").read_text(encoding="utf-8")
    write(p.root / "eslint.config.kit.mjs", kit_config)
    write(p.root / "eslint.config.mjs", "import kit from './eslint.config.kit.mjs';\n\n"
                                        "export default [...kit, { rules: { eqeqeq: 'off', curly: 'warn' } }];\n")
    p.git_reset()
    write(p.root / "src" / "a.ts", "export function eq(a: number, b: number): boolean {\n  return a !== b;\n}\n")
    code, _, err = p.check(session())
    expect("ts: a project's own ESLint config that drops kit rules blocks, naming them (AG-36)",
           code == 2 and "eqeqeq" in err and "curly" in err and "eslintRulesOff" in err, err)
    p.set_config(eslintRulesOff={"eqeqeq": "test", "curly": "test"})
    code, out, err = p.check(session())
    expect("ts: kit rules left out with a reason in eslintRulesOff pass (AG-36)", code == 0, out + err)
    p.set_config(eslintRulesOff={})
    write(p.root / "eslint.config.mjs", kit_config)
    (p.root / "eslint.config.kit.mjs").unlink()
    p.git_reset()


def test_csharp_with_shim(p: Project, tmp: Path) -> None:
    """The .NET SDK may be absent where the kit is tested: a shim records the dotnet commands the hooks build."""
    real = shutil.which("dotnet")
    shim_dir = tmp / "shim"
    shim_dir.mkdir(exist_ok=True)
    log = tmp / "dotnet-calls.txt"
    shim = write(shim_dir / "dotnet", f"""\
        #!/usr/bin/env bash
        echo "$PWD|$*" >> "{log.as_posix()}"
        case "$*" in *--verify-no-changes*) echo "error WHITESPACE: Fix whitespace formatting."; exit 2;; esac
        exit 0
        """)
    shim.chmod(0o755)
    if os.name == "nt":
        return record("SKIP", "csharp (shim)", "shim test runs on Linux/macOS only" +
                      ("; real dotnet found: test on a real project" if real else ""))
    env = dict(p.env, PATH=str(shim_dir) + os.pathsep + p.env["PATH"])
    shim_project = Project(p.root, env)
    write(p.root / "app" / "App.csproj", "<Project Sdk=\"Microsoft.NET.Sdk\"></Project>\n")
    p.git_reset()
    f = write(p.root / "app" / "Program.cs", "namespace App;\n\npublic static class Program { }\n")
    shim_project.format(f, session())
    calls = log.read_text() if log.exists() else ""
    expect("csharp: format hook calls dotnet format whitespace --folder --include <file>",
           "format whitespace" in calls and "--folder --include Program.cs" in calls, calls)
    code, _, err = shim_project.check(session())
    calls = log.read_text()
    expect("csharp: stop hook calls dotnet format <csproj> --verify-no-changes --include <files> and blocks on red",
           code == 2 and "App.csproj --verify-no-changes --include Program.cs" in calls, calls + err)
    (p.root / "app" / "Program.cs").unlink()
    p.git_reset()


def test_missing_tool(p: Project) -> None:
    env = dict(p.env)
    sqlfluff = shutil.which("sqlfluff", path=env.get("PATH"))
    if sqlfluff:
        env["PATH"] = os.pathsep.join(d for d in env["PATH"].split(os.pathsep)
                                      if Path(d).resolve() != Path(sqlfluff).resolve().parent)
    if shutil.which("sqlfluff", path=env["PATH"]):
        return record("SKIP", "missing tool", "could not hide sqlfluff from PATH")
    write(p.root / "db" / "r.sql", "SELECT 1;\n")
    s = session()
    no_tool = Project(p.root, env)
    code, out, err = no_tool.check(s)
    expect("missing tool: warns the user once, does not block", code == 0 and "sqlfluff not found" in out, out + err)
    code, out, err = no_tool.check(s)
    expect("missing tool: no repeat warning in the same session", code == 0 and "sqlfluff" not in out, out + err)
    (p.root / "db" / "r.sql").unlink()


def test_excluded(p: Project) -> None:
    if not shutil.which("gofmt"):
        return record("SKIP", "exclude", "gofmt not on PATH")
    f = write(p.root / "dist" / "x.go", "package x\nfunc A( ) {}\n")
    before = f.read_text()
    p.format(f, session())
    expect("exclude: format hook never touches an excluded folder (dist/)", f.read_text() == before, f.read_text())
    shutil.rmtree(p.root / "dist")


def test_session(p: Project) -> None:
    code, out, _ = p.session_start()
    expect("session: missing parameters make Claude ask the human first",
           code == 0 and "MISSING PROJECT PARAMETERS" in out and "Lifecycle: pre-release" in out, out)
    p.set_config(humanLanguages={"code": ["en"], "comments": ["en"], "tests": ["en"], "references": ["fr"],
                                 "intent": ["fr"], "technicalDocs": ["fr", "de"], "userDocs": ["fr", "de"],
                                 "humanCommunication": ["fr"], "commits": ["en"], "ui": []},
                 docs={"specs": ["docs/specs/"], "decisions": ["docs/adr/"], "projectMap": "docs/project-map.md",
                       "references": ["docs/references/"], "intent": []})
    code, out, _ = p.session_start("compact")
    expect("session: after a compaction the full context is injected again",
           code == 0 and "MISSING" not in out and "technical documentation: fr, de" in out
           and "session event: compact" in out and "user interface: none" in out, out)


def test_guard(p: Project) -> None:
    def decision(out: str) -> str:
        try:
            return json.loads(out)["hookSpecificOutput"]["permissionDecision"]
        except (ValueError, KeyError):
            return ""
    _, out, _ = p.guard("Edit", {"file_path": str(p.config_path)})
    expect("guard: editing config.json asks the human", decision(out) == "ask", out)
    _, out, _ = p.guard("Write", {"file_path": str(p.root / ".claude" / "rules" / "nrx3-standards" / "go-dev.md")})
    expect("guard: editing a kit rule asks the human", decision(out) == "ask", out)
    _, out, _ = p.guard("Write", {"file_path": str(p.root / "src" / "app.ts")})
    expect("guard: ordinary files pass silently", out.strip() == "", out)
    _, out, _ = p.guard("Bash", {"command": "sed -i 's/pre-release/released/' .claude/nrx3-standards/config.json"})
    expect("guard: a shell write to config.json asks the human", decision(out) == "ask", out)
    _, out, _ = p.guard("Bash", {"command": "cat .claude/nrx3-standards/config.json"})
    expect("guard: reading config.json passes", out.strip() == "", out)


def test_charter_checks(p: Project) -> None:
    p.git_reset()
    cases = [
        ("notes.bak", "kept for later\n", "backup or temporary file"),
        ("docs/plan.md", "# Plan\n\nTODO: write the plan\n", "unfinished-work marker"),
        ("src/skip.test.ts", "it.skip('works', () => {});\n", "skipped or focused test"),
    ]
    if shutil.which("gofmt"):
        cases += [
            ("svc/a.go", "package svc\n\n// F does f.\nfunc F() { _ = 1 //nolint:all\n}\n", "//nolint without"),
            ("svc/b.go", "package svc\n\n// UserService serves users.\ntype UserService struct{}\n\n"
                         "// UserServiceV2 serves users.\ntype UserServiceV2 struct{}\n", "history word 'v2'"),
        ]
    for name, content, expected in cases:
        f = write(p.root / name, content)
        code, _, err = p.check(session())
        expect(f"charter: {expected} blocks ({name})", code == 2 and expected in err, err)
        f.unlink()
    if shutil.which("gofmt"):
        write(p.root / "svc" / "c.go", "package svc\n\n// Server serves.\ntype Server struct{}\n\n"
                                        "// NewServer builds a Server.\nfunc NewServer() *Server { return &Server{} }\n")
        code, out, err = p.check(session())
        expect("charter: Go constructor NewXxx is not a history name", code == 0, out + err)
        (p.root / "svc" / "c.go").unlink()
        write(p.root / "svc" / "d.go", "package svc\n\n// NewOrderForm is the form of a new order.\n"
                                        "type NewOrderForm struct{}\n")
        code, out, err = p.check(session())
        expect("charter: a history word without a twin name is a note, not a block",
               code == 0 and "NewOrderForm" in out, out + err)
        (p.root / "svc" / "d.go").unlink()
        f = write(p.root / "svc" / "b.go", "package svc\n\n// UserServiceV2 serves users.\ntype UserServiceV2 struct{}\n")
        p.set_config(lifecycle="released")
        code, out, err = p.check(session())
        expect("charter: history name only warns once released", code == 0 and "UserServiceV2" in out, out + err)
        p.set_config(lifecycle="pre-release", allowedHistoryNames=["UserServiceV2"])
        code, out, err = p.check(session())
        expect("charter: a name in allowedHistoryNames passes", code == 0, out + err)
        p.set_config(allowedHistoryNames=[])
        f.unlink()
    pattern_file = write(p.root / "src" / "accounts.ts",
                         "export interface NewAccountBody {\n  email: string;\n}\n\n"
                         "export class MembersBackupTile {}\n\nexport class MembersTile {}\n")
    p.set_config(lifecycle="pre-release", allowedHistoryPatterns=["^New[A-Z]", "Backup"])
    code, out, err = p.check(session())
    expect("charter: names matching allowedHistoryPatterns pass", "history word" not in err, out + err)
    p.set_config(allowedHistoryPatterns=["^New[A-Z]"])
    code, _, err = p.check(session())
    expect("charter: allowedHistoryPatterns accepts only the names it matches",
           code == 2 and "MembersBackupTile" in err and "NewAccountBody" not in err, err)
    p.set_config(allowedHistoryPatterns=["(unclosed"])
    code, _, err = p.check(session())
    expect("charter: an invalid allowedHistoryPatterns entry blocks with its error",
           code == 2 and "'(unclosed' is not a valid regular expression" in err, err)
    p.set_config(allowedHistoryPatterns=[])
    pattern_file.unlink()
    write(p.root / "docs" / "ok.md", "# Notes\n")
    p.set_config(verifyCommands=[{"name": "failing build", "command": "exit 3"}])
    code, _, err = p.check(session())
    expect("verify: a failing build or test command blocks", code == 2 and "verify: failing build" in err, err)
    p.set_config(verifyCommands=[{"name": "passing build", "command": "exit 0"}])
    code, out, err = p.check(session())
    expect("verify: passing commands let Claude stop", code == 0, out + err)
    p.set_config(verifyCommands=[])
    s = session()
    p.format(p.root / "docs" / "ok.md", s)
    code, _, err = p.check(s, last_message="Done, I updated the notes.")
    expect("report: changed files without a Definition of Done block (AG-35)", code == 2 and "AG-35" in err, err)
    code, out, err = p.check(s, last_message="## Definition of Done\n- Requirements fully met: done")
    expect("report: a Definition of Done lets Claude stop", code == 0, out + err)
    (p.root / "docs" / "ok.md").unlink()
    p.git_reset()


def test_project_checks(p: Project) -> None:
    p.git_reset()
    write(p.root / "docs" / "specs" / "signup.md", "# Signup\n\n- R-SIGN-01 Email required.\n- R-SIGN-02 Code expires.\n")
    write(p.root / "tests" / "signup.test.ts", "it('R-SIGN-01 rejects a missing email', () => {});\n")
    code, out, err = p.check(session())
    expect("traceability: off while requirements.docs is empty", "AG-38" not in err, out + err)
    p.set_config(requirements={"docs": ["docs/specs/**/*.md"], "idPattern": r"R-[A-Z]+-\d{2}",
                               "testGlobs": ["**/*.test.ts"]})
    code, out, err = p.check(session(), last_message="## Definition of Done\n- R-SIGN-01 done")
    expect("traceability: a requirement of another slice is reported, not blocked",
           "AG-38" not in err and "R-SIGN-02" in out, out + err)
    code, _, err = p.check(session(), last_message="## Definition of Done\n- R-SIGN-02 implemented")
    expect("traceability: a requirement the agent worked on and no test cites blocks (AG-38)",
           code == 2 and "R-SIGN-02" in err and "R-SIGN-01 " not in err, err)
    write(p.root / "tests" / "expiry.test.ts", "it('R-SIGN-02 refuses an expired code', () => {});\n")
    code, out, err = p.check(session())
    expect("traceability: every requirement cited lets Claude stop", "AG-38" not in err, out + err)
    p.set_config(requirements={"docs": [], "idPattern": "", "testGlobs": []})
    for name in ("docs/specs/signup.md", "tests/signup.test.ts", "tests/expiry.test.ts"):
        (p.root / name).unlink()
    p.git_reset()

    p.set_config(translations={"globs": ["i18n/**/*.json"], "exemptKeys": ["footer.*"]})
    write(p.root / "i18n" / "fr.json", json.dumps({
        "code": {"expires": "Le code expire dans {{minutes}} minutes.", "count": "{n, plural, =0 {aucun} other {# codes}}",
                 "printf": "Étape %1$d"},
        "footer": {"year": "© 2026"},
    }, ensure_ascii=False))
    code, out, err = p.check(session())
    expect("translations: numbers inside placeholders and exempt keys pass", "CQ-23" not in err, out + err)
    write(p.root / "i18n" / "en.json", json.dumps({"code": {"expires": "The code expires in 15 minutes."}}))
    code, _, err = p.check(session())
    expect("translations: a number typed into the text blocks (CQ-23)",
           code == 2 and "code.expires" in err and "en.json" in err and "fr.json" not in err, err)
    p.set_config(translations={"globs": [], "exemptKeys": []})
    shutil.rmtree(p.root / "i18n")
    p.git_reset()


def test_agents(p: Project) -> None:
    """Each agent is checked on its own work; findings come back right after an edit."""
    p.git_reset()
    s = session()
    mine = write(p.root / "docs" / "sub-notes.md", "# Notes\n\nTODO: finish\n")
    p.format(mine, s, agent="sub1")
    write(p.root / "docs" / "main-notes.md", "# Main\n")
    p.format(p.root / "docs" / "main-notes.md", s)
    code, out, err = p.check(s, last_message="## Definition of Done\n- done")
    expect("agents: the main agent is not blocked by a subagent's unfinished file", code == 0, out + err)
    code, _, err = p.check(s, agent="sub1", last_message="## Definition of Done\n- done")
    expect("agents: a subagent is blocked by its own unfinished file (SubagentStop)",
           code == 2 and "sub-notes.md" in err and "main-notes.md" not in err, err)
    write(mine, "# Notes\n\nDone.\n")
    code, out, err = p.check(s, agent="sub1", active=True, last_message="Status: in progress, waiting for review")
    expect("agents: the subagent may stop once its own work is clean", code == 0, out + err)
    for f in (mine, p.root / "docs" / "main-notes.md"):
        f.unlink()

    s = session()
    sh(["git", "add", "-A"], p.root, env=p.env)
    sh(["git", "commit", "-qm", "base", "--allow-empty"], p.root, env=p.env)
    tree = p.root / ".claude" / "worktrees" / "agent-w1"
    sh(["git", "worktree", "add", "-q", "-b", "w1", str(tree)], p.root, env=p.env)
    wt_file = write(tree / "docs" / "wt.md", "# Worktree\n\nTODO: finish\n")
    p.hook("edit", {"session_id": s, "hook_event_name": "PostToolUse", "tool_name": "Write", "cwd": str(tree),
                    "agent_id": "w1", "tool_input": {"file_path": str(wt_file)}})
    code, _, err = p.hook("check", {"session_id": s, "hook_event_name": "SubagentStop", "cwd": str(tree),
                                    "agent_id": "w1", "stop_hook_active": False, "background_tasks": [],
                                    "last_assistant_message": "## Definition of Done\n- done"})
    expect("worktree: a subagent in its own worktree is checked on its own files there",
           code == 2 and "wt.md" in err, err)
    code, out, err = p.check(s, last_message="## Definition of Done\n- done")
    expect("worktree: the main agent is not checked on a worktree's files", "wt.md" not in out + err, out + err)
    sh(["git", "worktree", "remove", "--force", str(tree)], p.root, env=p.env)

    s = session()
    f = write(p.root / "docs" / "edit.md", "# Edit\n\nFIXME later\n")
    code, _, err = p.format(f, s, agent="sub2")
    expect("edit: a finding goes back to the agent right after the edit (exit 2)",
           code == 2 and "unfinished-work marker" in err, err)
    f.unlink()

    write(p.root / "src" / "rules.ts",
          "export const rules = {\n  'no-explicit-any': 'error', // TS-27: suppress with a justified eslint-disable "
          "comment\n};\n")
    code, out, err = p.check(session())
    expect("charter: a comment that mentions eslint-disable is not a suppression", "eslint-disable" not in err,
           out + err)
    (p.root / "src" / "rules.ts").unlink()

    p.set_config(verifyCommands=[{"name": "failing build", "command": "exit 3"}])
    write(p.root / "docs" / "x.md", "# X\n")
    s = session()
    p.format(write(p.root / "docs" / "busy.md", "# Busy\n"), s, agent="bg1")
    code, out, err = p.check(s)
    expect("verify: build and tests wait while another agent has unfinished files",
           code == 0 and "Other agents have unfinished files" in out, out + err)
    (p.root / "docs" / "busy.md").unlink()
    p.set_config(verifyCommands=[])
    (p.root / "docs" / "x.md").unlink()

    code, out, _ = p.prompt()
    expect("prompt: the reply language is recalled at every turn", code == 0 and "reply to the human in fr" in out,
           out)
    code, out, _ = sh([sys.executable, str(p.root / ".claude" / "nrx3-standards" / "hooks" / "standards_check.py"),
                       "--cli"], p.root, env=dict(p.env, CLAUDE_PROJECT_DIR=str(p.root), PYTHONIOENCODING="utf-8"))
    expect("cli: agents without hooks can run the same checks", code == 0 and "green" in out, out)
    p.git_reset()


def test_hygiene_forms() -> None:
    """The suppression forms AGENTS.md AG-27 gives are the ones the tools honour."""
    sys.path.insert(0, str(KIT / "template" / "claude" / "nrx3-standards" / "hooks"))
    import hygiene
    expect("hygiene: SQL reason before the directive is accepted",
           hygiene.suppression_problem("SELECT * FROM t; -- export needs every column -- noqa: AM04") is None)
    expect("hygiene: SQL directive before the reason is refused (SQLFluff would not read it)",
           hygiene.suppression_problem("SELECT * FROM t; -- noqa: AM04 -- export") is not None)
    expect("hygiene: a Flyway migration name is not a history word",
           hygiene.FLYWAY_MIGRATION.match("V001__create_orders.sql") is not None)
    split = ["#[expect(", "    clippy::too_many_lines,", '    reason = "one table of every case"', ")]", "fn f() {}"]
    expect("hygiene: an #[expect] the formatter split over lines keeps its reason",
           not any(hygiene.suppression_problem(line) for line in hygiene.statements(split)),
           str(hygiene.statements(split)))
    expect("hygiene: squawk-ignore needs its reason on the same line (AG-27)",
           hygiene.suppression_problem("-- squawk-ignore require-lock-timeout") is not None
           and hygiene.suppression_problem("-- squawk-ignore require-lock-timeout -- set by the runner") is None)
    expect("hygiene: a skipped test quoted in a string is a sample, not a skipped test (AG-36)",
           not hygiene.SKIPPED_TEST.search(hygiene.without_strings("  { code: 'context.skip();' },"))
           and hygiene.SKIPPED_TEST.search(hygiene.without_strings("it.skip('parses', () => {")) is not None)
    expect("hygiene: #[allow] is refused even with a reason (AG-27)",
           hygiene.suppression_problem('#[allow(dead_code, reason = "x")]') is not None)
    expect("hygiene: the name without its history word",
           hygiene.without_word("NewOrderForm", "new") == "OrderForm"
           and hygiene.without_word("order-form-old", "old") == "order-form"
           and hygiene.without_word("UserServiceV2", "v2") == "UserService", "")


def test_added_lines(tmp: Path, env: dict) -> None:
    """Only the lines an agent adds are judged: whatever the file name, and for committed work too."""
    sys.path.insert(0, str(KIT / "template" / "claude" / "nrx3-standards" / "hooks"))
    import hygiene
    root = tmp / "diff-project"
    root.mkdir()
    for cmd in (["git", "init", "-q"], ["git", "config", "user.email", "t@example.com"],
                ["git", "config", "user.name", "t"]):
        sh(cmd, root, env=env)
    names = ["plain.ts", "café.ts", "my file.ts"]
    for name in names:
        write(root / "src" / name, "// TODO legacy note\nexport const a = 1;\n")
    sh(["git", "add", "-A"], root, env=env)
    sh(["git", "commit", "-q", "-m", "base"], root, env=env)
    base = sh(["git", "rev-parse", "HEAD"], root, env=env)[1].strip()
    for name in names:
        with (root / "src" / name).open("a", encoding="utf-8", newline="\n") as handle:
            handle.write("export const b = 2;\n")
    files = [(root / "src" / n).resolve() for n in names]
    added = hygiene.added_lines(root.resolve(), files, 60)
    expect("hygiene: only added lines, for names with accents and spaces",
           all(added.get(f) == ["export const b = 2;"] for f in files), str(added))
    sh(["git", "commit", "-q", "-am", "agent work"], root, env=env)
    added = hygiene.added_lines(root.resolve(), files, 60, base)
    expect("hygiene: committed work is compared with where the agent started",
           all(added.get(f) == ["export const b = 2;"] for f in files), str(added))


def test_scope(tmp: Path, env: dict) -> None:
    """Each agent answers for what it changed, never for the human's or another agent's unfinished work."""
    root = tmp / "scope-project"
    root.mkdir()
    for cmd in (["git", "init", "-q"], ["git", "config", "user.email", "t@example.com"],
                ["git", "config", "user.name", "t"]):
        sh(cmd, root, env=env)
    sh([sys.executable, str(KIT / "install.py"), "--target", str(root), "--lifecycle", "pre-release"], KIT, env=env)
    p = Project(root, env)
    done = "Definition of Done: done."
    code, out, err = p.check(session(), last_message=done)
    expect("scope: right after install, uncommitted, the kit does not flag its own AGENTS.md", code == 0, out + err)
    p.git_reset()

    s = session()
    write(root / "notes" / "wip.md", "# WIP\n\nTODO: the human's own draft\n")
    p.hook("session", {"session_id": s, "hook_event_name": "SessionStart", "source": "startup"})
    code, out, err = p.check(s)
    expect("scope: the main agent is not checked on a turn where it changed nothing", code == 0, out + err)
    code, out, err = p.hook("check", {"session_id": s, "hook_event_name": "SubagentStop", "agent_id": "rev1",
                                      "agent_type": "standards-reviewer", "stop_hook_active": False,
                                      "last_assistant_message": "Findings: none."})
    expect("scope: a read-only reviewer is not checked on files it did not write", code == 0, out + err)
    write(root / "notes" / "mine.md", "# Mine\n")
    p.format(root / "notes" / "mine.md", s)
    code, out, err = p.check(s, last_message=done)
    expect("scope: the main agent is checked on its change, not on the human's draft",
           code == 0 and "wip.md" not in err, out + err)

    sub = write(root / "notes" / "sub.md", "# Sub\n\nTODO: unfinished\n")
    p.format(sub, s, agent="dev7")
    for attempt in range(4):
        code, out, err = p.check(s, active=attempt > 0, last_message=done, agent="dev7")
    expect("scope: a subagent may stop after its refusals", code == 0 and "still red" in out, out + err)
    code, out, err = p.check(s, last_message=done)
    expect("scope: its red files are reported to the main agent, not charged to it",
           code == 0 and "dev7" in out and "sub.md" in out, out + err)
    sub.unlink()
    p.git_reset()

    s = session()
    p.hook("session", {"session_id": s, "hook_event_name": "SessionStart", "source": "startup"})
    lost = write(root / "notes" / "lost.md", "# Lost\n\nTODO: left by a crashed agent\n")
    p.format(lost, s, agent="dev9")
    state = Path(tempfile.gettempdir()) / "nrx3-standards" / s / "edited-dev9"
    old = time.time() - 2 * 3600
    os.utime(state, (old, old))
    code, out, err = p.check(s, last_message=done)
    expect("scope: the files of a subagent that never finished become the main agent's",
           code == 2 and "lost.md" in err, out + err)
    lost.unlink()
    p.git_reset()

    s = session()
    p.hook("session", {"session_id": s, "hook_event_name": "SessionStart", "source": "startup"})
    write(root / "notes" / "merged.md", "# Merged\n\nFIXME: from a branch\n")
    sh(["git", "add", "-A"], root, env=env)
    sh(["git", "commit", "-q", "-m", "merge a branch"], root, env=env)
    code, out, err = p.check(s, last_message=done)
    expect("scope: work merged since the last stop is checked", code == 2 and "merged.md" in err, out + err)
    (root / "notes" / "merged.md").unlink()
    p.git_reset()


def test_guard_shell() -> None:
    """Reading through the shell passes; writing code or the standards through it does not (seen in simulations)."""
    sys.path.insert(0, str(KIT / "template" / "claude" / "nrx3-standards" / "hooks"))
    import standards_guard as guard
    root, config = Path("/project").resolve(), {"programmingLanguages": ["ts-js"], "exclude": ["**/node_modules/**"]}
    PUSH = "git " + "push"  # noqa: N806
    cases = {
        "ls node_modules 2>/dev/null | head -3; cat .dependency-cruiser.cjs | head -60": None,
        "node -v; sed -n 80,400p eslint.config.mjs | grep -n rule": None,
        "python .claude/nrx3-standards/hooks/standards_check.py --cli": None,
        "npm test > out.txt 2>&1": None,
        "cat > docs/project-map.md <<'EOF'\n# Map\nEOF": None,
        "cd src && cat > errors.ts <<'EOF'\nexport const a = 1;\nEOF": "deny",
        "python - <<'EOF'\np = 'src/web/a.ts'\nopen(p, 'w').write('x')\nEOF": "deny",
        "sed -i 's/a/b/' src/x.ts": "deny",
        "echo '{}' > eslint.config.mjs": "ask",
        "rm .claude/nrx3-standards/config.json": "ask",
        "rm src/old.ts": None,
        "mv src/a.ts src/b.ts": None,
        "cp src/old.ts /tmp/keep.txt": None,
        'git commit -m "Move helper -> utils.ts"': None,
        'grep -rn "=> handler.ts" src': None,
        "git commit -F - <<'EOF'\nUse writeFile in export.ts\nEOF": None,
        "echo x >> AGENTS.md": "ask",
        "echo '{}' > .claude/settings.local.json": "ask",
        PUSH + " --force origin main": "ask",
        "cd web && " + PUSH: "ask",
        "git commit -m '" + PUSH + " later'": None,
    }
    config["askCommands"] = [PUSH]
    for command, expected in cases.items():
        verdict = guard.decide(command, root, config)
        label = command.replace(PUSH, "<push>").splitlines()[0][:50]
        expect(f"guard: {label!r} -> {expected}", (verdict[0] if verdict else None) == expected, str(verdict))


def test_guard_edits(p: Project) -> None:
    """Edits that weaken a check in files the project changes often are shown to the human; the others pass."""
    def decision(out: str) -> str | None:
        return json.loads(out)["hookSpecificOutput"]["permissionDecision"] if out.strip() else None

    write(p.root / "tsconfig.json", '{\n  "compilerOptions": {\n    "strict": true,\n    "outDir": "dist"\n  }\n}\n')
    write(p.root / "package.json", '{\n  "name": "x",\n  "scripts": {"lint": "eslint ."}\n}\n')
    cases = [
        ("tsconfig.json", '"strict": true', '"strict": false', "ask"),
        ("tsconfig.json", '"outDir": "dist"', '"outDir": "build"', None),
        ("package.json", '"lint": "eslint ."', '"lint": "echo skip"', "ask"),
        ("package.json", '"name": "x"', '"name": "y"', None),
        ("AGENTS.md", "WK-01", "WK-1", "ask"),
    ]
    for name, old, new, expected in cases:
        _, out, _ = p.guard("Edit", {"file_path": str(p.root / name), "old_string": old, "new_string": new})
        expect(f"guard: Edit {name} {old!r} -> {new!r} gives {expected}", decision(out) == expected, out)
    (p.root / "tsconfig.json").unlink()
    (p.root / "package.json").unlink()


def test_upgrade(tmp: Path, env: dict) -> None:
    """A project installed with kit 1.x moves to 2.0 without losing its parameters or its own hooks."""
    root = tmp / "old-project"
    root.mkdir()
    sh(["git", "init", "-q"], root, env=env)
    write(root / "AGENTS.md", "# Project notes\n\nOur own instructions.\n")
    write(root / ".claude" / "rules" / "nrx3-standards" / "agent-conduct.md", "old charter\n")
    write(root / ".claude" / "nrx3-standards" / "config.json", json.dumps(
        {"lifecycle": "released", "workingDocs": {"references": ["docs/ref/"], "intent": []},
         "verifyCommands": [{"name": "tests", "command": "npm test"}], "typeCheck": False,
         "exclude": ["**/node_modules/**"]}))
    write(root / ".claude" / "settings.json", json.dumps({"hooks": {"Stop": [{"hooks": [
        {"type": "command", "command": "echo project-hook"},
        {"type": "command", "command": "bash x/.claude/nrx3-standards/hooks/launch.sh check"}]}]}}))
    code, out, err = sh([sys.executable, str(KIT / "install.py"), "--target", str(root), "--lifecycle", "released",
                         "--langs", "go"], KIT, env=env)
    config = json.loads((root / ".claude" / "nrx3-standards" / "config.json").read_text(encoding="utf-8"))
    settings = json.loads((root / ".claude" / "settings.json").read_text(encoding="utf-8"))
    stop_commands = [h["command"] for g in settings["hooks"]["Stop"] for h in g["hooks"]]
    agents_md = (root / "AGENTS.md").read_text(encoding="utf-8")
    expect("upgrade: installer runs on a 1.x project", code == 0, out + err)
    expect("upgrade: workingDocs moves into docs, other parameters kept",
           config["docs"]["references"] == ["docs/ref/"] and "workingDocs" not in config
           and config["verifyCommands"][0]["name"] == "tests", json.dumps(config))
    expect("upgrade: the old charter file is removed",
           not (root / ".claude" / "rules" / "nrx3-standards" / "agent-conduct.md").exists())
    expect("upgrade: the kit's old hook entry is replaced, the project's own hook kept",
           "echo project-hook" in stop_commands and sum("launch.sh" in c for c in stop_commands) == 1,
           str(stop_commands))
    expect("upgrade: the project's own AGENTS.md text is kept", "Our own instructions." in agents_md, agents_md)
    expect("upgrade: 1.x typeCheck false becomes true, agent worktrees are excluded",
           config["typeCheck"] is True and ".claude/worktrees/**" in config["exclude"]
           and "**/node_modules/**" in config["exclude"], json.dumps(config))


def test_installer_merges(tmp: Path, env: dict) -> None:
    """package.json keeps what the project declares; a broken JSON file stops the installer before any write."""
    root = tmp / "web-project"
    (root / "frontend").mkdir(parents=True)
    sh(["git", "init", "-q"], root, env=env)
    (root / "frontend" / "package.json").write_text(
        '{\n\t"name": "web",\n\t"dependencies": {"typescript": "^4.9.0"},\n\t"devDependencies": {}\n}\n',
        encoding="utf-8")
    code, out, err = sh([sys.executable, str(KIT / "install.py"), "--target", str(root), "--lifecycle",
                         "pre-release", "--langs", "angular", "--web-dir", "frontend"], KIT, env=env)
    text = (root / "frontend" / "package.json").read_text(encoding="utf-8")
    package = json.loads(text)
    expect("installer: a tool the project declares keeps its version, and the gap is reported",
           code == 0 and "typescript" not in package["devDependencies"] and "typescript ^4.9.0 kept" in out
           and "eslint" in package["devDependencies"], out + err + text)
    expect("installer: package.json keeps its tab indentation", "\n\t\"name\"" in text, text[:80])
    angular = (root / ".claude" / "rules" / "nrx3-standards" / "angular-dev.md").read_text(encoding="utf-8")
    expect("installer: Angular rule paths start at the web folder", '"frontend/src/**/*.ts"' in angular,
           angular[:300])
    own = tmp / "own-eslint-project"
    own.mkdir()
    sh(["git", "init", "-q"], own, env=env)
    (own / "package.json").write_text('{"name": "own", "devDependencies": {"eslint": "^10.0.0"}}\n', encoding="utf-8")
    (own / "eslint.config.mjs").write_text("export default [];\n", encoding="utf-8")
    code, out, err = sh([sys.executable, str(KIT / "install.py"), "--target", str(own), "--lifecycle",
                         "pre-release", "--langs", "react"], KIT, env=env)
    dev = json.loads((own / "package.json").read_text(encoding="utf-8"))["devDependencies"]
    expect("installer: a project with its own ESLint config gets no plugin only the kit's config imports",
           code == 0 and "eslint-plugin-jsx-a11y-x" not in dev and "globals" not in dev and "knip" in dev
           and "eslint-plugin-jsx-a11y-x@0.2.1" in out and list(dev) == sorted(dev), out + err + str(dev))
    write(own / ".prettierignore", ".claude/\n# nrx3 standards: the kit's files\nAGENTS.md\nCLAUDE.md\n")
    sh([sys.executable, str(KIT / "install.py"), "--target", str(own), "--lifecycle", "pre-release", "--langs",
        "react"], KIT, env=env)
    ignore = (own / ".prettierignore").read_text(encoding="utf-8")
    agents = (own / "AGENTS.md").read_text(encoding="utf-8")
    expect("installer: AGENTS.md is no longer left out of Prettier; its kit block carries prettier-ignore marks",
           "AGENTS.md" not in ignore and "CLAUDE.md" not in ignore and ".claude/" in ignore
           and agents.count("<!-- prettier-ignore-start -->") == 1, ignore + agents[:300])
    broken = tmp / "broken-project"
    (broken / ".claude").mkdir(parents=True)
    sh(["git", "init", "-q"], broken, env=env)
    (broken / ".claude" / "settings.json").write_text("{ not json", encoding="utf-8")
    code, out, err = sh([sys.executable, str(KIT / "install.py"), "--target", str(broken), "--lifecycle",
                         "released"], KIT, env=env)
    expect("installer: an invalid settings.json stops it before it writes anything",
           code != 0 and not (broken / "AGENTS.md").exists() and "Nothing was written" in (out + err), out + err)


def test_postgresql(tmp: Path, env: dict) -> None:
    root = tmp / "pg-project"
    root.mkdir()
    for cmd in (["git", "init", "-q"], ["git", "config", "user.email", "test@example.com"],
                ["git", "config", "user.name", "test"]):
        sh(cmd, root, env=env)
    sh([sys.executable, str(KIT / "install.py"), "--target", str(root), "--lifecycle", "pre-release",
        "--langs", "postgresql"], KIT, env=env)
    rules = {p.name for p in (root / ".claude" / "rules" / "nrx3-standards").glob("*.md")}
    config = json.loads((root / ".claude" / "nrx3-standards" / "config.json").read_text(encoding="utf-8"))
    sqlfluff_cfg = (root / ".sqlfluff").read_text(encoding="utf-8") if (root / ".sqlfluff").exists() else ""
    expect("postgresql: installer copies postgresql-dev.md, not tsql-dev.md",
           "postgresql-dev.md" in rules and "tsql-dev.md" not in rules, str(sorted(rules)))
    expect("postgresql: dialect postgres in config and .sqlfluff",
           config.get("sqlDialect") == "postgres" and "dialect = postgres" in sqlfluff_cfg, sqlfluff_cfg)
    if not shutil.which("sqlfluff", path=env.get("PATH")):
        return record("SKIP", "postgresql lint", "sqlfluff not on PATH (pip install sqlfluff)")
    p = Project(root, env)
    p.git_reset()
    write(root / "db" / "q.sql", "SELECT now()::date AS today, id FROM app.orders\nwhere id > 0;\n")
    code, _, err = p.check(session())
    expect("postgresql: stop hook blocks on sqlfluff finding (postgres dialect)", code == 2 and "sqlfluff" in err, err)
    write(root / "db" / "q.sql", "SELECT\n    id,\n    now()::date AS today\nFROM app.orders\nWHERE id > 0;\n")
    code, out, err = p.check(session())
    expect("postgresql: PostgreSQL-only syntax (::) passes with the postgres dialect", code == 0, out + err)
    expect("postgresql: installer copies .squawk.toml", (root / ".squawk.toml").exists())
    if not shutil.which("squawk", path=env.get("PATH")):
        return record("SKIP", "postgresql migrations", "squawk not on PATH (pip install squawk-cli)")
    p.git_reset()
    p.set_config(migrations=["db/migrations/**"])
    locking = "CREATE INDEX order_customer_idx ON app.customer_order (customer_id);\n"
    write(root / "db" / "migrations" / "003_index.sql", locking)
    code, out, err = p.check(session())
    expect("postgresql: before release, migrations are not checked for locks (PG-24)",
           code == 0 and "squawk" not in err, out + err)
    p.set_config(lifecycle="released")
    p.git_reset()
    write(root / "db" / "migrations" / "004_index.sql", locking)
    code, _, err = p.check(session())
    expect("postgresql: once released, a locking migration blocks (PG-24)",
           code == 2 and "require-concurrent-index-creation" in err and "require-lock-timeout" in err, err)
    write(root / "db" / "migrations" / "004_index.sql",
          "SET lock_timeout = '1s';\nSET statement_timeout = '5s';\n"
          "-- squawk-ignore ban-concurrent-index-creation-in-transaction -- run outside a transaction\n"
          "CREATE INDEX CONCURRENTLY order_customer_idx ON app.customer_order (customer_id);\n")
    code, out, err = p.check(session())
    expect("postgresql: a migration without long locks passes (PG-24)", code == 0, out + err)
    write(root / "db" / "queries" / "q2.sql", locking)
    code, out, err = p.check(session())
    expect("postgresql: files outside `migrations` are not checked by squawk", "squawk" not in err, out + err)
    p.git_reset()
    p.set_config(generated=["db/migrations/**"])
    write(root / "db" / "migrations" / "005_generated.sql",
          'CREATE TABLE "Player" ("Id" integer PRIMARY KEY);\nCREATE INDEX "Player_idx" ON "Player" ("Id");\n')
    code, out, err = p.check(session())
    expect("postgresql: a generated migration skips SQLFluff, Squawk still checks it (PG-20, PG-24)",
           code == 2 and "squawk" in err and "sqlfluff" not in err, out + err)


def main() -> None:
    keep = "--keep" in sys.argv
    tmp = Path(tempfile.mkdtemp(prefix="nrx3-kit-test-"))
    env = dict(os.environ)
    try:
        project = test_installer(tmp, env)
        project.git_reset()
        test_session(project)
        test_guard(project)
        test_guard_edits(project)
        test_charter_checks(project)
        test_project_checks(project)
        test_agents(project)
        test_hygiene_forms()
        test_guard_shell()
        test_upgrade(tmp, env)
        test_installer_merges(tmp, env)
        test_added_lines(tmp, env)
        test_scope(tmp, env)
        test_excluded(project)
        test_go(project)
        test_rust(project)
        test_sql(project)
        test_ts(project)
        test_csharp_with_shim(project, tmp)
        test_missing_tool(project)
        test_postgresql(tmp, env)
    finally:
        if keep:
            print(f"\nScratch project kept: {tmp}")
        else:
            shutil.rmtree(tmp, ignore_errors=True)
    counts = {s: sum(1 for r in RESULTS if r[0] == s) for s in ("PASS", "FAIL", "SKIP")}
    print(f"\n{counts['PASS']} passed, {counts['FAIL']} failed, {counts['SKIP']} skipped")
    sys.exit(1 if counts["FAIL"] else 0)


if __name__ == "__main__":
    main()
