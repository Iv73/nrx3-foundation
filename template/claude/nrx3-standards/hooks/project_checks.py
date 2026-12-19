"""nrx3 standards, Stop hook: checks that depend on the project's own documents, whatever its languages.

- Traceability (AG-38): every requirement identifier found in the requirement documents is cited by at least one test
  file (in a test's name, attribute or tag). Off while `requirements.docs` is empty.
- Values in translations (CQ-23): a digit in a translation string, outside a placeholder, is a business value typed
  into the text instead of interpolated from its constant. Off while `translations.globs` is empty. JSON files only.
Each function returns a list of findings; an empty list means the check passed or is off.
"""

from __future__ import annotations

import fnmatch
import json
import os
import re
from pathlib import Path

import common as c

# Placeholders whose content is not literal text: {{name}}, {0}, {count, plural, ...} (nested), %d, %1$s, %(name)s.
PRINTF = re.compile(r"%(?:\d+\$)?(?:\([^)]*\))?[-+ #0]*\d*(?:\.\d+)?[a-zA-Z]")
BRACES = re.compile(r"\{[^{}]*\}")
DIGIT = re.compile(r"\d")


def project_files(root: Path, globs: list[str], config: dict) -> list[Path]:
    patterns = [c._glob_to_regex(g) for g in globs]
    found = []
    for directory, subdirs, names in os.walk(root):
        base = Path(directory)
        # Prune .git and excluded folders (node_modules, build output) instead of walking into them.
        subdirs[:] = [d for d in subdirs if d != ".git" and not c.is_excluded(base / d / "_", root, config)]
        for name in names:
            path = base / name
            rel = path.relative_to(root).as_posix()
            if any(p.match(rel) for p in patterns) and not c.is_excluded(path, root, config):
                found.append(path)
    return found


def read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def check_traceability(root: Path, config: dict, claimed: str = "") -> tuple[list[str], list[str]]:
    """(blocking, pending): requirements no test cites.

    Blocking: those the agent worked on, cited in its report or in the code files it changed. Pending: the others,
    which may belong to slices not built yet; they are reported, not blocked.
    """
    settings = config.get("requirements") or {}
    docs, pattern, test_globs = settings.get("docs") or [], settings.get("idPattern"), settings.get("testGlobs") or []
    if not docs:
        return [], []
    if not pattern or not test_globs:
        return ["requirements: 'docs' is set but 'idPattern' or 'testGlobs' is empty; set both or empty 'docs'."], []
    try:
        id_re = re.compile(pattern)
    except re.error as error:
        return [f"requirements: idPattern '{pattern}' is not a valid regular expression ({error})."], []
    ids: dict[str, str] = {}
    for doc in project_files(root, docs, config):
        for match in id_re.finditer(read(doc)):
            ids.setdefault(match.group(0), doc.relative_to(root).as_posix())
    if not ids:
        return [], []
    tests = "\n".join(read(f) for f in project_files(root, test_globs, config))

    def cited(text: str, rid: str) -> bool:
        return re.search(r"(?<![\w-])" + re.escape(rid) + r"(?![\w-])", text) is not None

    missing = sorted(i for i in ids if not cited(tests, i))
    blocking = [f"{i} ({ids[i]}) is cited by no test (AG-38)." for i in missing if cited(claimed, i)]
    return blocking, [i for i in missing if not cited(claimed, i)]


def literal_text(value: str) -> str:
    text = PRINTF.sub(" ", value)
    previous = None
    while previous != text:  # innermost braces first, so nested ICU messages disappear whole
        previous, text = text, BRACES.sub(" ", text)
    return text


def strings(node, path: str = ""):
    if isinstance(node, dict):
        for key, value in node.items():
            yield from strings(value, f"{path}.{key}" if path else str(key))
    elif isinstance(node, list):
        for index, value in enumerate(node):
            yield from strings(value, f"{path}[{index}]")
    elif isinstance(node, str):
        yield path, node


def check_translations(root: Path, files: list[Path], config: dict) -> list[str]:
    settings = config.get("translations") or {}
    globs, exempt = settings.get("globs") or [], settings.get("exemptKeys") or []
    if not globs:
        return []
    patterns = [c._glob_to_regex(g) for g in globs]
    findings = []
    for file in files:
        rel = c.relative(file, root)
        if rel is None or not any(p.match(rel) for p in patterns):
            continue
        if file.suffix.lower() != ".json":
            findings.append(f"{rel}: only JSON translation files are checked; remove it from translations.globs.")
            continue
        try:
            data = json.loads(read(file))
        except json.JSONDecodeError as error:
            findings.append(f"{rel}: not valid JSON ({error}).")
            continue
        for key, value in strings(data):
            if DIGIT.search(literal_text(value)) and not any(fnmatch.fnmatchcase(key, e) for e in exempt):
                findings.append(f"{rel}: {key} = {value!r} has a number typed into the text (CQ-23): interpolate it "
                                "from its constant, or add the key to translations.exemptKeys if the number is "
                                "not a business value.")
    return findings
