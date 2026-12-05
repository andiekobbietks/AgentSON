"""MiniMax v2 session store, in the row shape ``readers/minimax.py`` already converts.

MiniMax 3.x stopped writing ``~/.minimax/sqlite.db``. It now writes:

  ~/.minimax/v2/sessions/<YYYY/MM/DD>/<HH-MM-SS-mmm>-session_<base64url id>/
      messages.jsonl          the complete history, one record per line
  ~/.minimax/v2/sqlite/runtime-state.sqlite
      an index: local_runtime_sessions, local_runtime_message_rows,
      local_runtime_token_usage

The legacy reader could not see any of that (found 2026-12-05: 12 sessions
on disk, 0 listed, no error). This module reads both and returns the same
row dicts the legacy reader consumes, so every MiniMax layout goes through
one conversion path.

The history file is preferred for messages, because a plain file outlives an
index schema. The index supplies the title, status and token totals when it
can be opened, and message rows when the history file is gone. Neither is
required for a session to be listed.
"""

import base64
import json
import re
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from ._layout import as_int, connect_read_only, warn_unknown_layout

SUPPORTED_LAYOUT = 2
READER = "readers/minimax.py"
LEGACY_DB = "sqlite.db"
INDEX_PATH = ("v2", "sqlite", "runtime-state.sqlite")
SESSIONS_DIR = ("v2", "sessions")
_DIR_MARKER = "-session_"

# Text MiniMax puts into the conversation itself. It arrives under the
# `user` role but no person typed it, so it is handed on as `system`.
_INJECTED_TAGS = ("<background-task-finished>", "<system-reminder>")

_STATUS_BY_RESULT = {False: 2, True: 3}  # legacy codes: 2 success, 3 error


def resolve_root(path) -> Optional[Path]:
    """The MiniMax data directory for ``path``, or None when there is none.

    ``path`` is either that directory or the legacy ``sqlite.db`` inside it.
    """
    root = Path(path)
    if not root.is_dir():
        root = root.parent
    return root if root.is_dir() else None


def has_sources(root: Path) -> bool:
    """True when MiniMax left anything this reader can open under ``root``."""
    return (
        (root / LEGACY_DB).exists()
        or root.joinpath(*SESSIONS_DIR).is_dir()
        or root.joinpath(*INDEX_PATH).exists()
    )


def warn_newer_layout(root: Path) -> bool:
    """Warn once when a ``v3``-style data directory exists beside ``v2``."""
    newer = []
    if root.is_dir():
        for entry in root.iterdir():
            match = re.fullmatch(r"v(\d+)", entry.name)
            if match and entry.is_dir() and int(match.group(1)) > SUPPORTED_LAYOUT:
                newer.append(entry.name)
    return warn_unknown_layout(str(root), sorted(newer), READER)


# --- discovery ---

def session_dirs(root: Path) -> Dict[str, Path]:
    """Session id -> history directory, for every ``*-session_<id>`` folder.

    Found by walking, so listing never depends on the index database.
    """
    base = root.joinpath(*SESSIONS_DIR)
    found: Dict[str, Path] = {}
    if not base.is_dir():
        return found
    for path in base.rglob("*" + _DIR_MARKER + "*"):
        if not path.is_dir():
            continue
        session_id = _decode_session_id(path.name)
        if session_id:
            found[session_id] = path
    return found


def _decode_session_id(folder: str) -> Optional[str]:
    encoded = folder.split(_DIR_MARKER, 1)[1] if _DIR_MARKER in folder else ""
    encoded += "=" * (-len(encoded) % 4)
    try:
        return base64.urlsafe_b64decode(encoded).decode("utf-8")
    except (ValueError, UnicodeDecodeError):
        return None


def load(root: Optional[Path], session_id: str) -> Optional[dict]:
    """Everything the reader needs for one v2 session, or None if there is none.

    Returns ``session`` (legacy ``sessions`` row shape), ``messages``
    (legacy ``session_messages`` row shape), ``tokens`` (legacy
    ``token_usage`` row shape), ``peers``, ``message_source`` and ``model``.
    """
    root = resolve_root(root) if root is not None else None
    if root is None:
        return None

    index = _open_index(root)
    try:
        row = _index_session_row(index, session_id)
        history_dir = _history_dir(root, session_id, row)
        index_messages = _index_message_rows(index, session_id)
        if row is None and history_dir is None and not index_messages:
            return None
        warn_newer_layout(root)

        history_file = history_dir / "messages.jsonl" if history_dir else None
        if history_file is not None and history_file.is_file():
            messages, usage, model = _history_rows(history_file)
            source = "history-file"
            # The history file carries the agent's own transcript and the
            # host notices it injected. What a person typed is only in the
            # index, so the two are merged or the export has no queries.
            messages = _merge_index_users(messages, index_messages)
        else:
            messages = index_messages
            usage, model = {}, None
            source = "index" if messages else "none"

        tokens = _index_token_rows(index, session_id) or _usage_rows(usage)
        if model is None:
            model = _index_model(index, session_id)
        return {
            "session": _session_row(session_id, root, row, history_dir, messages, model),
            "messages": messages,
            "tokens": tokens,
            "peers": _index_peer_rows(index, session_id),
            "message_source": source,
        }
    finally:
        if index is not None:
            index.close()


def summaries(root: Path) -> Dict[str, dict]:
    """Session id -> listing summary, merging the index with the folders."""
    dirs = session_dirs(root)
    merged: Dict[str, dict] = {}
    index = _open_index(root)
    try:
        if index is not None:
            models = _index_models(index)
            for row in _select(index, "local_runtime_sessions",
                               ("session_id", "agent_name", "title", "status", "created_at_ms",
                                "updated_at_ms", "workspace_dir", "runtime")):
                if row.get("session_id"):
                    merged[row["session_id"]] = {
                        "index": row,
                        "dir": dirs.get(row["session_id"]),
                        "model": models.get(row["session_id"]),
                    }
    except sqlite3.Error:
        pass
    finally:
        if index is not None:
            index.close()
    for session_id, path in dirs.items():
        if session_id not in merged:
            merged[session_id] = {"index": None, "dir": path, "model": None}
    warn_newer_layout(root)
    return merged


def listing_entry(meta: dict) -> dict:
    """One ``summaries()`` value as the listing shape ``cmd_list`` prints."""
    row = meta.get("index") or {}
    path = meta.get("dir")
    created = row.get("created_at_ms")
    updated = row.get("updated_at_ms")
    if created is None and path is not None:
        created = updated = _folder_time_ms(path)
    model = meta.get("model") or row.get("effective_model")
    return {
        "id": row.get("session_id") or _decode_session_id(path.name if path else ""),
        "title": row.get("title"),
        "agent": row.get("agent_name"),
        "framework_type": row.get("runtime") or "pi-agent",
        "model": model.split("/")[-1] if model else None,
        "model_variant": row.get("effective_model_variant"),
        "status": row.get("status"),
        "created": created,
        "updated": updated if updated is not None else created,
        "last_active_at": updated,
        "layout": "v2",
    }


# --- index database ---

def _open_index(root: Path):
    path = root.joinpath(*INDEX_PATH)
    if not path.is_file():
        return None
    try:
        conn = connect_read_only(str(path))
        conn.row_factory = sqlite3.Row
        return conn
    except sqlite3.Error:
        # Locked, mid-migration, or a schema this reader has not met. The
        # history folders still work without it.
        return None


def _select(conn, table: str, wanted, where: str = "", params: tuple = ()) -> List[dict]:
    """Rows as dicts, limited to the columns that table actually has.

    An index schema that lost or renamed a column yields fewer fields, not
    an exception.
    """
    if conn is None:
        return []
    try:
        columns = {r[1] for r in conn.execute(f"PRAGMA table_info({table})")}
        chosen = [c for c in wanted if c in columns]
        if not chosen:
            return []
        sql = f"SELECT {', '.join(chosen)} FROM {table}"
        if where:
            sql += f" WHERE {where}"
        return [dict(r) for r in conn.execute(sql, params)]
    except sqlite3.Error:
        return []


def _index_session_row(conn, session_id: str) -> Optional[dict]:
    rows = _select(
        conn, "local_runtime_sessions",
        ("session_id", "agent_name", "title", "status", "workspace_dir", "created_at_ms",
         "updated_at_ms", "runtime", "history_relative_dir", "parent_session_id"),
        "session_id = ?", (session_id,),
    )
    return rows[0] if rows else None


def _index_message_rows(conn, session_id: str) -> List[dict]:
    rows = _select(
        conn, "local_runtime_message_rows",
        ("msg_id", "role", "data_json", "created_at_ms"),
        "session_id = ?", (session_id,),
    )
    return [
        {"msg_id": r.get("msg_id"), "role": r.get("role"),
         "data": r.get("data_json"), "timestamp": r.get("created_at_ms")}
        for r in rows
    ]


def _index_token_rows(conn, session_id: str) -> List[dict]:
    return _select(
        conn, "local_runtime_token_usage",
        ("input_tokens", "output_tokens", "reasoning_tokens", "cache_read_tokens",
         "cache_write_tokens", "cost_usd", "ts"),
        "session_id = ?", (session_id,),
    )


def _index_model(conn, session_id: str) -> Optional[str]:
    rows = _select(conn, "local_runtime_token_usage", ("model",), "session_id = ?", (session_id,))
    models = [r["model"] for r in rows if r.get("model")]
    return models[-1].split("/")[-1] if models else None


def _index_models(conn) -> Dict[str, str]:
    """Session id -> model, for every session that recorded one.

    One query for the whole listing. The model is stored per token-usage
    row as ``provider/model``; the last row for a session wins.
    """
    rows = _select(conn, "local_runtime_token_usage", ("session_id", "model", "ts"))
    latest: Dict[str, tuple] = {}
    for row in rows:
        session_id, model = row.get("session_id"), row.get("model")
        if not session_id or not model:
            continue
        stamp = as_int(row.get("ts"))
        if session_id not in latest or stamp >= latest[session_id][0]:
            latest[session_id] = (stamp, model)
    return {session_id: model for session_id, (_, model) in latest.items()}


def _index_peer_rows(conn, session_id: str) -> List[dict]:
    return _select(
        conn, "local_runtime_sessions", ("session_id",),
        "parent_session_id = ?", (session_id,),
    )


def _history_dir(root: Path, session_id: str, row: Optional[dict]) -> Optional[Path]:
    relative = (row or {}).get("history_relative_dir")
    if relative:
        candidate = root.joinpath(*SESSIONS_DIR, *relative.split("/"))
        if candidate.is_dir():
            return candidate
    return session_dirs(root).get(session_id)


# --- history file ---

def _history_rows(path: Path):
    """``messages.jsonl`` as legacy message rows, plus usage totals and model.

    A tool result is a separate record in the file. It is joined to its call
    by ``toolCallId`` here, because the legacy shape keeps the result inside
    the assistant row, next to the call.
    """
    records = []
    with open(path, "r", encoding="utf-8", errors="replace") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except ValueError:
                continue  # a half-written last line while MiniMax is running

    called = set()
    results = {}
    for record in records:
        message = record.get("message") or {}
        if message.get("role") == "assistant":
            for block in message.get("content") or []:
                if isinstance(block, dict) and block.get("type") == "toolCall" and block.get("id"):
                    called.add(block["id"])
        elif message.get("role") == "toolResult" and message.get("toolCallId"):
            results.setdefault(message["toolCallId"], message)

    rows: List[dict] = []
    usage = {"input_tokens": 0, "output_tokens": 0, "cache_read_tokens": 0,
             "cache_write_tokens": 0, "cost_usd": 0.0}
    model = None
    for record in records:
        message = record.get("message") or {}
        role = message.get("role")
        stamp = message.get("timestamp")
        call_id = message.get("toolCallId")

        if role == "user":
            text = _content_text(message.get("content"))
            injected = bool(message.get("hostMetadata")) or _is_injected(text)
            if text:
                rows.append(_row(record, "system" if injected else "user", stamp,
                                 {"msg_content": text, "msg_type": 1}))

        elif role == "assistant":
            thinking, answer, calls = [], [], []
            for block in message.get("content") or []:
                if not isinstance(block, dict):
                    continue
                if block.get("type") == "thinking":
                    thinking.append(block.get("thinking") or "")
                elif block.get("type") == "text":
                    answer.append(block.get("text") or "")
                elif block.get("type") == "toolCall":
                    calls.append(_tool_call(block, results.get(block.get("id"))))
            if not (thinking or answer or calls):
                continue
            rows.append(_row(record, "assistant", stamp, {
                "msg_type": 2,
                "thinking_content": "\n".join(t for t in thinking if t) or None,
                "msg_content": "\n".join(a for a in answer if a) or None,
                "tool_calls": calls,
                "finish_reason": message.get("stopReason"),
                "model": message.get("model"),
                "provider": message.get("provider"),
            }))
            model = model or message.get("model")
            _add_usage(usage, message.get("usage") or {})

        elif role == "toolResult":
            if call_id not in called:
                # A result whose call is not in the file. Kept, and labelled,
                # rather than dropped.
                text = _result_text(message)
                if text:
                    rows.append(_row(record, "system", stamp, {
                        "msg_content": f"tool result without its call ({message.get('toolName')}): {text}",
                        "msg_type": 3,
                    }))

        elif role in ("custom", "compactionSummary"):
            text = message.get("summary") or message.get("content") or ""
            if not isinstance(text, str):
                text = json.dumps(text, ensure_ascii=False)
            if text.strip():
                rows.append(_row(record, "system", stamp, {
                    "msg_content": text, "msg_type": 3, "custom_type": message.get("customType"),
                }))

        elif role:
            rows.append(_row(record, "system", stamp, {
                "msg_content": f"unmapped record role {role!r}: "
                               + json.dumps(message, ensure_ascii=False)[:2000],
                "msg_type": 3,
            }))
    return rows, usage, model


def _row(record: dict, role: str, stamp, blob: dict) -> dict:
    # Explicit fields win over whatever the source blob carried: an index
    # row says role "user" for host notices too, and that must not overwrite
    # the role this reader decided on.
    data = {**blob, "msg_id": record.get("message_id"), "role": role,
            "timestamp": stamp, "source": "api"}
    return {"msg_id": record.get("message_id"), "role": role,
            "data": json.dumps(data, ensure_ascii=False), "timestamp": stamp}


def _merge_index_users(messages: List[dict], index_rows: List[dict]) -> List[dict]:
    """Add the user turns the index knows about but the history file omits.

    Measured on the first v2 session read (2026-12-05): ``messages.jsonl``
    held 11 ``user`` records, all host-injected notices, while the index
    held the 13 prompts the person actually typed. Without this merge the
    export has no ``user-query`` entries at all.
    """
    known = {(as_int(m.get("timestamp")), _row_text(m)[:80]) for m in messages}
    merged = list(messages)
    for row in index_rows:
        if row.get("role") != "user":
            continue
        try:
            blob = json.loads(row.get("data") or "{}")
        except ValueError:
            continue
        text = blob.get("msg_content") or ""
        if not text:
            continue
        key = (as_int(row.get("timestamp")), text[:80])
        if key in known:
            continue
        known.add(key)
        role = "system" if _is_injected(text) else "user"
        merged.append(_row({"message_id": blob.get("msg_id")}, role,
                           row.get("timestamp"), {**blob, "msg_content": text}))
    merged.sort(key=lambda m: as_int(m.get("timestamp")))
    return merged


def _row_text(row: dict) -> str:
    try:
        return json.loads(row.get("data") or "{}").get("msg_content") or ""
    except ValueError:
        return ""


def _is_injected(text: str) -> bool:
    """True for text the host put in the conversation, not a person."""
    stripped = text.lstrip()
    return stripped.startswith(_INJECTED_TAGS) or stripped.startswith("Background task ")


def _tool_call(block: dict, result: Optional[dict]) -> dict:
    arguments = block.get("arguments")
    return {
        "tool_name": block.get("name") or "unknown",
        "tool_call_id": block.get("id"),
        "tool_call_status": _STATUS_BY_RESULT[bool(result and result.get("isError"))] if result else 0,
        "tool_call_args": arguments if isinstance(arguments, str) else json.dumps(arguments or {}),
        "tool_call_result_data": _result_text(result) if result else "",
    }


def _result_text(result: dict) -> str:
    text = _content_text(result.get("content"))
    details = result.get("details") or {}
    if not text:
        text = (details.get("processOutput") or {}).get("stdout") or ""
    if not text and result.get("isError"):
        text = (details.get("reason") or details.get("error")
                or str(details.get("is_error") or "") or "Tool execution reported an error")
    return text


def _content_text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(str(b.get("text") or "") for b in content if isinstance(b, dict))
    return ""


def _add_usage(total: dict, usage: dict) -> None:
    total["input_tokens"] += as_int(usage.get("input"))
    total["output_tokens"] += as_int(usage.get("output"))
    total["cache_read_tokens"] += as_int((usage.get("cacheRead")))
    total["cache_write_tokens"] += as_int(usage.get("cacheWrite"))
    total["cost_usd"] += float(((usage.get("cost") or {}).get("total")) or 0.0)


def _usage_rows(usage: dict) -> List[dict]:
    if not usage["input_tokens"] and not usage["output_tokens"]:
        return []
    return [{
        "input_tokens": usage["input_tokens"], "output_tokens": usage["output_tokens"],
        "reasoning_tokens": 0, "cache_read_tokens": usage["cache_read_tokens"],
        "cache_write_tokens": usage["cache_write_tokens"], "cost_usd": usage["cost_usd"], "ts": None,
    }]


# --- session row ---

def _session_row(session_id: str, root: Path, row: Optional[dict], history_dir,
                 messages: List[dict], model: Optional[str]) -> dict:
    row = row or {}
    stamps = [as_int(m.get("timestamp")) for m in messages if m.get("timestamp") is not None]
    created = row.get("created_at_ms")
    updated = row.get("updated_at_ms")
    if created is None:
        created = min(stamps) if stamps else None
    if updated is None:
        updated = max(stamps) if stamps else created
    return {
        "session_id": session_id,
        "agent_name": row.get("agent_name"),
        "title": row.get("title"),
        "status": row.get("status"),
        "created_at": created,
        "updated_at": updated,
        "workspace_dir": row.get("workspace_dir"),
        "framework_type": row.get("runtime") or "pi-agent",
        "framework_session_id": None,
        "session_data_dir": row.get("history_relative_dir")
        or (str(history_dir.relative_to(root)) if history_dir is not None else None),
        "effective_model": model,
        "effective_model_variant": None,
    }


def _folder_time_ms(path: Path) -> Optional[int]:
    """Creation time read from the folder path ``.../YYYY/MM/DD/HH-MM-SS-mmm-...``."""
    try:
        year, month, day = (int(part) for part in path.parts[-4:-1])
        hour, minute, second, millis = (int(part) for part in path.name.split("-")[:4])
        local = datetime(year, month, day, hour, minute, second, millis * 1000)
        return int(local.timestamp() * 1000)
    except (ValueError, OSError, OverflowError):
        return None
