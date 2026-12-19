"""nrx3 standards, PreToolUse hook: changes to the standards need a human; code is written with the editor tools.

1. The project's standards configuration (lifecycle, languages, documents, build and test commands), the kit's
   rules, hooks and agents, the tool configurations (ESLint, golangci-lint, Clippy, SQLFluff...), the kit's block in
   AGENTS.md and CLAUDE.md, and .claude/settings*.json change only by an explicit human decision (AGENTS.md AG-04,
   AG-07, AG-10, AG-36). In package.json, tsconfig*.json and Cargo.toml, only an edit that touches a check (lint
   scripts, strictness options, lint tables) is concerned. Such a change gets "ask": the human approves or refuses.
2. A shell command listed in `askCommands` (config.json; by default `git push`) gets "ask" too: the human approves
   each one. A prefix matches with options between its words (`git push` matches `git push --force origin main`).
3. Code content is written with Write and Edit, never through the shell (`cat > file`, `tee`, `sed -i`, an inline
   script that writes a file): only an edit through those tools is formatted, linted and answered at once. Such a
   shell command gets "deny" with the reason. Deleting, moving or copying a file through the shell is fine.

Reading is never stopped. The shell check reads the command's text: it catches the usual ways to write a file, not
every possible one; the stop check (which sees every changed file through git) and the reviewers stay behind it.
"""

from __future__ import annotations

import re
import shlex
import sys
from pathlib import Path

import common as c

REASON = ("{target} belongs to the project's nrx3 standards. Only an explicit human decision changes the lifecycle, "
          "the languages, the working documents, the build and test commands, the rules or the tool configurations "
          "(AG-04, AG-07, AG-10, AG-36). Approve only if you asked for this change.")
SHELL_WRITE = ("Write code files with the Write or Edit tool, not through the shell ({target}): only those edits are "
               "formatted, linted and reported back to you at once (AGENTS.md, AG-36). Reading, deleting (rm), moving "
               "(mv, git mv) and copying (cp) files through the shell is fine.")

SEGMENT_SPLIT = re.compile(r"\|\||&&|[;|\n]")
REDIRECT = re.compile(r"(?<![0-9&<>])>>?\s*(['\"]?)(?P<target>[^\s'\";&|<>()]+)\1")
# Commands that write a file's content.
CONTENT_COMMANDS = {"tee", "truncate", "dd", "set-content", "add-content", "out-file", "new-item"}
# Commands that delete, move or copy files: fine for code, but not on the standards' own files.
FILE_COMMANDS = {"mv", "cp", "rm", "del", "install", "remove-item", "move-item", "copy-item", "rename-item"}
INTERPRETERS = re.compile(r"^(python\d?(\.\d+)?|py|node|perl|ruby|pwsh|powershell)(\.exe)?$", re.IGNORECASE)
INLINE_WRITE = re.compile(r"open\([^)]*['\"][wa]b?\+?['\"]|write_text|write_bytes|writeFileSync|writeFile|"
                          r"appendFile|Set-Content|Out-File", re.IGNORECASE)
INLINE_FILE_CHANGE = re.compile(r"\.unlink\(|os\.remove|os\.replace|os\.rename|shutil\.(copy|move)|rmSync|renameSync",
                                re.IGNORECASE)
PATHLIKE = re.compile(r"[\w./\\-]+\.[A-Za-z0-9]{1,10}\b|[\w./\\-]*\.claude/[\w./-]*")


def _mask_quotes(text: str) -> str:
    """The text with the shell operators inside quotes blanked: `git commit -m "a -> b.ts"` redirects nothing."""
    out, quote = [], None
    for char in text:
        if quote:
            if char == quote:
                quote = None
            out.append(" " if char in "<>|;&\n" else char)
        else:
            if char in "'\"":
                quote = char
            out.append(char)
    return "".join(out)


def _strip_heredoc_bodies(command: str) -> tuple[str, str]:
    """(command without heredoc bodies, the bodies fed to an interpreter): other bodies are data (a commit message)."""
    lines, bodies, shell = command.split("\n"), [], []
    index = 0
    while index < len(lines):
        line = lines[index]
        shell.append(line)
        markers = re.findall(r"<<-?\s*['\"]?(\w+)['\"]?", line)
        words = _tokens(line.split("<<")[0]) if markers else []
        to_interpreter = any(INTERPRETERS.match(Path(w).name) for w in words)
        index += 1
        for marker in markers:
            while index < len(lines) and lines[index].strip() != marker:
                if to_interpreter:
                    bodies.append(lines[index])
                index += 1
            index += 1
    return "\n".join(shell), "\n".join(bodies)


def _tokens(segment: str) -> list[str]:
    try:
        return shlex.split(segment, posix=True)
    except ValueError:
        return segment.split()


def write_targets(command: str) -> tuple[list[str], list[str]]:
    """(paths whose content the command writes, paths it deletes, moves or copies over) as far as its text shows."""
    shell, bodies = _strip_heredoc_bodies(command.replace("\\", "/"))
    content: list[str] = []
    other: list[str] = []
    masked = _mask_quotes(shell)
    for segment in SEGMENT_SPLIT.split(masked):
        content += [m.group("target") for m in REDIRECT.finditer(segment)]
        tokens = _tokens(segment)
        if not tokens:
            continue
        verb = Path(tokens[0]).name.lower()
        args = [a for a in tokens[1:] if not a.startswith("-")]
        if verb in CONTENT_COMMANDS:
            content += args
        elif verb in FILE_COMMANDS:
            other += args if verb in ("rm", "del", "remove-item", "mv", "move-item", "rename-item") else args[-1:]
        elif verb == "sed" and any(a == "-i" or a.startswith("-i") for a in tokens[1:]):
            content += args[1:]
        elif INTERPRETERS.match(verb) and any(a in ("-c", "-e", "-Command") for a in tokens[1:]):
            code = " ".join(_tokens(shell_segment_of(shell, segment))[1:])
            if INLINE_WRITE.search(code):
                content += PATHLIKE.findall(code)
            elif INLINE_FILE_CHANGE.search(code):
                other += PATHLIKE.findall(code)
    if bodies:
        if INLINE_WRITE.search(bodies):
            content += PATHLIKE.findall(bodies)
        elif INLINE_FILE_CHANGE.search(bodies):
            other += PATHLIKE.findall(bodies)
    keep = lambda paths: [t for t in paths if t and not t.startswith("/dev/")]  # noqa: E731
    return keep(content), keep(other)


def shell_segment_of(shell: str, masked_segment: str) -> str:
    """The unmasked text of a segment (inline code keeps its quotes and operators)."""
    start = _mask_quotes(shell).find(masked_segment)
    return shell[start:start + len(masked_segment)] if start >= 0 else masked_segment


ASK_COMMAND = ("This command needs your approval ({command}): it is listed in askCommands in "
               ".claude/nrx3-standards/config.json.")
ASSIGNMENT = re.compile(r"^\w+=\S*\s+")


def ask_command(command: str, config: dict) -> str | None:
    """The `askCommands` prefix a segment of the command starts with, if any."""
    prefixes = [p for p in config.get("askCommands") or [] if isinstance(p, str) and p.strip()]
    if not prefixes:
        return None
    shell, _ = _strip_heredoc_bodies(command)
    for segment in SEGMENT_SPLIT.split(_mask_quotes(shell)):
        words = segment.strip()
        while ASSIGNMENT.match(words):  # leading VAR=value assignments
            words = ASSIGNMENT.sub("", words, count=1)
        for prefix in prefixes:
            parts = [re.escape(w) for w in prefix.split()]
            if re.match(r"^" + r"(?:\s+-\S+(?:\s+[^-\s]\S*)?)*?\s+".join(parts) + r"(?:\s|$)", words):
                return prefix
    return None


def _resolve(target: str, root: Path) -> tuple[Path, str | None]:
    path = Path(target) if Path(target).is_absolute() else root / target
    return path, c.relative(path, root)


def decide(command: str, root: Path, config: dict) -> tuple[str, str] | None:
    listed = ask_command(command, config)
    if listed:
        return "ask", ASK_COMMAND.format(command=listed)
    content, other = write_targets(command)
    for target in content + other:
        path, rel = _resolve(target, root)
        guarded = c.is_protected(rel) or c.is_protected(target.strip("./")) or c.is_kit_instructions(rel) or \
            (target in content and c.guarded_words(rel) is not None)
        if guarded:
            return "ask", REASON.format(target=rel or target)
    for target in content:
        path, rel = _resolve(target, root)
        if rel is not None and c.language_of(path, config) and not c.is_excluded(path, root, config):
            return "deny", SHELL_WRITE.format(target=rel)
    return None


def kit_block(text: str) -> str:
    start, end = text.find("<!-- nrx3-standards:start"), text.find("<!-- nrx3-standards:end -->")
    return text[start:end] if 0 <= start < end else ""


def decide_edit(tool: str, tool_input: dict, root: Path) -> tuple[str, str] | None:
    """Write, Edit or MultiEdit on a file of the standards, or an edit that weakens a check."""
    file_path = tool_input.get("file_path")
    if not file_path:
        return None
    path = Path(file_path)
    rel = c.relative(path, root)
    if c.is_protected(rel):
        return "ask", REASON.format(target=rel)
    current = path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""
    if tool == "MultiEdit":
        changed = [(e.get("old_string", ""), e.get("new_string", "")) for e in tool_input.get("edits") or []]
    elif tool == "Edit":
        changed = [(tool_input.get("old_string", ""), tool_input.get("new_string", ""))]
    else:
        changed = [(current, tool_input.get("content", ""))]
    if c.is_kit_instructions(rel):
        block = kit_block(current)
        if tool == "Write":
            touches = block != kit_block(tool_input.get("content", ""))
        else:
            touches = any(old and old in block for old, _ in changed)
        return ("ask", REASON.format(target=f"The kit's block in {rel}")) if block and touches else None
    words = c.guarded_words(rel)
    if words is None or not current:
        return None  # a new file: nothing to weaken yet
    if tool == "Write":
        removed = set(current.splitlines()) ^ set(tool_input.get("content", "").splitlines())
        touched = "\n".join(removed)
    else:
        touched = "\n".join(old + "\n" + new for old, new in changed)
    found = words.search(touched)
    if found:
        return "ask", REASON.format(target=f"This edit of {rel} touches a check ({found.group()})")
    return None


def answer(decision: str, reason: str) -> None:
    c.emit({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": decision,
        "permissionDecisionReason": reason,
    }})


def main() -> int:
    event = c.read_event()
    root = c.project_dir(event)
    tool = event.get("tool_name", "")
    tool_input = event.get("tool_input") or {}

    if tool in ("Write", "Edit", "MultiEdit"):
        verdict = decide_edit(tool, tool_input, root)
        if verdict:
            answer(*verdict)
        return 0

    if tool == "Bash":
        verdict = decide(str(tool_input.get("command", "")), root, c.load_config())
        if verdict:
            answer(*verdict)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:
        # Fail safe: when the guard cannot decide, the human decides.
        c.emit({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": f"nrx3 standards guard could not check this call ({error}).",
        }})
        sys.exit(0)
