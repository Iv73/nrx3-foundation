"""nrx3 standards, SessionStart hook: inject the project's context.

Runs at session start, on resume, after /clear and after a compaction. It records the state of the working tree the
first time (the stop check holds the main agent to what changed after it). Whatever it prints becomes context that
Claude sees, so the lifecycle, the language configuration and the working documents survive every one of those events
(AGENTS.md, AG-07, AG-32, AG-33). When a parameter is not set, Claude is told to ask the human before any
other work. Never blocks.
"""

from __future__ import annotations

import sys

import common as c


def describe(values) -> str:
    if values is None:
        return "NOT SET"
    if not values:
        return "none (not applicable to this project)"
    return ", ".join(values) if isinstance(values, list) else str(values)


def record_baseline(event: dict) -> None:
    """The state of the working tree when the session starts: the human's unfinished work is not the agent's."""
    root = c.project_dir(event)
    if c.load_baseline(event, root) is not None:
        return  # resume, /clear or compaction in the same session: keep the first one
    dirty = c.changed_files(root)
    if dirty is not None:
        c.save_baseline(event, root, dirty)


def main() -> int:
    event = c.read_event()
    config = c.load_config()
    source = event.get("source", "startup")
    try:
        c.remove_old_state()
        record_baseline(event)
    except OSError:
        pass
    lines = [
        f"nrx3 standards: project context (session event: {source}). Source of truth: "
        ".claude/nrx3-standards/config.json; rules: AGENTS.md and .claude/rules/nrx3-standards/.",
    ]
    missing = []

    lifecycle = config.get("lifecycle")
    if lifecycle == "pre-release":
        lines.append("Lifecycle: pre-release. AG-11 and AG-12 apply: a replaced decision disappears from every active "
                     "artifact; no compatibility code, transition adapter, changelog or old/new wording.")
    elif lifecycle == "released":
        lines.append("Lifecycle: released. AG-13 applies: compatibility, migrations and deprecations only for a real "
                     "obligation toward users, integrations or data.")
    else:
        missing.append("lifecycle (pre-release or released)")

    lines.append("Languages by category (AG-06 to AG-09; only an explicit human decision changes them):")
    human = config.get("humanLanguages") or {}
    for key, label in c.HUMAN_LANGUAGE_CATEGORIES.items():
        value = human.get(key)
        lines.append(f"- {label}: {describe(value)}")
        if value is None:
            missing.append(f"language for '{label}'")

    docs = config.get("docs") or {}
    lines.append("Sources of truth (AGENTS.md, AG-31, AG-32); read those that touch your task before writing code:")
    for key, label, ask in (("specs", "Specifications (requirements, business rules)", "where the specifications are"),
                            ("decisions", "Accepted decisions (ADRs)", "where the decision records (ADRs) are"),
                            ("projectMap", "Project map (shared modules to reuse)", "the path of the project map"),
                            ("references", "References (nrx3 method)", "the References documents (or 'none')"),
                            ("intent", "Intent (nrx3 method)", "the Intent documents (or 'none')")):
        value = docs.get(key)
        lines.append(f"- {label}: {describe(value)}")
        if value is None:
            missing.append(ask)

    commands = config.get("verifyCommands") or []
    if commands:
        names = ", ".join(cmd.get("name") or cmd.get("command", "?") for cmd in commands)
        lines.append(f"Build and test commands run before you may stop: {names}.")
    else:
        lines.append("No build or test command is configured: say so in your Definition of Done when you could not "
                     "run them yourself.")

    allowed = config.get("allowedHistoryNames") or []
    if allowed:
        lines.append("Names accepted despite a history word (AG-19): " + ", ".join(allowed) + ".")
    patterns = config.get("allowedHistoryPatterns") or []
    if patterns:
        lines.append("Name patterns accepted despite a history word (AG-19, regular expressions): "
                     + ", ".join(str(pattern) for pattern in patterns) + ".")

    requirements = config.get("requirements") or {}
    if requirements.get("docs"):
        lines.append(f"Requirements (AG-38): identifiers matching {requirements.get('idPattern')} in "
                     + ", ".join(requirements["docs"]) + " must each be cited by a test ("
                     + ", ".join(requirements.get("testGlobs") or []) + "); the stop hook checks it.")
    translations = config.get("translations") or {}
    if translations.get("globs"):
        lines.append("Translations (CQ-23): " + ", ".join(translations["globs"]) + ". A business value is "
                     "interpolated from its constant, never typed into the text; the stop hook checks it.")

    lines.append("Before acting, check the real state of the project (files, git status). Your memory of earlier "
                 "turns never outranks these artifacts (AG-32).")
    if missing:
        lines.append("MISSING PROJECT PARAMETERS: " + "; ".join(missing) + ". Before any other work, ask the human for "
                     "them, then propose the change to config.json; the guard hook will ask the human to approve it. "
                     "Never guess them.")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:  # Context injection must never break the session.
        print(f"nrx3 standards: the project context could not be loaded ({error}). Tell the user, and read "
              ".claude/nrx3-standards/config.json yourself before working.")
        sys.exit(0)
