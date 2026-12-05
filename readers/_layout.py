"""Shared layout-detection helpers for readers that open another tool's store.

Why this module exists (2026-12-05). OpenCode moved its sessions from the
``session`` / ``message`` / ``part`` tables to ``session_v2`` /
``session_message``. MiniMax moved from ``~/.minimax/sqlite.db`` to
``~/.minimax/v2/``. Both readers knew one layout, listed what they could
see, and said nothing about the rest. On the machine where this was found,
242 OpenCode sessions and every MiniMax session were invisible, and no
command reported it.

Three rules, applied by both readers:

1. Open the other tool's database read-only. It is live data owned by a
   running program; a reader has no reason to hold a write lock on it.
2. Read whichever supported layout is present, and prefer the newest.
3. Warn on stderr when a newer layout family exists. The next format change
   must be loud, not a smaller session list.
"""

import re
import sqlite3
import sys
from pathlib import Path

# Warn once per location per process: `list --all` and `export --all` both
# call the reader many times, and one warning says everything.
_warned = set()


def connect_read_only(db_path: str, timeout: float = 10.0) -> sqlite3.Connection:
    """Open ``db_path`` so this process cannot write to it.

    Falls back to SQLite's normal open when the read-only open fails, so a
    missing file or an unsharable WAL database behaves exactly as it did
    before this helper existed.
    """
    conn = None
    try:
        conn = sqlite3.connect(_read_only_uri(db_path), uri=True, timeout=timeout)
        conn.execute("SELECT count(*) FROM sqlite_master").fetchone()
        return conn
    except sqlite3.OperationalError:
        if conn is not None:
            conn.close()
        return sqlite3.connect(db_path, timeout=timeout)


def _read_only_uri(db_path: str) -> str:
    # as_uri() percent-encodes spaces and punctuation that would otherwise
    # be read as URI syntax.
    return Path(db_path).resolve().as_uri() + "?mode=ro"


def table_names(conn: sqlite3.Connection) -> set:
    """Every table name in the open database."""
    rows = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
    return {row[0] for row in rows}


def unknown_layout_tables(tables, supported: int, families) -> list:
    """Tables named ``<family>_v<N>`` with ``N`` above what the reader knows.

    ``families`` is the list of base names a layout version can follow, for
    example ``["session", "session_message", "message", "part"]``.
    """
    pattern = re.compile(r"^(?:" + "|".join(re.escape(f) for f in families) + r")_v(\d+)$")
    unknown = []
    for name in tables:
        match = pattern.match(name)
        if match and int(match.group(1)) > supported:
            unknown.append(name)
    return sorted(unknown)


def warn_unknown_layout(where: str, unknown, reader: str) -> bool:
    """Print one warning when ``where`` holds layouts ``reader`` cannot read.

    Returns True only on the call that printed, so tests can assert on it
    without capturing stderr.
    """
    if not unknown or where in _warned:
        return False
    _warned.add(where)
    print(
        "WARNING: %s holds a newer storage layout this AgentSON reader does not"
        " know: %s. Sessions stored only there are invisible. Update %s and"
        " re-run." % (where, ", ".join(unknown), reader),
        file=sys.stderr,
    )
    return True


def as_int(value, default: int = 0) -> int:
    """A sort key for values that are usually epoch milliseconds.

    Accepts an ISO-8601 string too, because the earliest MiniMax databases
    stored timestamps as text.
    """
    if isinstance(value, bool):
        return default
    if isinstance(value, (int, float)):
        return int(value)
    if isinstance(value, str):
        text = value.strip()
        if text.isdigit():
            return int(text)
        try:
            from datetime import datetime

            return int(datetime.fromisoformat(text.replace("Z", "+00:00")).timestamp() * 1000)
        except ValueError:
            return default
    return default
