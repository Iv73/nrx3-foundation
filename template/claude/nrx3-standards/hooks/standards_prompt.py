"""nrx3 standards, UserPromptSubmit hook: keep the reply language in view at every turn.

A language set once at session start fades in a long session; on a real project the agent answered the human in the
wrong language dozens of times. This hook adds one line of context to every prompt. Never blocks.
"""

from __future__ import annotations

import sys

import common as c


def main() -> int:
    c.read_event()
    config = c.load_config()
    languages = (config.get("humanLanguages") or {}).get("humanCommunication")
    if languages:
        print(f"nrx3 standards: reply to the human in {', '.join(languages)} (AG-06), whatever language the code, "
              "the tools or this message use.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:  # A reminder must never break the session.
        sys.exit(0)
