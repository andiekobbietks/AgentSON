"""
AgentSON Reader: opencode
Reads session data from opencode's SQLite database.

One database file holds two storage layouts, and each session lives in one:

  v1 (before 2026-11)   session + message + part
                        role is JSON in message.data; text, reasoning and
                        tool calls are rows in part.
  v2 (current)          session_v2 + session_message
                        role is the `type` column; reasoning, text and tool
                        blocks are JSON in data.content.

Measured 2026-12-05 on a live database: 177 sessions in v1, 402 in v2, 160
in both. A reader that knows only v1 therefore cannot see 242 sessions. This
reader detects which tables exist, reads either, prefers v2 when both hold
the session, and warns when it meets a `session_vN` table it does not know.
"""

import json
import sqlite3
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any, Tuple

from ._layout import (
    as_int,
    connect_read_only,
    table_names,
    unknown_layout_tables,
    warn_unknown_layout,
)

# Tool statuses as v2 stores them, mapped onto the v1.2 `action.status` enum.
# A status that is absent or not listed here is omitted from the entry: the
# schema says to omit a value the source did not record, not to invent one.
_V2_STATUS = {
    "completed": "success",
    "error": "error",
    "partial": "partial",
    "pending": "pending",
    "running": "running",
}


class OpencodeReader:
    """Reads agent sessions from opencode's SQLite database."""

    SUPPORTED_LAYOUT = 2
    LAYOUT_FAMILIES = ("session", "session_message", "session_part", "message", "part")
    READER = "readers/opencode.py"

    def __init__(self, db_path: str):
        self.db_path = db_path
        self.conn = None

    def connect(self):
        """Connect to the SQLite database without writing to it."""
        self.conn = connect_read_only(self.db_path)
        self.conn.row_factory = sqlite3.Row

    def disconnect(self):
        """Close the SQLite database connection."""
        if self.conn:
            self.conn.close()

    # --- layout detection ---

    def _known_tables(self) -> set:
        tables = table_names(self.conn)
        warn_unknown_layout(
            self.db_path,
            unknown_layout_tables(tables, self.SUPPORTED_LAYOUT, self.LAYOUT_FAMILIES),
            self.READER,
        )
        return tables

    def list_sessions(self, limit: int = 50) -> List[Dict]:
        """List sessions from every supported layout, newest first.

        A session present in both layouts is listed once, from v2, because
        v2 is the layout OpenCode still writes to.
        """
        tables = self._known_tables()
        sessions: Dict[str, Dict] = {}
        for layout, table in (("v1", "session"), ("v2", "session_v2")):
            if table not in tables:
                continue
            cursor = self.conn.cursor()
            cursor.execute(f"""
                SELECT id, title, time_created, time_updated, model, agent,
                       tokens_input, tokens_output, cost
                FROM {table}
            """)
            for row in cursor.fetchall():
                sessions[row["id"]] = {
                    "id": row["id"],
                    "title": row["title"],
                    "created": row["time_created"],
                    "updated": row["time_updated"],
                    "model": row["model"],
                    "agent": row["agent"],
                    "tokens_input": row["tokens_input"],
                    "tokens_output": row["tokens_output"],
                    "cost": row["cost"],
                    "layout": layout,
                }
        ordered = sorted(sessions.values(), key=lambda s: as_int(s["updated"]), reverse=True)
        return ordered if limit is None else ordered[:limit]

    def read_session(self, session_id: str) -> Dict:
        """Read a full session from whichever layout holds it."""
        tables = self._known_tables()

        v2_session = self._fetch_session("session_v2", session_id) if "session_v2" in tables else None
        v1_session = self._fetch_session("session", session_id) if "session" in tables else None
        v2_messages = self._count("session_message", session_id, tables)
        v1_messages = self._count("message", session_id, tables)

        if v2_messages or (v2_session is not None and not v1_messages):
            return self._read_v2(session_id, v2_session)
        if v1_session is not None:
            return self._read_v1(session_id, v1_session)

        searched = sorted(t for t in tables if t in ("session", "session_v2"))
        raise ValueError(
            f"Session {session_id} not found. Searched tables: {', '.join(searched) or 'none'}"
        )

    def _fetch_session(self, table: str, session_id: str):
        cursor = self.conn.cursor()
        cursor.execute(f"SELECT * FROM {table} WHERE id = ?", (session_id,))
        return cursor.fetchone()

    def _count(self, table: str, session_id: str, tables) -> int:
        if table not in tables:
            return 0
        cursor = self.conn.cursor()
        cursor.execute(f"SELECT COUNT(*) FROM {table} WHERE session_id = ?", (session_id,))
        return cursor.fetchone()[0]

    # --- v1: session + message + part ---

    def _read_v1(self, session_id: str, session) -> Dict:
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT id, time_created, time_updated, data
            FROM message
            WHERE session_id = ?
            ORDER BY time_created
        """, (session_id,))
        messages = cursor.fetchall()

        cursor.execute("""
            SELECT id, message_id, time_created, time_updated, data
            FROM part
            WHERE session_id = ?
            ORDER BY time_created
        """, (session_id,))
        parts = cursor.fetchall()

        entries = self._v1_entries(messages, parts)
        entries.extend(self._todo_entries(self._todos(session_id)))
        entries.sort(key=lambda x: x.get("timestamp") or 0)
        return self._build_document(session, entries, len(messages), len(parts), "v1")

    def _v1_entries(self, messages, parts) -> List[Dict]:
        entries: List[Dict] = []
        for msg in messages:
            try:
                msg_data = json.loads(msg["data"]) if msg["data"] else {}
            except (TypeError, ValueError):
                msg_data = {}

            role = msg_data.get("role", "unknown")

            if role == "user":
                # Extract user query from parts
                user_parts = [p for p in parts if p["message_id"] == msg["id"]]
                for part in user_parts:
                    try:
                        part_data = json.loads(part["data"]) if part["data"] else {}
                    except (TypeError, ValueError):
                        part_data = {}

                    if part_data.get("type") == "text":
                        entries.append({
                            "type": "user-query",
                            "text": part_data.get("text", ""),
                            "timestamp": msg["time_created"]
                        })

            elif role == "assistant":
                # Extract thinking and answer from parts
                assistant_parts = [p for p in parts if p["message_id"] == msg["id"]]
                for part in assistant_parts:
                    try:
                        part_data = json.loads(part["data"]) if part["data"] else {}
                    except (TypeError, ValueError):
                        part_data = {}

                    part_type = part_data.get("type", "")

                    if part_type == "text":
                        entries.append({
                            "type": "answer",
                            "text": part_data.get("text", ""),
                            "timestamp": msg["time_created"]
                        })
                    elif part_type == "reasoning":
                        # Real opencode sessions emit standalone reasoning
                        # parts (verified against a live message/parts
                        # export, not just synthetic fixtures).
                        entries.append({
                            "type": "thought",
                            "text": part_data.get("text", ""),
                            "timestamp": (part_data.get("time") or {}).get("start", msg["time_created"])
                        })
                    elif part_type == "tool":
                        # Current opencode schema: tool name at top level,
                        # input/output/status nested under "state".
                        state = part_data.get("state", {}) or {}
                        status_raw = state.get("status", "")
                        raw_output = str(state.get("output", ""))
                        entries.append({
                            "type": "action",
                            "tool": part_data.get("tool", "unknown"),
                            "code": json.dumps(state.get("input", {})),
                            "output": self._resolve_truncated_output(raw_output),
                            "status": "success" if status_raw == "completed" else (status_raw or "unknown"),
                            "timestamp": (state.get("time") or {}).get("start", msg["time_created"])
                        })
                    elif part_type == "tool-invocation":
                        # Older opencode schema shape, kept as a fallback
                        # for exports predating the "tool" part type.
                        entries.append({
                            "type": "action",
                            "tool": part_data.get("toolName", "unknown"),
                            "code": json.dumps(part_data.get("args", {})),
                            "output": str(part_data.get("result", "")),
                            "status": "success" if not part_data.get("error") else "error",
                            "timestamp": msg["time_created"]
                        })
        return entries

    # --- v2: session_v2 + session_message ---

    def _read_v2(self, session_id: str, session) -> Dict:
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM session_message WHERE session_id = ?", (session_id,))
        rows = sorted(
            cursor.fetchall(),
            key=lambda r: (as_int(r["seq"]) if "seq" in r.keys() else 0, as_int(r["time_created"])),
        )

        entries, blocks, unmapped = self._v2_entries(rows)
        entries.extend(self._todo_entries(self._todos(session_id)))
        entries.sort(key=lambda x: x.get("timestamp") or 0)

        if session is None:
            # Message rows without a session row: still the session's history.
            stamps = [as_int(r["time_created"]) for r in rows]
            session = {
                "id": session_id, "title": None, "model": None, "directory": None,
                "time_created": min(stamps) if stamps else None,
                "time_updated": max(stamps) if stamps else None,
                "tokens_input": 0, "tokens_output": 0, "cost": 0,
            }
        return self._build_document(session, entries, len(rows), blocks, "v2", unmapped)

    def _v2_entries(self, rows) -> Tuple[List[Dict], int, Dict[str, int]]:
        entries: List[Dict] = []
        blocks = 0
        unmapped: Dict[str, int] = {}

        for row in rows:
            try:
                data = json.loads(row["data"]) if row["data"] else {}
            except (TypeError, ValueError):
                data = {}
            ts = row["time_created"] if row["time_created"] is not None else (data.get("time") or {}).get("created")
            role = row["type"]

            if role == "user":
                text = data.get("text") or ""
                if text:
                    entries.append({"type": "user-query", "text": text, "timestamp": ts})

            elif role == "assistant":
                for block in data.get("content") or []:
                    if not isinstance(block, dict):
                        continue
                    blocks += 1
                    block_type = block.get("type")
                    block_ts = (block.get("time") or {}).get("created") or ts

                    if block_type == "reasoning":
                        entries.append({"type": "thought", "text": block.get("text") or "", "timestamp": block_ts})
                    elif block_type == "text":
                        entries.append({"type": "answer", "text": block.get("text") or "", "timestamp": ts})
                    elif block_type == "tool":
                        state = block.get("state") or {}
                        entry = {
                            "type": "action",
                            "tool": block.get("name") or "unknown",
                            "code": json.dumps(state.get("input", {})),
                            "output": self._resolve_truncated_output(self._v2_tool_output(state)),
                        }
                        status = _V2_STATUS.get(state.get("status") or "")
                        if status:
                            entry["status"] = status
                        if block_ts is not None:
                            entry["timestamp"] = block_ts
                        entries.append(entry)
                    else:
                        unmapped[f"block:{block_type}"] = unmapped.get(f"block:{block_type}", 0) + 1

            elif role in ("synthetic", "system"):
                # Text OpenCode itself put into the conversation. It was not
                # typed by the user, so it must not be recorded as a query.
                text = data.get("text") or ""
                if text:
                    entries.append({"type": "observation", "source": "system", "text": text, "timestamp": ts})

            elif role == "compaction":
                summary = data.get("summary")
                text = summary if summary else (
                    f"context compaction {data.get('status') or ''} "
                    f"({data.get('reason') or 'reason not recorded'})"
                )
                entries.append({"type": "system-event", "source": "other", "text": text, "timestamp": ts})

            elif role == "idle":
                text = f"turn ended: {data.get('outcome') or 'outcome not recorded'}"
                if data.get("error"):
                    text += f" ({data['error']})"
                entries.append({"type": "system-event", "source": "other", "text": text, "timestamp": ts})

            elif isinstance(role, str) and role.endswith("-switched"):
                entries.append({
                    "type": "system-event",
                    "source": "other",
                    "text": f"{role.replace('-', ' ')}: {json.dumps({k: v for k, v in data.items() if k != 'time'}, ensure_ascii=False)}",
                    "timestamp": ts,
                })

            else:
                key = f"message:{role}"
                unmapped[key] = unmapped.get(key, 0) + 1

        return entries, blocks, unmapped

    @staticmethod
    def _v2_tool_output(state: Dict) -> str:
        """The text a v2 tool call returned.

        v2 keeps the result in `state.content` as a list of blocks rather
        than the single string v1 used. A failed call may carry only
        `state.error`, which is then the most useful text there is.
        """
        content = state.get("content")
        texts = []
        if isinstance(content, list):
            texts = [str(b.get("text")) for b in content if isinstance(b, dict) and b.get("text")]
        elif isinstance(content, str) and content:
            texts = [content]
        if not texts:
            error = state.get("error")
            if isinstance(error, dict):
                texts = [str(error.get("message") or "")]
            elif error:
                texts = [str(error)]
        return "\n".join(t for t in texts if t)

    # --- shared ---

    def _todos(self, session_id: str):
        if "todo" not in table_names(self.conn):
            return []
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT content, status, priority, position
            FROM todo
            WHERE session_id = ?
            ORDER BY position
        """, (session_id,))
        return cursor.fetchall()

    @staticmethod
    def _todo_entries(todos) -> List[Dict]:
        entries: List[Dict] = []
        for todo in todos:
            # A todo update has no moment of its own - it is a property of
            # the session, not of an instant. So there is no timestamp, and
            # the key is OMITTED rather than set to null: an absent field
            # and a field holding null are different facts, and the format
            # says to canonicalise the structure. See ADR-022.
            entries.append({
                "type": "side-effect",
                "action": "todo_update",
                "text": todo["content"],
                "status": todo["status"],
            })
        return entries

    def _build_document(
        self, session, entries: List[Dict], messages: int, parts: int,
        layout: str, unmapped: Optional[Dict[str, int]] = None,
    ) -> Dict:
        """Wrap entries in the AgentSON document. Shared by both layouts."""
        # Parse model info
        try:
            model_info = json.loads(session["model"]) if session["model"] else {}
        except (TypeError, ValueError):
            model_info = {"id": "unknown"}

        # Compute heartbeat: max(entry.timestamp) — the last known activity
        heartbeats = [e["timestamp"] for e in entries if e.get("timestamp")]
        last_heartbeat = max(heartbeats) if heartbeats else session["time_updated"]

        metadata = {
            "total_tokens": (session["tokens_input"] or 0) + (session["tokens_output"] or 0),
            "cost": session["cost"] or 0.0,
            "messages": messages,
            "parts": parts,
            "layout": layout,
            "exported_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        }
        if unmapped:
            # What the source holds and this reader could not name. Counted,
            # so a new shape is visible in the export instead of absent.
            metadata["unmapped"] = unmapped

        return {
            "$schema": "https://agentson.dev/schema/v1.2.json",
            "id": session["id"],
            "tool": {
                "name": "opencode",
                "version": "0.0.13",
                "session_id": session["id"]
            },
            "agent": {
                "name": model_info.get("id", "unknown"),
                "provider": model_info.get("providerID", "opencode"),
                "variant": model_info.get("variant", "high")
            },
            "started_at": self._timestamp_to_iso(session["time_created"]),
            "ended_at": self._timestamp_to_iso(session["time_updated"]),
            "heartbeat": self._timestamp_to_iso(last_heartbeat),
            "context": {
                "working_directory": session["directory"] if session["directory"] else "",
                "platform": "win32",
                "shell": "powershell"
            },
            "entries": entries,
            "metadata": metadata
        }

    @staticmethod
    def _resolve_truncated_output(text) -> str:
        """Inline the full content of a tool output that opencode truncated.

        opencode truncates large tool output inline with the marker
        "...output truncated...\\n\\nFull output saved to: <path>". This chases
        that reference and returns the side file's real content when it is
        still on disk, falling back to the truncated preview if the side file
        has been moved or cleaned up.

        Without this, any session containing a current-schema ``tool`` part
        raises AttributeError at the call site, because the output field was
        never resolved. The logic here is the same as
        ``MiniMaxReader._resolve_truncated_output`` -- both run on top of the
        same execution layer -- and the two must stay in step.
        """
        text = str(text or "")
        marker = "Full output saved to: "
        if "...output truncated..." not in text or marker not in text:
            return text
        try:
            path_start = text.index(marker) + len(marker)
            path_end = text.index("\n", path_start)
            side_path = text[path_start:path_end].strip()
        except ValueError:
            return text
        try:
            with open(side_path, "r", encoding="utf-8", errors="replace") as f:
                return f.read()
        except OSError:
            return text

    def _timestamp_to_iso(self, timestamp: Optional[int]) -> Optional[str]:
        """Convert millisecond timestamp to ISO 8601 string."""
        if timestamp is None:
            return None
        try:
            dt = datetime.utcfromtimestamp(timestamp / 1000)
            return dt.isoformat() + "Z"
        except (TypeError, ValueError, OSError, OverflowError):
            return None


def read(db_path: str, session_id: str) -> Dict:
    """Convenience function to read an opencode session."""
    reader = OpencodeReader(db_path)
    reader.connect()
    try:
        return reader.read_session(session_id)
    finally:
        reader.disconnect()


def list_sessions(db_path: str, limit: int = 50) -> List[Dict]:
    """Convenience function to list opencode sessions."""
    reader = OpencodeReader(db_path)
    reader.connect()
    try:
        return reader.list_sessions(limit)
    finally:
        reader.disconnect()
