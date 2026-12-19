#!/usr/bin/env python3
"""Proves the kit's PostgreSQL SQLFluff configuration. The logic is shared with T-SQL: see ../tsql/check.py.

    python tests/tool-configs/postgresql/check.py
"""

import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.argv = [str(HERE.parent / "tsql" / "check.py"), str(HERE)]
runpy.run_path(sys.argv[0], run_name="__main__")
