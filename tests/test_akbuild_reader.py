"""AK Build reader tests.

The reader was renamed from its pre-rebrand name (2026-12-05): module
``readers/akbuild.py``, CLI key ``--tool akbuild``. These tests pin the new
name, the exported labels, and that the old CLI key is no longer accepted.

The two Durable Object namespace names are the one deliberate exception:
they are identifiers in existing on-disk state, so they keep their literal
values. Nothing in an exported document may carry the old names.
"""

import json
import sqlite3
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from readers.akbuild import THINK_AGENT, AkbuildReader, list_sessions, read

ROOT = Path(__file__).parent.parent
DO_ID = "do123"


def _fixture(tmp_path: Path) -> Path:
    do_dir = tmp_path / "state" / "v3" / "do" / THINK_AGENT
    do_dir.mkdir(parents=True)
    conn = sqlite3.connect(do_dir / f"{DO_ID}.sqlite")
    conn.execute(
        "CREATE TABLE assistant_messages (id TEXT, session_id TEXT, role TEXT,"
        " content TEXT, created_at TEXT)"
    )
    rows = [
        ("m1", "", "user",
         {"parts": [{"type": "text", "text": "build me a thing"}]},
         "2026-12-05 10:00:00"),
        ("m2", "", "assistant",
         {"parts": [{"type": "reasoning", "text": ""},
                    {"type": "reasoning", "text": "thinking it over"},
                    {"type": "text", "text": "here it is"}]},
         "2026-12-05 10:00:01"),
        ("m3", "", "assistant",
         {"parts": [{"type": "tool-bash", "toolName": "bash",
                     "toolCallId": "call-1", "state": "output-available",
                     "input": {"command": "ls"}, "output": "file.txt"}]},
         "2026-12-05 10:00:02"),
    ]
    conn.executemany(
        "INSERT INTO assistant_messages VALUES (?, ?, ?, ?, ?)",
        [(mid, sid, role, json.dumps(body), stamp)
         for mid, sid, role, body, stamp in rows],
    )
    conn.commit()
    conn.close()
    return tmp_path


def test_list_and_read_think_session(tmp_path):
    root = _fixture(tmp_path)
    reader = AkbuildReader(str(root))
    try:
        sessions = reader.list_sessions()
        assert [s["id"] for s in sessions] == [DO_ID]
        doc = reader.read_session(DO_ID)
    finally:
        reader.disconnect()

    assert doc["id"] == f"akbuild_{DO_ID}"
    assert doc["agent"] == {"name": "akbuild-think", "provider": "akbuild",
                            "variant": "default"}
    assert [e["type"] for e in doc["entries"]] == [
        "user-query", "thought", "answer", "action", "observation",
    ]
    action = next(e for e in doc["entries"] if e["type"] == "action")
    assert action["tool"] == "bash"
    assert action["agent"] == "akbuild-think"
    # Empty reasoning text and the empty session_id column are gaps.
    assert doc["digest"]["has_gaps"] is True

    exported = json.dumps(doc)
    assert "vibesdk" not in exported
    assert "vibeedge" not in exported


def test_module_level_contract(tmp_path):
    root = _fixture(tmp_path)
    assert [s["id"] for s in list_sessions(str(root))] == [DO_ID]
    assert read(str(root), DO_ID)["id"] == f"akbuild_{DO_ID}"


def test_cli_export_choices_use_akbuild():
    result = subprocess.run(
        [sys.executable, "-m", "cli.main", "export", "--help"],
        cwd=ROOT, capture_output=True, text=True,
    )
    assert result.returncode == 0
    assert "akbuild" in result.stdout
    assert "vibeedge" not in result.stdout.lower()


def test_cli_rejects_old_tool_name():
    result = subprocess.run(
        [sys.executable, "-m", "cli.main", "export",
         "--tool", "vibeedge", "--session", "x"],
        cwd=ROOT, capture_output=True, text=True,
    )
    assert result.returncode == 2
    assert "invalid choice" in result.stderr
