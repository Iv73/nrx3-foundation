"""Deterministic charter checks on what the working tree adds (AGENTS.md).

They are pattern matches on file names and on added lines, nothing more: they catch the usual spellings of
leftovers, hidden problems and history names, not every possible one. What they cannot see is left to the reviewer
(review/agent-conduct-rev.md).
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import common as c

CODE_EXTENSIONS = set(c.EXTENSIONS)
MAX_FILE_BYTES = 1_000_000

BACKUP_NAME = re.compile(
    r"(\.(bak|old|orig|tmp|swp)$|~$|[-_.](backup|bak|old|copy)(\.[^./]+)?$|\s-\s?copy|\scopy(\.[^./]+)?$|"
    r"\(\s*copy\s*\d*\))",
    re.IGNORECASE,
)
UNFINISHED = re.compile(
    r"(\b(TODO|FIXME|XXX|HACK)\b|NotImplementedException|\btodo!\s*\(|\bunimplemented!\s*\(|"
    r"(?i:\b(throw|panic|raise|Error)\b.*\bnot\s+implemented\b)|(?i:lorem\s+ipsum))"
)
SKIPPED_TEST = re.compile(
    r"(\[Ignore\b|\bSkip\s*=\s*\"|\bt\.Skip(Now|f)?\s*\(|#\[ignore\b|"
    r"\b(it|test|describe|context|suite)\.(skip|only)\s*\(|\b(xit|xtest|xdescribe|fit|fdescribe)\s*\()"
)
# The text of string literals (kept as empty quotes): a test of a lint rule quotes `it.skip(` as a sample (AG-36).
STRING_LITERAL = re.compile(r'"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\'|`(?:[^`\\]|\\.)*`')
DEPRECATION = re.compile(r"(\[Obsolete\b|@deprecated\b|#\[deprecated\b|^\W*(//|/\*|\*)\s*Deprecated:)")
# "copy" is left out: in identifiers it nearly always means text or clipboard copy (COPY_PADDING), not a duplicate.
# Copies of files are caught by their file names (BACKUP_NAME).
HISTORY_WORDS = {"new", "old", "legacy", "temp", "tmp", "backup", "deprecated", "obsolete"}
# Declarations of type-level names (types, components, exported functions, database objects). Locals and members
# in lowerCamelCase are left out: "newValue" in an event handler is ordinary code, not development history.
DECLARATION = re.compile(
    r"\b(?:class|interface|struct|enum|record|type|trait|namespace|module|function|fn|def|const|let|var)\s+"
    r"(?P<a>[A-Z]\w*)"
    r"|\bfunc\s+(?:\([^)]*\)\s*)?(?P<b>[A-Z]\w*)"
    r"|(?i:\bCREATE\s+(?:OR\s+ALTER\s+)?(?:TABLE|VIEW|PROCEDURE|PROC|FUNCTION|TRIGGER)\s+)(?P<d>[\w.\[\]]+)"
)


# Suppression directives, matched only where the tool reads them: an ESLint directive is a comment that starts with
# "eslint-disable"; a comment that merely mentions the word (such as a config line explaining a rule) is not one.
ESLINT_DIRECTIVE = re.compile(r"(?://|/\*|\{/\*)\s*eslint-disable(?:-next-line|-line)?\b(?P<rest>.*)")
TS_DIRECTIVE = re.compile(r"(?://|/\*)\s*@ts-(ignore|expect-error|nocheck)\b")
PRAGMA = re.compile(r"^\s*#pragma\s+warning\s+disable\b(?P<rest>.*)")
RUST_ATTRIBUTE = re.compile(r"#!?\[\s*(?P<kind>allow|expect)\s*\((?P<rest>.*)")
NOLINT = re.compile(r"//nolint\b(?P<rest>.*)")
# SQLFluff reads only the text after a comment's last "--": the reason comes first, the directive last.
NOQA = re.compile(r"--\s*noqa\b", re.IGNORECASE)
NOQA_WITH_REASON = re.compile(r"--\s*(?!noqa\b)\S[^\n]*?--\s*noqa\b", re.IGNORECASE)
SQUAWK_IGNORE = re.compile(r"--\s*squawk-ignore\b(?P<rest>.*)", re.IGNORECASE)
FLYWAY_MIGRATION = re.compile(r"^[VUR]\d+(?:[._]\d+)*__")


def suppression_problem(line: str) -> str | None:
    """A lint or compiler suppression without the reason AG-27 requires, or a forbidden one.

    `line` may hold several source lines joined (an attribute the formatter split over lines, see `statements`).
    """
    if TS_DIRECTIVE.search(line):
        return "TypeScript suppression comment (TS-28 forbids it)"
    match = ESLINT_DIRECTIVE.search(line)
    if match and not re.search(r"\s--\s*\S", match.group("rest")):
        return "eslint-disable without ' -- reason'"
    match = PRAGMA.search(line)
    if match and not re.search(r"//\s*\S", match.group("rest")):
        return "#pragma warning disable without '// reason'"
    if re.search(r"\[\s*(?:assembly:\s*)?SuppressMessage\s*\(", line) and \
            not re.search(r"Justification\s*=\s*\"[^\"]+\"", line):
        return "SuppressMessage without Justification"
    match = RUST_ATTRIBUTE.search(line)
    if match and match.group("kind") == "allow":
        return "#[allow] is forbidden: use #[expect(lint, reason = \"...\")]"
    if match and not re.search(r"reason\s*=\s*\"[^\"]+\"", match.group("rest")):
        return "#[expect] without reason = \"...\""
    match = NOLINT.search(line)
    if match and not re.search(r"//\s*\S", match.group("rest")):
        return "//nolint without '// reason'"
    if NOQA.search(line) and not NOQA_WITH_REASON.search(line):
        return "noqa without a reason before it ('-- reason -- noqa: RULE')"
    match = SQUAWK_IGNORE.search(line)
    if match and not re.search(r"--\s*\S", match.group("rest")):
        return "squawk-ignore without ' -- reason' ('-- squawk-ignore rule -- reason')"
    return None


# An attribute opened on one line and closed on a later one: a formatter splits a long one over lines.
OPEN_ATTRIBUTE = re.compile(r"#!?\[\s*(?:allow|expect)\s*\(|\[\s*(?:assembly:\s*)?SuppressMessage\s*\(")


def without_strings(line: str) -> str:
    return STRING_LITERAL.sub(lambda m: m.group()[0] * 2, line)


def statements(lines: list[str]) -> list[str]:
    """The lines, with an attribute split over several lines joined back into one (up to 12 lines)."""
    joined: list[str] = []
    index = 0
    while index < len(lines):
        line = lines[index]
        index += 1
        if OPEN_ATTRIBUTE.search(line) and ")]" not in line:
            parts = [line]
            while index < len(lines) and len(parts) < 12:
                parts.append(lines[index].strip())
                index += 1
                if ")]" in parts[-1]:
                    break
            line = " ".join(parts)
        joined.append(line)
    return joined


def split_words(name: str) -> list[str]:
    name = name.split(".")[-1].strip("[]")
    return [w.lower() for w in re.findall(r"[A-Z]+(?![a-z])\d*|[A-Z][a-z0-9]*|[a-z0-9]+", name)]


def history_word(name: str, is_go_func: bool = False) -> str | None:
    words = split_words(name)
    if len(words) < 2:
        return None
    for index, word in enumerate(words):
        if word == "new" and index == 0 and is_go_func:
            continue  # Go constructors are named NewXxx by convention.
        if word in HISTORY_WORDS or re.fullmatch(r"v\d+", word):
            return word
    return None


WORD_TOKEN = re.compile(r"[A-Z]+(?![a-z])\d*|[A-Z][a-z0-9]*|[a-z0-9]+")


def without_word(name: str, word: str) -> str | None:
    """The name with the history word taken out: NewOrderForm -> OrderForm, order-form-old -> order-form."""
    for match in WORD_TOKEN.finditer(name):
        if match.group().lower() == word:
            before, after = name[:match.start()], name[match.end():]
            if before.endswith(("-", "_", ".")) and not after[:1].isalnum():
                before = before[:-1]
            elif not before and after[:1] in ("-", "_", "."):
                after = after[1:]
            twin = before + after
            return twin if twin and twin != name else None
    return None


def twin_exists(root: Path, name: str, word: str, timeout: int, folder: Path | None = None) -> bool:
    """True when the same name without the history word also exists: two versions of one thing (AG-18, AG-19).

    For a file, the twin is a file of the same folder; for a declaration, the twin name in any code file. A
    one-word twin (BackupService -> Service) is too common to mean anything: not looked for.
    """
    twin = without_word(name, word)
    if not twin:
        return False
    if folder is not None:
        return any(p.name.split(".")[0].lower() == twin.lower() for p in folder.iterdir() if p.is_file())
    twin = twin.split(".")[-1].strip("[]")
    if len(split_words(twin)) < 2:
        return False
    # In code files only, outside the kit: a rule file may quote the name as an example.
    code_files = [f"*{ext}" for ext in sorted(CODE_EXTENSIONS)]
    code, _ = c.git(["grep", "-q", "-I", "-w", "--untracked", "-F", "-e", twin, "--", *code_files,
                     ":(exclude).claude/**"], root, timeout)
    return code == 0


def added_lines(root: Path, files: list[Path], timeout: int, base: str = "HEAD") -> dict[Path, list[str]]:
    """Lines each file adds compared with `base`; every line of a file `base` does not have."""
    added: dict[Path, list[str]] = {}
    for file in files:
        rel = c.relative(file, root)
        if rel is not None and not is_new_file(root, file, timeout, base):
            # One file at a time, by path: no file name to parse back out of the diff (quoted, tabs, accents).
            code, out = c.git(["diff", base, "--no-color", "--unified=0", "--no-ext-diff", "--", rel], root, timeout)
            if code == 0:
                in_hunk = False
                lines = []
                for line in out.splitlines():
                    if line.startswith("@@"):
                        in_hunk = True
                    elif in_hunk and line.startswith("+"):
                        lines.append(line[1:])
                added[file] = lines
                continue
        try:
            if file.stat().st_size > MAX_FILE_BYTES:
                continue
            data = file.read_bytes()
        except OSError:
            continue
        if b"\0" in data:
            continue
        added[file] = data.decode("utf-8", errors="replace").splitlines()
    return added


def is_new_file(root: Path, file: Path, timeout: int, base: str = "HEAD") -> bool:
    rel = c.relative(file, root)
    code, _ = c.git(["cat-file", "-e", f"{base}:{rel}"], root, timeout)
    return code != 0


def history_patterns(config: dict) -> tuple[list[re.Pattern], list[str]]:
    """Compiled `allowedHistoryPatterns`, and one error per pattern that is not a valid regular expression."""
    patterns: list[re.Pattern] = []
    errors: list[str] = []
    for pattern in config.get("allowedHistoryPatterns") or []:
        try:
            patterns.append(re.compile(pattern))
        except (re.error, TypeError) as error:
            errors.append(f"allowedHistoryPatterns: '{pattern}' is not a valid regular expression ({error})")
    return patterns, errors


def check(root: Path, files: list[Path], config: dict, timeout: int, base: str = "HEAD") -> tuple[list[str], list[str]]:
    """Returns (blocking findings, notes): what the files add compared with `base`.

    A history word blocks in pre-release when the name without it also exists (OrderForm beside NewOrderForm: two
    versions of one thing); otherwise, and in a released project, it is a note for the reviewer.
    """
    pre_release = config.get("lifecycle") != "released"
    allowed_names = set(config.get("allowedHistoryNames") or [])
    patterns, pattern_errors = history_patterns(config)
    # A broken pattern would silently stop accepting names the human meant to accept: the human must fix it.
    blocking: list[str] = [f"{error} in .claude/nrx3-standards/config.json; ask the human to fix it"
                           for error in pattern_errors]
    warnings: list[str] = []
    # AGENTS.md and CLAUDE.md quote the markers they forbid (AG-26): they are instructions, not work.
    files = [f for f in files if not c.is_kit_instructions(c.relative(f, root))]

    def allowed(name: str) -> bool:
        return name in allowed_names or any(p.search(name) for p in patterns)

    def history(finding: str, twin: bool) -> None:
        if pre_release and twin:
            blocking.append(finding + "; the name without it exists too: keep one version")
        else:
            warnings.append(finding)

    for file in files:
        rel = c.relative(file, root)
        name = file.name
        if BACKUP_NAME.search(name):
            blocking.append(f"{rel}: backup or temporary file (AG-19)")
        elif is_new_file(root, file, timeout, base):
            stem = name.split(".")[0]
            word = None if FLYWAY_MIGRATION.match(name) else history_word(stem)  # V001__x.sql: a migration
            if word and not allowed(stem):
                history(f"{rel}: file name carries the history word '{word}' (AG-18, AG-19)",
                        twin_exists(root, stem, word, timeout, folder=file.parent))

    for file, lines in added_lines(root, files, timeout, base).items():
        rel = c.relative(file, root)
        is_code = file.suffix.lower() in CODE_EXTENSIONS
        for line in statements(lines) if is_code else lines:
            snippet = line.strip()[:120]
            if UNFINISHED.search(line):
                blocking.append(f"{rel}: unfinished-work marker (AG-26): {snippet}")
            if not is_code:
                continue
            if SKIPPED_TEST.search(without_strings(line)):
                blocking.append(f"{rel}: skipped or focused test (AG-26): {snippet}")
            problem = suppression_problem(line)
            if problem:
                blocking.append(f"{rel}: {problem} (AG-27): {snippet}")
            if pre_release and DEPRECATION.search(line):
                blocking.append(f"{rel}: deprecation marker in pre-release; remove the old element instead (AG-12): "
                                f"{snippet}")
            for match in DECLARATION.finditer(line):
                declared = match.group("a") or match.group("b") or match.group("d")
                if not declared or allowed(declared):
                    continue
                word = history_word(declared, is_go_func=bool(match.group("b")) and file.suffix == ".go")
                if word:
                    history(f"{rel}: '{declared}' carries the history word '{word}' (AG-18, AG-19; accepted names "
                            f"go in allowedHistoryNames or allowedHistoryPatterns)",
                            twin_exists(root, declared, word, timeout))
    return blocking, warnings
