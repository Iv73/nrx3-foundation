#!/usr/bin/env python3
"""Install or update the nrx3 coding standards kit in a project.

    python install.py --target <project folder> --lifecycle pre-release --langs csharp,angular,tsql
    python install.py --target <project folder> --lifecycle released --langs react --web-dir frontend
    python install.py --target <project folder> --lifecycle released          (agent conduct only, no language)
    python install.py --target <project folder>                               (update: keeps lifecycle, languages)

--lifecycle is required at the first install: pre-release before the first delivery, released after (AGENTS.md,
AG-10). On an update, --lifecycle and --langs are optional: without them the project keeps its own.
Languages: csharp, go, rust, ts-js, angular, react, tsql, postgresql (angular and react include ts-js; one SQL
dialect per project: tsql for SQL Server, postgresql for PostgreSQL).

What it does, and never more:
- writes the kit's block into <project>/AGENTS.md (the rules every agent reads) and makes <project>/CLAUDE.md import
  it; the block sits between marker lines, so the rest of both files stays the project's own;
- copies the kit's files into <project>/.claude/ (coding rules, skill, agents, review checklists, hooks); re-running
  updates them, since they belong to the kit, and removes the kit files that older versions installed;
- writes <project>/.claude/nrx3-standards/config.json with the lifecycle and languages given here, and keeps every
  other project parameter when the file already exists (from 1.x: `workingDocs` moves into `docs`, type checking is
  turned on, agent worktrees are excluded);
- removes the rule and review files of languages the project no longer uses;
- puts the kit's hooks in <project>/.claude/settings.json, replacing the kit's older entries, never the project's;
- creates <project>/docs/project-map.md (the map of shared modules agents reuse) when the configured map is missing;
- adds one line to <project>/.gitattributes so the hook launcher keeps LF line endings, and lines to .gitignore;
- copies a tool configuration only when the project has none of that kind; adds the kit's lint scripts and tool
  versions to package.json without changing what the project already declares.
It reads and checks every JSON file it will change before writing anything. Commit the project before running it:
Git is the backup. Use --dry-run to see what it would do.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent
PROJECT_TEMPLATE = KIT / "template"  # mirrors the project root
TEMPLATE = PROJECT_TEMPLATE / "claude"  # installed as <project>/.claude
TOOL_CONFIGS = KIT / "tool-configs"

ALL_LANGS = ["csharp", "go", "rust", "ts-js", "angular", "react", "tsql", "postgresql"]
SQL_DIALECTS = {"tsql": "tsql", "postgresql": "postgres"}  # kit language -> SQLFluff dialect
EXTENSIONS = {
    "csharp": ["cs"],
    "go": ["go"],
    "rust": ["rs"],
    "ts-js": ["ts", "tsx", "mts", "cts", "js", "jsx", "mjs", "cjs"],
    "tsql": ["sql"],
    "postgresql": ["sql"],
}
HOOK_MARKER = "nrx3-standards/hooks/launch.sh"
BLOCK_START = "<!-- nrx3-standards:start (written by the nrx3 kit installer: change the kit, not this block) -->"
BLOCK_END = "<!-- nrx3-standards:end -->"
# Files earlier kit versions installed that this version no longer has (their content moved elsewhere).
OBSOLETE = [
    ".claude/rules/nrx3-standards/agent-conduct.md",  # 2.0: the charter is in AGENTS.md
    ".claude/nrx3-standards/enforcement.md",          # 2.0: tools are named on each rule
    ".claude/nrx3-standards/hooks/standards_format.py",  # 2.0: renamed standards_edit.py
]

# Tool configuration: (language, template file, file name in the project, names that mean "already configured").
# Every file is proven by tests/tool-configs/<lang>: a clean project passes, each faulty fixture fails its rule.
TOOL_FILES = [
    ("csharp", "csharp/.editorconfig", ".editorconfig", [".editorconfig"]),
    ("csharp", "csharp/.globalconfig", ".globalconfig", [".globalconfig"]),
    ("csharp", "csharp/nrx3-tests.globalconfig", "nrx3-tests.globalconfig", ["nrx3-tests.globalconfig"]),
    ("csharp", "csharp/Directory.Build.props", "Directory.Build.props", ["Directory.Build.props"]),
    ("csharp", "csharp/Directory.Build.targets", "Directory.Build.targets", ["Directory.Build.targets"]),
    ("go", "go/.golangci.yml", ".golangci.yml", [".golangci.yml", ".golangci.yaml", ".golangci.toml",
                                                  ".golangci.json"]),
    ("rust", "rust/rustfmt.toml", "rustfmt.toml", ["rustfmt.toml", ".rustfmt.toml"]),
    ("rust", "rust/clippy.toml", "clippy.toml", ["clippy.toml", ".clippy.toml"]),
    ("tsql", "tsql/.sqlfluff", ".sqlfluff", [".sqlfluff", "setup.cfg", "tox.ini", "pyproject.toml"]),
    ("postgresql", "postgresql/.sqlfluff", ".sqlfluff", [".sqlfluff", "setup.cfg", "tox.ini", "pyproject.toml"]),
    ("postgresql", "postgresql/.squawk.toml", ".squawk.toml", [".squawk.toml"]),
]
# Web tool files, in the web app's folder: (template file, names that mean "already configured").
WEB_FILES = [
    ("ts-js/knip.jsonc", ["knip.json", "knip.jsonc", ".knip.json", ".knip.jsonc", "knip.ts", "knip.js",
                          "knip.config.ts", "knip.config.js"]),
    ("ts-js/.jscpd.json", [".jscpd.json"]),
    ("ts-js/.dependency-cruiser.cjs", [".dependency-cruiser.cjs", ".dependency-cruiser.js",
                                        ".dependency-cruiser.mjs", ".dependency-cruiser.json",
                                        "dependency-cruiser.config.mjs",
                                        "dependency-cruiser.config.cjs", "dependency-cruiser.config.js"]),
    ("ts-js/tsconfig.nrx3.json", ["tsconfig.nrx3.json"]),
]
ESLINT_NAMES = ["eslint.config.js", "eslint.config.mjs", "eslint.config.cjs", "eslint.config.ts",
                "eslint.config.mts", "eslint.config.cts", ".eslintrc", ".eslintrc.js", ".eslintrc.cjs",
                ".eslintrc.json", ".eslintrc.yml", ".eslintrc.yaml"]
PRETTIER_NAMES = [".prettierrc", ".prettierrc.json", ".prettierrc.yml", ".prettierrc.yaml", ".prettierrc.json5",
                  ".prettierrc.js", ".prettierrc.mjs", ".prettierrc.cjs", ".prettierrc.toml", "prettier.config.js",
                  "prettier.config.mjs", "prettier.config.cjs", "prettier.config.ts"]


class Installer:
    def __init__(self, target: Path, dry_run: bool):
        self.target = target
        self.dry_run = dry_run
        self.log: list[str] = []
        self.package_json = False

    def write(self, dest: Path, content: str | bytes, note: str) -> None:
        data = content if isinstance(content, bytes) else content.encode("utf-8")
        if dest.exists() and dest.read_bytes().replace(b"\r\n", b"\n") == data.replace(b"\r\n", b"\n"):
            return  # already up to date
        verb = "update" if dest.exists() else "create"
        self.log.append(f"{verb:7} {dest.relative_to(self.target).as_posix()}  {note}".rstrip())
        if self.dry_run:
            return
        dest.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, bytes):
            dest.write_bytes(content)
        else:
            dest.write_text(content, encoding="utf-8", newline="\n")

    def copy(self, src: Path, dest: Path, note: str = "") -> None:
        self.write(dest, src.read_bytes(), note)

    def remove(self, path: Path, note: str) -> None:
        if not path.exists():
            return
        self.log.append(f"remove  {path.relative_to(self.target).as_posix()}  {note}")
        if not self.dry_run:
            path.unlink()

    def skip(self, path: str, reason: str) -> None:
        self.log.append(f"keep    {path}  ({reason})")


def parse_langs(raw: str) -> list[str]:
    langs = [l.strip().lower() for l in (raw or "").split(",") if l.strip()]
    unknown = [l for l in langs if l not in ALL_LANGS]
    if unknown:
        sys.exit(f"Unknown language(s): {', '.join(unknown)}. Choose from: {', '.join(ALL_LANGS)}")
    if {"tsql", "postgresql"} <= set(langs):
        sys.exit("Choose one SQL dialect per project: tsql or postgresql. Both rule files apply to every .sql file.")
    if {"angular", "react"} & set(langs) and "ts-js" not in langs:
        langs.append("ts-js")
    return [l for l in ALL_LANGS if l in langs]


def set_paths(markdown: str, patterns: list[str]) -> str:
    block = "paths:\n" + "".join(f'  - "{p}"\n' for p in patterns)
    return re.sub(r"paths:\n(?:  - .*\n)+", lambda _: block, markdown, count=1)


def install_kit_files(inst: Installer, langs: list[str], angular_paths: list[str]) -> None:
    rules_src = TEMPLATE / "rules" / "nrx3-standards"
    rules_dst = inst.target / ".claude" / "rules" / "nrx3-standards"
    review_src = TEMPLATE / "nrx3-standards" / "review"
    review_dst = inst.target / ".claude" / "nrx3-standards" / "review"

    inst.copy(review_src / "agent-conduct-rev.md", review_dst / "agent-conduct-rev.md")
    inst.copy(review_src / "architecture-rev.md", review_dst / "architecture-rev.md")

    exts = sorted({e for l in langs for e in EXTENSIONS.get(l, [])})
    if exts:
        quality = (rules_src / "code-quality.md").read_text(encoding="utf-8")
        pattern = "**/*.{" + ",".join(exts) + "}" if len(exts) > 1 else "**/*." + exts[0]
        inst.write(rules_dst / "code-quality.md", set_paths(quality, [pattern]), "(level 1)")
        inst.copy(review_src / "code-quality-rev.md", review_dst / "code-quality-rev.md")

    else:
        inst.remove(rules_dst / "code-quality.md", "(no programming language)")
        inst.remove(review_dst / "code-quality-rev.md", "(no programming language)")

    for lang in ALL_LANGS:
        if lang not in langs:
            inst.remove(rules_dst / f"{lang}-dev.md", "(language no longer selected)")
            inst.remove(review_dst / f"{lang}-rev.md", "(language no longer selected)")
            continue
        dev = (rules_src / f"{lang}-dev.md").read_text(encoding="utf-8")
        if lang == "angular" and angular_paths:
            dev = set_paths(dev, angular_paths)
        inst.write(rules_dst / f"{lang}-dev.md", dev, "(level 2)")
        inst.copy(review_src / f"{lang}-rev.md", review_dst / f"{lang}-rev.md")

    skill = TEMPLATE / "skills" / "architecture-design" / "SKILL.md"
    inst.copy(skill, inst.target / ".claude" / "skills" / "architecture-design" / "SKILL.md", "(level 3)")
    for agent in ("developer.md", "standards-reviewer.md"):
        inst.copy(TEMPLATE / "agents" / agent, inst.target / ".claude" / "agents" / agent, "(agent)")

    kit_dst = inst.target / ".claude" / "nrx3-standards"
    for name in ["SOURCES.md", "VERSION", "eslint-rules.json"]:
        inst.copy(TEMPLATE / "nrx3-standards" / name, kit_dst / name)
    for hook in sorted((TEMPLATE / "nrx3-standards" / "hooks").iterdir()):
        if hook.is_file() and hook.suffix in {".py", ".sh"}:
            inst.copy(hook, kit_dst / "hooks" / hook.name)
    for rel in OBSOLETE:
        inst.remove(inst.target / rel, "(obsolete kit file)")


# Prettier leaves the kit block as the kit wrote it and still formats the project's own text around it.
PRETTIER_IGNORE_START = "<!-- prettier-ignore-start -->"
PRETTIER_IGNORE_END = "<!-- prettier-ignore-end -->"


def wrap(block: str) -> str:
    return f"{BLOCK_START}\n{PRETTIER_IGNORE_START}\n{block.rstrip()}\n{PRETTIER_IGNORE_END}\n{BLOCK_END}\n"


def with_block(current: str, block: str, top: bool) -> str:
    """The file's text with the kit block replaced, or added at the top or the end."""
    wrapped = wrap(block)
    if BLOCK_START in current and BLOCK_END in current:
        start = current.index(BLOCK_START)
        end = current.index(BLOCK_END) + len(BLOCK_END)
        return current[:start] + wrapped.rstrip("\n") + current[end:]
    if not current.strip():
        return wrapped
    return wrapped + "\n" + current if top else current.rstrip("\n") + "\n\n" + wrapped


def install_instructions(inst: Installer) -> None:
    """AGENTS.md carries the rules for every agent; CLAUDE.md imports it for Claude Code (code.claude.com/docs/en/memory)."""
    for name, top in (("AGENTS.md", True), ("CLAUDE.md", True)):
        dest = inst.target / name
        current = dest.read_text(encoding="utf-8") if dest.exists() else ""
        block = (PROJECT_TEMPLATE / name).read_text(encoding="utf-8")
        outside = with_block(current, "", top).replace(wrap("").rstrip("\n"), "")
        if name == "CLAUDE.md" and re.search(r"^@AGENTS\.md\s*$", outside, re.M):
            block = re.sub(r"^@AGENTS\.md\s*\n", "", block, flags=re.M)  # the project imports it already
        updated = with_block(current, block, top)
        if updated == current:
            inst.skip(name, "kit block already up to date")
        else:
            inst.write(dest, updated, "(kit block)")


def install_project_map(inst: Installer, config: dict) -> None:
    rel = (config.get("docs") or {}).get("projectMap")
    if not rel:
        return
    dest = inst.target / rel
    if dest.exists():
        inst.skip(rel, "project map already present")
    else:
        inst.copy(PROJECT_TEMPLATE / "docs" / "project-map.md", dest, "(project map template: fill it in)")


def config_path(target: Path) -> Path:
    return target / ".claude" / "nrx3-standards" / "config.json"


def install_config(inst: Installer, langs: list[str], lifecycle: str, existing: dict | None) -> dict:
    dest = config_path(inst.target)
    config = json.loads((TEMPLATE / "nrx3-standards" / "config.json").read_text(encoding="utf-8"))
    migrated: list[str] = []
    if existing is not None:
        existing = dict(existing)
        old_docs = existing.pop("workingDocs", None)  # kit 1.x
        if old_docs is not None:
            # 1.x wrote typeCheck false into every project and knew nothing of agent worktrees.
            existing["typeCheck"] = True
            migrated.append("type checking on (typeCheck)")
        exclude = existing.get("exclude")
        if isinstance(exclude, list) and ".claude/worktrees/**" not in exclude:
            existing["exclude"] = [".claude/worktrees/**", *exclude]
            migrated.append("agent worktrees excluded")
        if isinstance(old_docs, dict):
            docs = dict(config["docs"], **(existing.get("docs") or {}))
            for key in ("references", "intent"):
                if docs.get(key) is None:
                    docs[key] = old_docs.get(key)
            existing["docs"] = docs
        if isinstance(existing.get("docs"), dict):
            existing["docs"] = dict(config["docs"], **existing["docs"])
        config.update(existing)
    config["programmingLanguages"] = langs
    config["lifecycle"] = lifecycle
    for lang, dialect in SQL_DIALECTS.items():
        if lang in langs:
            config["sqlDialect"] = dialect
    note = f"(lifecycle: {lifecycle}; languages: {', '.join(langs) or 'none'})"
    inst.write(dest, json.dumps(config, indent=2, ensure_ascii=False) + "\n", note)
    if migrated:
        inst.log.append("  note: from kit 1.x: " + ", ".join(migrated))
    return config


def read_json(path: Path, what: str) -> tuple[dict | None, str]:
    """(content, indentation) of a JSON file, or (None, "") when absent; stops the installer, before any write, when
    the file is not valid JSON."""
    if not path.exists():
        return None, ""
    text = path.read_text(encoding="utf-8-sig")
    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        sys.exit(f"{path} is not valid JSON ({error}): {what}. Nothing was written. Fix it, then run again.")
    if not isinstance(data, dict):
        sys.exit(f"{path} does not hold a JSON object: {what}. Nothing was written.")
    match = re.search(r"^[{\[]\s*\n([ \t]+)\S", text)
    return data, (match.group(1) if match else "  ")


def dump_json(data: dict, indent: str) -> str:
    return json.dumps(data, indent=indent if indent != "  " else 2, ensure_ascii=False) + "\n"


def install_hooks(inst: Installer) -> None:
    """Remove the kit's entries (any version) from settings.json, then add this version's; other hooks stay."""
    dest = inst.target / ".claude" / "settings.json"
    snippet = json.loads((TEMPLATE / "nrx3-standards" / "settings.hooks.json").read_text(encoding="utf-8"))
    current = dest.read_text(encoding="utf-8-sig") if dest.exists() else ""
    settings, indent = read_json(dest, "the hooks were not added")
    settings = settings or {}
    hooks = settings.setdefault("hooks", {})
    for event in list(hooks):
        kept = []
        for group in hooks[event]:
            entries = [h for h in group.get("hooks", []) if HOOK_MARKER not in str(h.get("command", ""))]
            if entries:
                kept.append(dict(group, hooks=entries))
        if kept:
            hooks[event] = kept
        else:
            del hooks[event]
    for event, groups in snippet["hooks"].items():
        hooks.setdefault(event, []).extend(groups)
    updated = dump_json(settings, indent or "  ")
    if updated == current:
        inst.skip(".claude/settings.json", "kit hooks already up to date")
    else:
        inst.write(dest, updated, "(kit hooks: " + ", ".join(snippet["hooks"]) + ")")


GITATTRIBUTES_LINE = ".claude/nrx3-standards/hooks/*.sh text eol=lf"


GITIGNORE_LINES = [".claude/settings.local.json", ".claude/worktrees/", ".claude/nrx3-standards/hooks/__pycache__/"]


def install_gitignore(inst: Installer) -> None:
    """Personal Claude Code settings, agent worktrees and Python caches stay out of Git and out of the stop checks."""
    dest = inst.target / ".gitignore"
    current = dest.read_text(encoding="utf-8") if dest.exists() else ""
    missing = [line for line in GITIGNORE_LINES if line not in current.splitlines()]
    if not missing:
        inst.skip(".gitignore", "nrx3 lines already present")
        return
    content = current + ("" if current.endswith("\n") or not current else "\n") + \
        "# nrx3 standards: personal Claude Code settings, agent worktrees, hook caches\n" + \
        "\n".join(missing) + "\n"
    inst.write(dest, content, "(personal settings, agent worktrees)")


def install_gitattributes(inst: Installer) -> None:
    """Keep the hook launcher in LF: Git Bash cannot run a script with CRLF line endings."""
    dest = inst.target / ".gitattributes"
    current = dest.read_text(encoding="utf-8") if dest.exists() else ""
    if GITATTRIBUTES_LINE in current:
        inst.skip(".gitattributes", "LF rule for the hook launcher already present")
        return
    content = current + ("" if current.endswith("\n") or not current else "\n") + \
        "# nrx3 standards: Git Bash needs LF line endings in the hook launcher.\n" + GITATTRIBUTES_LINE + "\n"
    inst.write(dest, content, "(LF for the hook launcher)")


def install_tool_configs(inst: Installer, langs: list[str], web_dir: Path) -> None:
    for lang, src, name, markers in TOOL_FILES:
        if lang not in langs:
            continue
        found = [m for m in markers if (inst.target / m).exists()]
        if found and (lang not in SQL_DIALECTS or ".sqlfluff" in found or _sqlfluff_in(inst.target, found)):
            inst.skip(name, f"project already has {found[0]}: merge tool-configs/{src} into it by hand")
        else:
            inst.copy(TOOL_CONFIGS / src, inst.target / name, "(tool config)")
    if "rust" in langs:
        install_cargo_lints(inst)
    if {"ts-js", "angular", "react"} & set(langs):
        install_web_tools(inst, langs, web_dir)


def install_cargo_lints(inst: Installer) -> None:
    """The lint tables go into Cargo.toml: Clippy reads them from there, not from a separate file."""
    manifest = inst.target / "Cargo.toml"
    if not manifest.exists():
        inst.skip("Cargo.toml", "no Cargo.toml at the root: copy tool-configs/rust/cargo-lints.toml into each crate")
        return
    text = manifest.read_text(encoding="utf-8")
    if "[lints" in text or "[workspace.lints" in text:
        inst.skip("Cargo.toml", "it already has lint tables: merge tool-configs/rust/cargo-lints.toml by hand")
    elif "[workspace]" in text:
        inst.skip("Cargo.toml", "workspace: see the header of tool-configs/rust/cargo-lints.toml")
    else:
        lints = (TOOL_CONFIGS / "rust" / "cargo-lints.toml").read_text(encoding="utf-8")
        inst.write(manifest, text.rstrip("\n") + "\n\n" + lints, "(nrx3 lint tables)")


def install_web_tools(inst: Installer, langs: list[str], web_dir: Path) -> None:
    profile = "angular" if "angular" in langs else "react" if "react" in langs else "ts-js"
    rel_web = web_dir.relative_to(inst.target).as_posix() if web_dir != inst.target else "."
    eslint_found = [n for n in ESLINT_NAMES if (web_dir / n).exists()]
    if eslint_found:
        inst.skip(f"{rel_web}/{eslint_found[0]}",
                  f"ESLint already configured: replace it with tool-configs/{profile}/eslint.config.mjs, or merge")
    else:
        inst.copy(TOOL_CONFIGS / profile / "eslint.config.mjs", web_dir / "eslint.config.mjs", "(tool config)")
    prettier_found = [n for n in PRETTIER_NAMES if (web_dir / n).exists()]
    if prettier_found:
        inst.skip(f"{rel_web}/{prettier_found[0]}", "Prettier already configured")
    else:
        inst.copy(TOOL_CONFIGS / "prettier" / ".prettierrc.json", web_dir / ".prettierrc.json", "(tool config)")
    for src, markers in WEB_FILES:
        name = Path(src).name
        found = [m for m in markers if (web_dir / m).exists()]
        if found:
            inst.skip(f"{rel_web}/{found[0]}", f"already there: merge tool-configs/{src} by hand")
        else:
            inst.copy(TOOL_CONFIGS / src, web_dir / name, "(tool config)")
    # A project that keeps its own ESLint configuration does not get the plugins only the kit's configuration imports:
    # knip would report them as unused.
    kit_eslint = TOOL_CONFIGS / profile / "eslint.config.mjs"
    imports = re.findall(r"^import .* from '((?:@[^/']+/)?[^/'.][^/']*)", kit_eslint.read_text(encoding="utf-8"),
                         re.MULTILINE)
    eslint_only = set(imports) - {"eslint"} if eslint_found else set()
    merge_package_json(inst, web_dir, TOOL_CONFIGS / profile / "package.nrx3.json", eslint_only)
    if web_dir == inst.target:
        install_prettierignore(inst)


PRETTIER_IGNORE_LINES = [".claude/"]
# Kit 2.0 and 2.1 left AGENTS.md and CLAUDE.md out of Prettier whole; the kit block now carries prettier-ignore marks.
PRETTIER_IGNORE_OLD = {"AGENTS.md", "CLAUDE.md"}
PRETTIER_IGNORE_HEADER = "# nrx3 standards: the kit's files"


def install_prettierignore(inst: Installer) -> None:
    """The kit's own files keep the kit's layout: `prettier --check .` must not rewrite or flag them."""
    dest = inst.target / ".prettierignore"
    current = dest.read_text(encoding="utf-8") if dest.exists() else ""
    lines = current.splitlines()
    if PRETTIER_IGNORE_HEADER in lines:
        start = lines.index(PRETTIER_IGNORE_HEADER) + 1
        end = start
        while end < len(lines) and lines[end].strip() and not lines[end].startswith("#"):
            end += 1
        lines[start:end] = [line for line in lines[start:end] if line not in PRETTIER_IGNORE_OLD]
        if start == len(lines) or not lines[start].strip() or lines[start].startswith("#"):
            del lines[start - 1]  # the header has nothing left under it
    missing = [line for line in PRETTIER_IGNORE_LINES if line not in lines]
    if missing:
        lines += [PRETTIER_IGNORE_HEADER] * (PRETTIER_IGNORE_HEADER not in lines) + missing
    content = "\n".join(lines) + "\n" if lines else ""
    if content != current:
        inst.write(dest, content, "(kit files out of Prettier)")


def merge_package_json(inst: Installer, web_dir: Path, kit_file: Path, eslint_only: set[str] = frozenset()) -> None:
    """Adds the kit's lint scripts and tool versions to package.json; never changes what the project already declares.

    A tool the project already lists (in dependencies or devDependencies) keeps the project's version: a different
    major version is reported, since the kit's configurations are tested with the kit's versions. The plugins in
    `eslint_only` are only named, for a project that keeps its own ESLint configuration.
    """
    package = web_dir / "package.json"
    rel = package.relative_to(inst.target).as_posix()
    if not package.exists():
        inst.skip(rel, f"no package.json yet: merge {kit_file.relative_to(KIT).as_posix()} once it exists")
        return
    data, indent = read_json(package, "the lint scripts and tools were not added")
    kit = json.loads(kit_file.read_text(encoding="utf-8"))
    notes: list[str] = []
    scripts = data.setdefault("scripts", {})
    for key, value in kit["scripts"].items():
        if key not in scripts:
            scripts[key] = value
        elif scripts[key] != value:
            notes.append(f"script '{key}' kept (kit: {value})")
    declared = {**(data.get("dependencies") or {}), **(data.get("devDependencies") or {})}
    dev = data.setdefault("devDependencies", {})
    skipped = []
    for name, version in kit["devDependencies"].items():
        if name not in declared and name in eslint_only:
            skipped.append(f"{name}@{version}")
        elif name not in declared:
            dev[name] = version
        elif _major(declared[name]) != _major(version):
            notes.append(f"{name} {declared[name]} kept (kit tested with {version})")
    data["devDependencies"] = dict(sorted(dev.items()))
    if skipped:
        notes.append("not added, since the project keeps its ESLint configuration (add them if you merge the kit's "
                     "rules): " + ", ".join(skipped))
    inst.write(package, dump_json(data, indent), "(nrx3 lint scripts and tools)")
    if notes:
        inst.log.append(f"  note: {rel}: " + "; ".join(notes) + ". Align them, or check the kit's configs still run.")
    inst.package_json = True


def _major(version: str) -> str:
    match = re.search(r"\d+", str(version))
    return match.group() if match else str(version)


def _sqlfluff_in(target: Path, found: list[str]) -> bool:
    for name in found:
        text = (target / name).read_text(encoding="utf-8", errors="replace")
        if "[sqlfluff" in text or "[tool.sqlfluff" in text:
            return True
    return False


NEXT_STEPS = {
    "csharp": "C#: .NET SDK on PATH. Sonar and the analyzers come with the build (Directory.Build.props).",
    "go": "Go: Go toolchain, then go install github.com/golangci/golangci-lint/v2/cmd/golangci-lint@v2.13.2 and"
          " go install golang.org/x/tools/cmd/deadcode@v0.54.0",
    "rust": "Rust: rustup component add rustfmt clippy; optional: cargo install cargo-machete --locked",
    "ts-js": "TS/JS: npm install (package.json lists the lint tools and their tested versions)",
    "angular": "Angular: npm install (angular-eslint is in package.json; eslint.config.mjs replaces ng add's)",
    "react": "React: npm install (eslint-plugin-react-hooks and eslint-plugin-jsx-a11y-x are in package.json)",
    "tsql": "SQL Server: pip install sqlfluff==4.6.1",
    "postgresql": ("PostgreSQL: pip install sqlfluff==4.6.1 squawk-cli==2.75.0 (Squawk checks the files of "
                   "`migrations` in config.json once the project is released)"),
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Install the nrx3 coding standards kit in a project.")
    parser.add_argument("--target", required=True, help="project root folder")
    parser.add_argument("--lifecycle", choices=["pre-release", "released"],
                        help="pre-release before the first delivery, released after (a human decision); required at "
                             "the first install, kept from config.json on an update")
    parser.add_argument("--langs", default=None,
                        help="comma-separated: " + ",".join(ALL_LANGS) + "; on an update, kept when left out")
    parser.add_argument("--angular-paths", default=None,
                        help="globs for Angular files, relative to the project root (default: <web-dir>/src/**/*.ts,"
                             "<web-dir>/src/**/*.html)")
    parser.add_argument("--web-dir", default=".", help="folder of the web app's package.json, relative to target")
    parser.add_argument("--dry-run", action="store_true", help="show what would change, change nothing")
    args = parser.parse_args()

    target = Path(args.target).expanduser().resolve()
    if not target.is_dir():
        sys.exit(f"Target folder not found: {target}")
    web_dir = (target / args.web_dir).resolve()
    if not web_dir.is_dir():
        sys.exit(f"--web-dir not found: {web_dir}")

    # Every JSON file this run changes is read first: a broken one stops the run before anything is written.
    existing, _ = read_json(config_path(target), "fix or remove it")
    read_json(target / ".claude" / "settings.json", "the hooks cannot be added")
    read_json(web_dir / "package.json", "the lint scripts cannot be added")

    lifecycle = args.lifecycle or (existing or {}).get("lifecycle")
    if lifecycle not in ("pre-release", "released"):
        sys.exit("--lifecycle pre-release|released is required: the project has no lifecycle yet (a human decision).")
    if args.langs is not None:
        langs = parse_langs(args.langs)
    else:
        langs = parse_langs(",".join((existing or {}).get("programmingLanguages") or []))
    rel_web = "" if web_dir == target else web_dir.relative_to(target).as_posix() + "/"
    raw_paths = args.angular_paths or f"{rel_web}src/**/*.ts,{rel_web}src/**/*.html"
    angular_paths = [p.strip() for p in raw_paths.split(",") if p.strip()]

    inst = Installer(target, args.dry_run)
    install_instructions(inst)
    install_kit_files(inst, langs, angular_paths)
    config = install_config(inst, langs, lifecycle, existing)
    install_project_map(inst, config)
    install_hooks(inst)
    install_gitignore(inst)
    install_gitattributes(inst)
    install_tool_configs(inst, langs, web_dir)

    print(("DRY RUN, nothing written. " if args.dry_run else "") + f"nrx3 standards kit -> {target}")
    if not (target / ".git").exists():
        print("  warning: the target is not the root of a git repository; the stop checks need git.")
    print("\n".join("  " + line for line in inst.log))
    if langs:
        print("\nTools the hooks use (missing tools are reported, not installed):")
        for lang in langs:
            step = NEXT_STEPS[lang]
            if lang in ("ts-js", "angular", "react") and not inst.package_json:
                step = step.split(" (")[0] + " once package.json exists, after merging the kit's package.nrx3.json"
            print("  - " + step)
    print("\nNext: set the project parameters in .claude/nrx3-standards/config.json (humanLanguages, docs,"
          " verifyCommands), or let Claude ask you for them at the first session; fill in the project map. Then"
          " commit AGENTS.md, CLAUDE.md, .claude/ and the tool configs.")


if __name__ == "__main__":
    main()
