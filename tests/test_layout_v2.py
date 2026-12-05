"""Layout tests: both readers must handle the old and the current store.

Found 2026-12-05: AgentSON could not see any session written by OpenCode 2.x
or MiniMax 3.x, because each reader knew only the older on-disk shape and
said "not found" rather than "layout not supported". These tests pin both
layouts, and pin the warning that fires when a newer one appears.
"""

import base64
import json
import sqlite3
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from readers import minimax_v2
from readers.minimax import list_sessions as minimax_list
from readers.minimax import read as minimax_read
from readers.opencode import list_sessions as opencode_list
from readers.opencode import read as opencode_read


# --- OpenCode ---

def _opencode_v1(path: Path) -> None:
    conn = sqlite3.connect(path)
    conn.executescript("""
        CREATE TABLE session (id TEXT PRIMARY KEY, title TEXT, model TEXT, agent TEXT,
            directory TEXT, time_created INTEGER, time_updated INTEGER,
            tokens_input INTEGER, tokens_output INTEGER, cost REAL);
        CREATE TABLE message (id TEXT PRIMARY KEY, session_id TEXT, role TEXT,
            time_created INTEGER, time_updated INTEGER, data TEXT);
        CREATE TABLE part (id TEXT PRIMARY KEY, message_id TEXT, session_id TEXT,
            type TEXT, time_created INTEGER, time_updated INTEGER, data TEXT);
    """)
    conn.execute("INSERT INTO session VALUES ('ses_v1', 'Old', '{}', 'build', 'C:/w', 1000, 2000, 10, 5, 0)")
    conn.execute("INSERT INTO message VALUES ('m1', 'ses_v1', 'user', 1000, 1000, ?)",
                 (json.dumps({"role": "user"}),))
    conn.execute("INSERT INTO part VALUES ('p1', 'm1', 'ses_v1', 'text', 1000, 1000, ?)",
                 (json.dumps({"type": "text", "text": "old layout question"}),))
    conn.commit()
    conn.close()


def _opencode_v2(path: Path, extra_table: str = "") -> None:
    conn = sqlite3.connect(path)
    conn.executescript("""
        CREATE TABLE session_v2 (id TEXT PRIMARY KEY, title TEXT, model TEXT, agent TEXT,
            directory TEXT, time_created INTEGER, time_updated INTEGER,
            tokens_input INTEGER, tokens_output INTEGER, cost REAL);
        CREATE TABLE session_message (id TEXT PRIMARY KEY, session_id TEXT,
            type TEXT, seq INTEGER, time_created INTEGER, data TEXT);
    """)
    conn.execute("INSERT INTO session_v2 VALUES ('ses_v2', 'New', ?, 'build', 'C:/w', 5000, 9000, 20, 8, 0)",
                 (json.dumps({"id": "minimax-m3", "providerID": "minimax"}),))
    rows = [
        ("m1", "user", 1, 5000, {"text": "new layout question"}),
        ("m2", "assistant", 2, 6000, {"content": [
            {"type": "reasoning", "text": "thinking"},
            {"type": "text", "text": "the answer"},
            {"type": "tool", "name": "bash", "state": {
                "status": "completed", "input": {"command": "ls"},
                "content": [{"type": "text", "text": "file.txt"}]}},
        ]}),
        ("m3", "system", 3, 7000, {"text": "injected notice"}),
    ]
    for msg_id, kind, seq, stamp, data in rows:
        conn.execute("INSERT INTO session_message VALUES (?, 'ses_v2', ?, ?, ?, ?)",
                     (msg_id, kind, seq, stamp, json.dumps(data)))
    if extra_table:
        conn.execute(f"CREATE TABLE {extra_table} (id TEXT)")
    conn.commit()
    conn.close()


def test_opencode_v2_reads_current_layout(tmp_path):
    db = tmp_path / "opencode.db"
    _opencode_v2(db)

    doc = opencode_read(str(db), "ses_v2")
    types = [entry["type"] for entry in doc["entries"]]

    assert doc["metadata"]["layout"] == "v2"
    assert "user-query" in types
    assert "thought" in types
    assert "answer" in types
    action = next(e for e in doc["entries"] if e["type"] == "action")
    assert action["tool"] == "bash"
    assert "file.txt" in action["output"]
    # A system row is a notice, never a query.
    assert all(e.get("text") != "injected notice" for e in doc["entries"]
               if e["type"] == "user-query")


def test_opencode_v1_still_reads(tmp_path):
    db = tmp_path / "opencode.db"
    _opencode_v1(db)

    doc = opencode_read(str(db), "ses_v1")
    assert doc["metadata"]["layout"] == "v1"
    assert doc["entries"]


def test_opencode_lists_both_layouts(tmp_path):
    db = tmp_path / "opencode.db"
    _opencode_v1(db)
    conn = sqlite3.connect(db)
    conn.executescript("""
        CREATE TABLE session_v2 (id TEXT PRIMARY KEY, title TEXT, model TEXT, agent TEXT,
            directory TEXT, time_created INTEGER, time_updated INTEGER,
            tokens_input INTEGER, tokens_output INTEGER, cost REAL);
    """)
    conn.execute("INSERT INTO session_v2 VALUES ('ses_v2', 'New', '{}', 'build', 'C:/w', 5000, 9000, 0, 0, 0)")
    conn.commit()
    conn.close()

    ids = {session["id"] for session in opencode_list(str(db), limit=None)}
    assert ids == {"ses_v1", "ses_v2"}


def test_opencode_warns_on_unknown_layout(tmp_path, capsys):
    db = tmp_path / "opencode.db"
    _opencode_v2(db, extra_table="session_v3")

    opencode_list(str(db), limit=None)
    assert "session_v3" in capsys.readouterr().err


# --- MiniMax ---

SESSION = "mvs_test_0001"


def _minimax_v2(root: Path, with_index: bool = True) -> None:
    history = root / "v2" / "sessions" / "2026" / "12" / "05" / (
        "10-00-00-000-session_" + base64.urlsafe_b64encode(
            SESSION.encode()).decode().rstrip("="))
    history.mkdir(parents=True)
    records = [
        {"message_id": "h1", "message": {"role": "user", "timestamp": 1000,
            "content": [{"type": "text", "text": "<system-reminder>host text</system-reminder>"}]}},
        {"message_id": "h2", "message": {"role": "assistant", "timestamp": 2000,
            "content": [{"type": "text", "text": "an answer"}]}},
        {"message_id": "h3", "message": {"role": "toolResult", "toolCallId": "c1",
            "timestamp": 1500, "content": [{"type": "text", "text": "orphan result"}]}},
    ]
    with open(history / "messages.jsonl", "w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record) + "\n")

    if not with_index:
        return
    index = root / "v2" / "sqlite" / "runtime-state.sqlite"
    index.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(index)
    conn.executescript("""
        CREATE TABLE local_runtime_sessions (session_id TEXT PRIMARY KEY,
            agent_name TEXT, title TEXT, status TEXT, runtime TEXT,
            workspace_dir TEXT, created_at_ms INTEGER, updated_at_ms INTEGER,
            history_relative_dir TEXT, parent_session_id TEXT);
        CREATE TABLE local_runtime_message_rows (session_id TEXT, msg_id TEXT,
            role TEXT, data_json TEXT, created_at_ms INTEGER);
        CREATE TABLE local_runtime_token_usage (session_id TEXT, model TEXT,
            ts INTEGER, input_tokens INTEGER, output_tokens INTEGER,
            reasoning_tokens INTEGER, cache_read_tokens INTEGER,
            cache_write_tokens INTEGER, cost_usd REAL);
    """)
    conn.execute("INSERT INTO local_runtime_sessions VALUES (?, 'mavis', 'Test', "
                 "'completed', 'pi-agent', 'C:/w', 1000, 2000, NULL, NULL)", (SESSION,))
    conn.execute("INSERT INTO local_runtime_message_rows VALUES (?, 'i1', 'user', ?, 1200)",
                 (SESSION, json.dumps({"role": "user", "msg_content": "typed by a person"})))
    conn.execute("INSERT INTO local_runtime_token_usage VALUES (?, 'minimax/MiniMax-M3', 2000, "
                 "10, 5, 0, 0, 0, 0.0)", (SESSION,))
    conn.commit()
    conn.close()


def test_minimax_v2_reads_history_and_index(tmp_path):
    _minimax_v2(tmp_path)

    doc = minimax_read(str(tmp_path), SESSION)
    queries = [e for e in doc["entries"] if e["type"] == "user-query"]

    assert doc["metadata"]["layout"] == "v2"
    assert [q["text"] for q in queries] == ["typed by a person"]
    # The host reminder is not a query and not lost.
    assert any(e["type"] == "observation" and "host text" in (e.get("text") or "")
               for e in doc["entries"])
    # A tool result with no call in the file is labelled, not dropped.
    assert any("orphan result" in (e.get("text") or "") for e in doc["entries"])


def test_minimax_v2_lists_without_index(tmp_path):
    _minimax_v2(tmp_path, with_index=False)

    sessions = minimax_list(str(tmp_path), limit=None)
    assert [s["id"] for s in sessions] == [SESSION]
    assert sessions[0]["layout"] == "v2"
    assert minimax_read(str(tmp_path), SESSION)["entries"]


def test_minimax_v2_reports_model(tmp_path):
    _minimax_v2(tmp_path)

    session = minimax_list(str(tmp_path), limit=None)[0]
    assert session["model"] == "MiniMax-M3"


def test_minimax_legacy_db_still_reads(tmp_path):
    root = tmp_path / ".minimax"
    root.mkdir()
    conn = sqlite3.connect(root / "sqlite.db")
    conn.executescript("""
        CREATE TABLE sessions (session_id TEXT PRIMARY KEY, title TEXT,
            agent_name TEXT, created_at TEXT, updated_at TEXT,
            effective_model TEXT, status TEXT);
        CREATE TABLE session_messages (id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT, msg_id TEXT, role TEXT, data TEXT, timestamp TEXT);
        CREATE TABLE token_usage (id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT, input_tokens INTEGER, output_tokens INTEGER,
            cost REAL, ts TEXT);
    """)
    conn.execute("INSERT INTO sessions VALUES ('legacy-1', 'Old', 'mavis', "
                 "'2026-01-01T00:00:00Z', '2026-01-01T01:00:00Z', 'MiniMax-M1', 'completed')")
    conn.execute("INSERT INTO session_messages (session_id, msg_id, role, data, timestamp) "
                 "VALUES ('legacy-1', 'm1', 'user', ?, '2026-01-01T00:00:00Z')",
                 (json.dumps({"msg_content": "legacy question", "msg_type": 1}),))
    conn.commit()
    conn.close()

    doc = minimax_read(str(root), "legacy-1")
    assert doc["metadata"]["layout"] == "legacy"
    assert any(e["type"] == "user-query" for e in doc["entries"])


def test_minimax_warns_on_unknown_layout(tmp_path, capsys):
    _minimax_v2(tmp_path)
    (tmp_path / "v3").mkdir()

    minimax_list(str(tmp_path), limit=None)
    assert "v3" in capsys.readouterr().err
