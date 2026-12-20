"""nrx3 standards, Stop and SubagentStop hook: verify an agent's work before it may stop.

Each agent is checked on its own work, and only when it changed something:
- a subagent working in the main tree: the files it wrote or edited;
- a subagent in its own git worktree: every file changed there since it started, committed or not;
- the main agent: the files changed since it last finished (the working tree and the commits since, a merge included),
  minus those another agent is still working on and those a subagent gave up on (reported instead). A turn that
  changed nothing is not checked.
1. the charter checks of hygiene.py (leftovers, unfinished markers, skipped tests, suppressions without a reason,
   history names; AGENTS.md);
2. the language tools of the languages the project enables, on those files (or their package or crate);
3. the checks on the project's own documents (project_checks.py): requirements cited by tests, numbers typed into
   translations, each off until its parameter is set;
4. the project's build, test and whole-project tool commands (`verifyCommands`), skipped while another agent has
   unfinished files, since its unfinished work would make them fail;
5. when the agent changed files since its last accepted stop, the report (Definition of Done or a Status line) in
   its last message.
Red means the agent may not stop yet: the hook blocks with the findings (exit code 2, output on stderr). After
`maxStopBlocks` blocks in a row the agent may stop and is told to report what is still red.

Agents other than Claude Code run the same checks by hand: `python .claude/nrx3-standards/hooks/standards_check.py
--cli` checks every changed file in the working tree (`--cli --base <commit>`: and every file changed since that
commit, for merged work) and exits 1 when something is red.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import common as c
import hygiene
import project_checks


def group_by(files: list[Path], root: Path, marker) -> dict[Path, list[Path]]:
    groups: dict[Path, list[Path]] = {}
    for file in files:
        base = c.find_up(file, root, marker)
        if base is not None:
            groups.setdefault(base, []).append(file)
    return groups


def rel(files: list[Path], base: Path) -> list[str]:
    return [f.relative_to(base).as_posix() for f in files]


class Report:
    def __init__(self, event: dict, config: dict):
        self.event = event
        self.config = config
        self.failures: list[str] = []
        self.notes: list[str] = []

    def missing(self, tool: str, what: str) -> None:
        message = f"{what}: {tool} not found, check skipped."
        if self.config.get("missingTool") == "block":
            self.failures.append(message + " (config missingTool=block)")
        elif c.notice_once(self.event, "check-" + tool):
            self.notes.append(message)

    def result(self, title: str, code: int, output: str) -> None:
        if code != 0:
            self.failures.append(f"### {title} (exit {code})\n{c.trim(output)}")


def check_csharp(files, root, timeout, report):
    tool = c.which("dotnet")
    if not tool:
        return report.missing("dotnet", "C# standards")
    projects = group_by(files, root, lambda d: any(d.glob("*.csproj")))
    for base, group in projects.items():
        project = sorted(base.glob("*.csproj"))[0]
        # The build runs the compiler and the analyzers (Directory.Build.props, .globalconfig); format does not.
        restored = (base / "obj" / "project.assets.json").exists()
        build = [tool, "build", str(project), "-nologo", "-v:q"] + (["--no-restore"] if restored else [])
        report.result(f"dotnet build, analyzers as errors ({project.name})", *c.run(build, base, timeout))
        cmd = [tool, "format", str(project), "--verify-no-changes", "--include", *rel(group, base)]
        report.result(f"dotnet format --verify-no-changes ({project.name})", *c.run(cmd, base, timeout))


def check_go(files, root, timeout, report):
    gofmt, go = c.which("gofmt"), c.which("go")
    if not gofmt:
        report.missing("gofmt", "Go formatting")
    else:
        code, out = c.run([gofmt, "-l", *map(str, files)], root, timeout)
        if code != 0 or out.strip():
            report.failures.append("### gofmt -l (files not formatted)\n" + c.trim(out))
    if not go:
        return report.missing("go", "go vet")
    golangci, deadcode = c.which("golangci-lint"), c.which("deadcode")
    if not golangci:
        report.missing("golangci-lint", "Go lint (go install github.com/golangci/golangci-lint/v2/cmd/"
                                        "golangci-lint@v2.13.2); go vet runs instead")
    for module, group in group_by(files, root, lambda d: (d / "go.mod").exists()).items():
        packages = sorted({"./" + (f.parent.relative_to(module).as_posix() or ".") for f in group})
        packages = [p if p != "./." else "." for p in packages]
        if golangci:  # per package, never per file: a file alone does not type-check (it includes go vet)
            report.result(f"golangci-lint ({module.name})",
                          *c.run([golangci, "run", "--path-mode=abs", *packages], module, timeout))
        else:
            report.result(f"go vet ({module.name})", *c.run([go, "vet", *packages], module, timeout))
        if deadcode and _has_main_package(module):
            code, out = c.run([deadcode, "./..."], module, timeout)  # exits 0 even when it finds dead code
            if code != 0 or out.strip():
                report.failures.append(f"### deadcode ({module.name}): unreachable functions (AG-16)\n{c.trim(out)}")


def _has_main_package(module: Path) -> bool:
    for file in module.rglob("*.go"):
        if "vendor" in file.parts:
            continue
        head = file.read_text(encoding="utf-8", errors="replace")[:4000]
        if re.search(r"^package main\b", head, re.M):
            return True
    return False


def check_rust(files, root, timeout, report):
    cargo = c.which("cargo")
    if not cargo:
        return report.missing("cargo", "Rust standards")
    for crate in group_by(files, root, lambda d: (d / "Cargo.toml").exists()):
        manifest = str(crate / "Cargo.toml")
        report.result(f"cargo fmt --check ({crate.name})",
                      *c.run([cargo, "fmt", "--manifest-path", manifest, "--check"], crate, timeout))
        report.result(f"cargo clippy -D warnings ({crate.name})",
                      *c.run([cargo, "clippy", "--manifest-path", manifest, "--all-targets", "--", "-D", "warnings"],
                             crate, timeout))
        machete = c.which("cargo-machete")
        if machete:
            report.result(f"cargo machete, unused dependencies ({crate.name})", *c.run([machete, str(crate)], crate,
                                                                                         timeout))


def eslint_major(eslint: str, cwd: Path, timeout: int) -> int:
    code, out = c.run([eslint, "--version"], cwd, timeout)
    match = re.search(r"(\d+)\.", out)
    return int(match.group(1)) if code == 0 and match else 0


def check_ts_js(files, root, timeout, config, report, project_wide: bool):
    def has_node_tools(d: Path) -> bool:
        return (d / "package.json").exists() and c.node_bin(d, "eslint") is not None

    packages = group_by(files, root, has_node_tools)
    if not packages:
        report.missing("node_modules (eslint)", "TS/JS standards: run your package install first")
        return
    for base, group in packages.items():
        eslint = c.node_bin(base, "eslint")
        if eslint:
            cmd = [eslint, "--max-warnings=0"]
            if eslint_major(eslint, base, timeout) >= 9:
                cmd.append("--no-warn-ignored")
            report.result(f"eslint ({base.name})", *c.run(cmd + rel(group, base), base, timeout))
            check_eslint_coverage(group, base, eslint, timeout, config, report)
        else:
            report.missing("eslint", f"TS/JS lint in {base.name}")
        prettier = c.node_bin(base, "prettier")
        if prettier:
            report.result(f"prettier --check ({base.name})",
                          *c.run([prettier, "--check", "--log-level", "warn", *rel(group, base)], base, timeout))
        if project_wide:
            check_ts_js_project(base, timeout, config, report)


KIT_ESLINT_RULES = Path(__file__).resolve().parent.parent / "eslint-rules.json"
TEST_FILE = re.compile(r"(\.(test|spec)\.|(^|/)(e2e|__tests__|testing|test-support)/)")


def check_eslint_coverage(group, base: Path, eslint: str, timeout: int, config: dict, report: Report) -> None:
    """AG-36: a project that keeps its own ESLint config still turns on, as errors, every rule of the kit's config.

    Compared on one changed source file of each kind (.ts, and .tsx for React), with `eslint --print-config`. A rule
    the human agreed to leave out is listed in `eslintRulesOff` with its reason.
    """
    try:
        kit = json.loads(KIT_ESLINT_RULES.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return
    langs = config.get("programmingLanguages", [])
    profile = "angular" if "angular" in langs else "react" if "react" in langs else "ts-js"
    off = config.get("eslintRulesOff") or {}
    for kind, expected in (kit.get(profile) or {}).items():
        sample = next((f for f in group if f.suffix == "." + kind
                       and not TEST_FILE.search(c.relative(f, base) or f.name)), None)
        if sample is None:
            continue
        code, output = c.run([eslint, "--print-config", c.relative(sample, base) or str(sample)], base, timeout)
        try:
            rules = json.loads(output[output.index("{"):]).get("rules", {})
        except ValueError:
            report.result(f"eslint --print-config ({base.name})", code or 1, output)
            return
        active = {name for name, value in rules.items()
                  if (value[0] if isinstance(value, list) and value else value) in (2, "error")}
        missing = [rule for rule in expected if rule not in active and rule not in off]
        if missing:
            report.result(
                f"kit ESLint rules missing from the project's ESLint config (AG-36, {base.name})", 1,
                f"{len(missing)} rule(s) of the kit's {profile} config are off, or not errors, for "
                f"{c.relative(sample, base)}: {', '.join(missing)}.\nMerge them from tool-configs/{profile}/"
                "eslint.config.mjs of nrx3-foundation (thresholds may differ: only the rule is compared), or, "
                "if the human agrees to leave one out, list it in eslintRulesOff in "
                ".claude/nrx3-standards/config.json with the reason.")


def check_ts_js_project(base: Path, timeout: int, config: dict, report: Report) -> None:
    """Whole-package tools: types, dead code, duplication, layers. Each runs when its config file is present."""
    tsc = c.node_bin(base, "tsc")
    if config.get("typeCheck", True) and tsc and (base / "tsconfig.json").exists():
        report.result(f"tsc --noEmit ({base.name})", *c.run([tsc, "--noEmit", "-p", "tsconfig.json"], base, timeout))
    knip, jscpd, depcruise = (c.node_bin(base, n) for n in ("knip", "jscpd", "depcruise"))
    if knip and any((base / n).exists() for n in c.KNIP_CONFIGS):
        report.result(f"knip, unused files, exports and dependencies ({base.name})", *c.run([knip], base, timeout))
    if jscpd and (base / ".jscpd.json").exists():
        report.result(f"jscpd, duplicated code ({base.name})", *c.run([jscpd], base, timeout))
    cruiser = next((n for n in c.DEPCRUISE_CONFIGS if (base / n).exists()), None)
    if depcruise and cruiser:
        target = "src" if (base / "src").is_dir() else "."
        report.result(f"dependency-cruiser, layers and cycles ({base.name})",
                      *c.run([depcruise, target, "--config", cruiser], base, timeout))


def check_sql(files, root, timeout, config, report):
    tool = c.which("sqlfluff")
    if not tool:
        return report.missing("sqlfluff", "SQL standards")
    has_config = (root / ".sqlfluff").exists()
    cmd = [tool, "lint", *rel(files, root)] + ([] if has_config else ["--dialect", config.get("sqlDialect", "tsql")])
    report.result("sqlfluff lint", *c.run(cmd, root, timeout))


def check_migrations(files, root, timeout, config, report):
    """PG-24: once released, PostgreSQL migrations on tables in use must not hold long locks (Squawk)."""
    globs = config.get("migrations") or []
    if (config.get("lifecycle") != "released" or "postgresql" not in config.get("programmingLanguages", [])
            or not globs):
        return
    patterns = [c.glob_regex(g) for g in globs]
    migrations = [f for f in files if any(p.match(c.relative(f, root) or "") for p in patterns)]
    if not migrations:
        return
    tool = c.which("squawk")
    if not tool:
        return report.missing("squawk", "PostgreSQL migrations (PG-24; pip install squawk-cli)")
    code, output = c.run([tool, "--reporter", "gcc", *rel(migrations, root)], root, timeout)
    report.result("squawk, locks in PostgreSQL migrations (PG-24; line numbers start at 0)", code, output)


def run_verify_commands(commands: list, root: Path, timeout: int, report: Report) -> None:
    for command in commands:
        text = command.get("command") if isinstance(command, dict) else str(command)
        if not text:
            continue
        name = command.get("name", text) if isinstance(command, dict) else text
        cwd = root / command.get("cwd", ".") if isinstance(command, dict) else root
        try:
            proc = subprocess.run(text, shell=True, cwd=str(cwd), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  stdin=subprocess.DEVNULL, timeout=timeout)
            report.result(f"verify: {name}", proc.returncode, proc.stdout.decode("utf-8", errors="replace"))
        except subprocess.TimeoutExpired:
            report.result(f"verify: {name}", 124, f"timed out after {timeout}s")
        except OSError as error:
            report.result(f"verify: {name}", 127, str(error))


REPORT_MARKERS = re.compile(r"Definition of Done|Status:\W*(in progress|blocked)", re.IGNORECASE)


def blocks_path(event: dict) -> Path:
    return c.state_dir(event) / f"stop-blocks-{c.agent_key(event)}"


def committed_since(root: Path, base: str, timeout: int) -> list[Path]:
    """Files changed by the commits since `base` (an agent's own commits, or a merge) that still exist."""
    if base == "HEAD":
        return []
    code, out = c.git(["diff", "--name-only", "-z", base, "HEAD"], root, timeout)
    if code != 0:
        return []
    return [p for p in ((root / n).resolve() for n in out.split("\0") if n) if p.is_file()]


class Scope:
    """What one agent's stop checks."""

    def __init__(self, files: list[Path], dirty: list[Path], busy: set[str], abandoned: set[str],
                 given_up: dict[str, list[str]]):
        self.files = files
        self.dirty = dirty
        self.busy = busy
        self.abandoned = abandoned
        self.given_up = given_up


def scope_of(event: dict, root: Path, timeout: int) -> Scope | None:
    """The files this agent changed and must answer for; None outside a git repository."""
    dirty = c.changed_files(root, timeout)
    if dirty is None:
        return None
    mine = [Path(f).resolve() for f in c.edited_files(event) if Path(f).is_file()]
    busy, abandoned, given_up = c.other_agents(event)
    if c.is_subagent(event):
        if c.main_tree_path(root) is None:
            files = mine  # in the main tree, what is not in its list is someone else's
        else:
            files = dirty + committed_since(root, c.base_ref(event, root), timeout) + mine  # its own worktree
        return Scope(list(dict.fromkeys(files)), dirty, busy, abandoned, given_up)
    baseline = c.load_baseline(event, root)
    if baseline is None:
        candidates = list(dirty)
    else:
        known = baseline.get("files") or {}
        candidates = [f for f in dirty if known.get(str(f.resolve()), "") != c.file_hash(f)]
        if baseline.get("head") and baseline["head"] != c.head(root):
            candidates += committed_since(root, baseline["head"], timeout)
    set_aside = busy | {str(Path(f).resolve()) for files in given_up.values() for f in files}
    files = [f for f in dict.fromkeys(candidates + mine) if str(f.resolve()) not in set_aside]
    return Scope(files, dirty, busy, abandoned, given_up)


def run_checks(event: dict, config: dict, root: Path, files: list[Path], report: "Report", timeout: int,
               others_busy: bool = False) -> None:
    files = [f for f in files if not c.is_excluded(f, root, config) and not c.is_protected(c.relative(f, root))]
    generated = [f for f in files if c.is_generated(f, root, config)]
    files = [f for f in files if f not in generated]
    by_lang: dict[str, list[Path]] = {}
    for file in files:
        lang = c.language_of(file, config)
        if lang:
            by_lang.setdefault(lang, []).append(file)
    findings, warnings = hygiene.check(root, files, config, timeout, c.base_ref(event, root))
    if findings:
        report.failures.append("### Charter checks (AGENTS.md)\n" + c.trim("\n".join(findings)))
    if warnings:
        report.notes.append("Names to confirm with the human or the reviewer (AG-19): " + "; ".join(warnings[:10]))
    if "csharp" in by_lang:
        check_csharp(by_lang["csharp"], root, timeout, report)
    if "go" in by_lang:
        check_go(by_lang["go"], root, timeout, report)
    if "rust" in by_lang:
        check_rust(by_lang["rust"], root, timeout, report)
    if "ts-js" in by_lang:
        # Whole-package tools wait for the other agents, like verifyCommands: their files are not finished.
        check_ts_js(by_lang["ts-js"], root, timeout, config, report, project_wide=not others_busy)
    if "sql" in by_lang:
        check_sql(by_lang["sql"], root, timeout, config, report)
    sql_files = by_lang.get("sql", []) + [f for f in generated if c.language_of(f, config) == "sql"]
    if sql_files:
        check_migrations(sql_files, root, timeout, config, report)
    if not files:
        return
    code_files = [f for files_of_lang in by_lang.values() for f in files_of_lang]
    claimed = "\n".join([event.get("last_assistant_message") or ""] + [project_checks.read(f) for f in code_files])
    blocking, pending = project_checks.check_traceability(root, config, claimed)
    if blocking:
        report.failures.append("### Requirements you worked on that no test cites (AG-38)\n"
                               + c.trim("\n".join(blocking)))
    if pending and c.notice_once(event, "requirements-pending-" + str(len(pending))):
        report.notes.append(f"{len(pending)} requirement(s) not yet cited by any test (other slices, or forgotten): "
                            + ", ".join(pending[:20]) + ".")
    translations = project_checks.check_translations(root, files, config)
    if translations:
        report.failures.append("### Numbers typed into translations (CQ-23)\n" + c.trim("\n".join(translations)))
    commands = config.get("verifyCommands") or []
    if others_busy:
        report.notes.append("Other agents have unfinished files: the whole-project checks (types, dead code, "
                            "duplication, layers) and the build and test commands (verifyCommands) were not run; "
                            "they run at the next stop once those agents are done.")
    elif commands:
        run_verify_commands(commands, root, timeout, report)
    elif c.notice_once(event, "no-verify-commands"):
        report.notes.append("No build or test command is configured (verifyCommands): the hook did not build or "
                            "test the project.")


def main(event: dict) -> int:
    config = c.load_config()
    root = c.project_dir(event)
    timeout = int(config.get("commandTimeoutSeconds", 300))

    counter = blocks_path(event)
    blocks = int(counter.read_text()) if counter.exists() and event.get("stop_hook_active") else 0

    scope = scope_of(event, root, timeout)
    if scope is None:
        if c.notice_once(event, "no-git"):
            c.emit({"systemMessage": "nrx3 standards: not a git repository, standards checks skipped."})
        return 0

    report = Report(event, config)
    subagent = c.is_subagent(event)
    if not subagent:
        for agent, files in scope.given_up.items():
            report.notes.append(f"Subagent {agent} stopped with red checks on: " + ", ".join(
                c.relative(Path(f), root) or f for f in files[:15]) + ". Fix them or tell the human.")
        if scope.abandoned and c.notice_once(event, "abandoned-" + str(len(scope.abandoned))):
            report.notes.append(f"{len(scope.abandoned)} file(s) of a subagent that never finished are checked as "
                                "yours.")
    if scope.files:
        run_checks(event, config, root, scope.files, report, timeout, others_busy=bool(scope.busy))
    if c.edited_files(event) and not REPORT_MARKERS.search(event.get("last_assistant_message") or ""):
        report.failures.append("### Report missing (AG-35)\nYou changed files: end your reply with a 'Definition of "
                               "Done' section (each item done / n/a / not done), or with 'Status: in progress' or "
                               "'Status: blocked' and the reason.")

    def finish() -> None:
        counter.unlink(missing_ok=True)
        if subagent:
            c.clear_edits(event)
        else:
            c.clear_edits(event)
            c.clear_given_up(event)
            c.save_baseline(event, root, scope.dirty, skip=scope.busy)

    if not report.failures:
        finish()
        if report.notes:
            c.emit({"systemMessage": "nrx3 standards: " + " ".join(report.notes)})
        return 0

    details = c.trim("\n\n".join(report.failures), c.MAX_TOTAL_OUTPUT)
    max_blocks = int(config.get("maxStopBlocks", 3))
    if blocks >= max_blocks:
        counter.unlink(missing_ok=True)
        if subagent:
            c.give_up_edits(event)  # its red files go to the main agent as a note, not as its failures
        else:
            finish()
        c.emit({"systemMessage": f"nrx3 standards: checks still red after {blocks} attempts:\n{details}"})
        return 0

    counter.write_text(str(blocks + 1))
    extra = ("\n\n" + "\n".join(report.notes)) if report.notes else ""
    print("nrx3 standards: the checks below failed on your own work. Fix the cause (rule IDs are in AGENTS.md and "
          ".claude/rules/nrx3-standards/), then finish. Never disable a test or a rule to get green (AG-26). If a "
          f"finding is wrong, say so to the human instead of working around it. Attempt {blocks + 1} of "
          f"{max_blocks}.\n\n{details}{extra}", file=sys.stderr)
    return 2


def cli() -> int:
    """Run the checks on every changed file of the working tree, for agents without Claude Code hooks."""
    config = c.load_config()
    root = c.project_dir({})
    timeout = int(config.get("commandTimeoutSeconds", 300))
    files = c.changed_files(root, timeout)
    if files is None:
        print("nrx3 standards: not a git repository; nothing checked.")
        return 1
    base = sys.argv[sys.argv.index("--base") + 1] if "--base" in sys.argv[:-1] else "HEAD"
    files = list(dict.fromkeys(files + committed_since(root, base, timeout)))
    event = {"session_id": "cli"}
    report = Report(event, config)
    run_checks(event, config, root, files, report, timeout)
    for note in report.notes:
        print("note: " + note)
    if report.failures:
        print("nrx3 standards: RED. Fix these, then run this command again.\n\n" + "\n\n".join(report.failures))
        return 1
    print(f"nrx3 standards: green ({len(files)} changed file(s) checked).")
    return 0


if __name__ == "__main__":
    if "--cli" in sys.argv:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # tool output holds symbols a console may not
        sys.exit(cli())
    EVENT = c.read_event()
    try:
        sys.exit(main(EVENT))
    except Exception as error:
        # A crash must not pass silently: block once with the reason, then let the agent stop and tell the user.
        message = f"nrx3 standards check hook crashed: {error}. The standards were not verified."
        if EVENT.get("stop_hook_active"):
            c.emit({"systemMessage": message})
            sys.exit(0)
        print(message + " Tell the user.", file=sys.stderr)
        sys.exit(2)
