"""Make command-line entry points run in Python's UTF-8 mode.

tau2 opens result files without an explicit encoding and prints emoji. On a
Chinese-locale Windows machine the default code page is GBK, which breaks both.
Entry points call ``ensure_utf8_mode()`` first: if UTF-8 mode is off, the same
command is re-run as a child process with ``-X utf8`` and its exit code returned.
"""

from __future__ import annotations

import os
import subprocess
import sys


def ensure_utf8_mode() -> None:
    if sys.flags.utf8_mode:
        return
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, "-X", "utf8", *sys.orig_argv[1:]], env=env)
    sys.exit(r.returncode)
