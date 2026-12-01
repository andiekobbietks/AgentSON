"""Snapshot reader for OpenCode's documented HTTP API.

This reader is deliberately separate from readers.opencode, which reads the
local SQLite database. It uses only the public HTTP endpoints and makes no
claim that a snapshot is a complete live event history.
"""

from __future__ import annotations

import base64
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


class OpenCodeAPIError(RuntimeError):
    """Raised when the OpenCode HTTP API cannot provide a usable response."""


class OpenCodeAPIReader:
    """Read OpenCode sessions through its documented HTTP API."""

    def __init__(
        self,
        base_url: str = "http://127.0.0.1:4096",
        password: Optional[str] = None,
        username: str = "opencode",
        timeout: float = 10.0,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.password = password if password is not None else os.getenv(
            "OPENCODE_SERVER_PASSWORD"
        )
        self.username = username
        self.timeout = timeout

    def _request_json(self, path: str) -> Any:
        url = self.base_url + path
        headers = {"Accept": "application/json"}
        if self.password:
            token = base64.b64encode(
                (self.username + ":" + self.password).encode("utf-8")
            ).decode("ascii")
            headers["Authorization"] = "Basic " + token

        request = urllib.request.Request(url, headers=headers, method="GET")
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                payload = response.read()
        except urllib.error.HTTPError as exc:
            raise OpenCodeAPIError(
                "OpenCode API returned HTTP %s for %s" % (exc.code, path)
            ) from exc
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            raise OpenCodeAPIError(
                "Could not reach OpenCode API at %s: %s" % (url, exc)
            ) from exc

        try:
            return json.loads(payload.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise OpenCodeAPIError(
                "OpenCode API returned invalid JSON for %s" % path
            ) from exc

    @staticmethod
    def _unwrap_list(payload: Any, keys: tuple = ()) -> List[Dict[str, Any]]:
        if isinstance(payload, list):
            return [item for item in payload if isinstance(item, dict)]
        if isinstance(payload, dict):
            for key in keys:
                value = payload.get(key)
                if isinstance(value, list):
                    return [item for item in value if isinstance(item, dict)]
        raise OpenCodeAPIError("Unexpected OpenCode API response shape")

    def list_sessions(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Return the newest sessions exposed by GET /session."""
        if limit < 1:
            raise ValueError("limit must be at least 1")
        sessions = self._unwrap_list(
            self._request_json("/session"), ("data", "sessions")
        )
        sessions.sort(
            key=lambda item: self._time_value(item.get("time"), "updated"),
            reverse=True,
        )
        return sessions[:limit]

    def read_session(self, session_id: str) -> Dict[str, Any]:
        """Read one persisted session snapshot via GET /session/{id}/message."""
        if not session_id or "/" in session_id or "\\" in session_id:
            raise ValueError("session_id must be a non-empty opaque identifier")

        encoded_id = urllib.parse.quote(session_id, safe="")
        session_payload = self._request_json("/session")
        sessions = self._unwrap_list(session_payload, ("data", "sessions"))
        session = next(
            (item for item in sessions if item.get("id") == session_id), None
        )
        if session is None:
            raise ValueError("Session %s not found" % session_id)

        message_payload = self._request_json(
            "/session/%s/message" % encoded_id
        )
        messages = self._unwrap_list(
            message_payload, ("data", "messages")
        )
        entries: List[Dict[str, Any]] = []
        source_message_count = 0
        source_part_count = 0

        for message in messages:
            info = message.get("info") if isinstance(message.get("info"), dict) else message
            role = info.get("role", "unknown")
            message_id = info.get("id") or message.get("id")
            message_time = self._time_value(info.get("time"), "created")
            parts = message.get("parts", [])
            if not isinstance(parts, list):
                continue
            source_message_count += 1
            source_part_count += len(parts)

            for part in parts:
                if not isinstance(part, dict):
                    continue
                part_type = part.get("type")
                entry: Optional[Dict[str, Any]] = None
                if role == "user" and part_type == "text":
                    entry = {
                        "type": "user-query",
                        "text": str(part.get("text", "")),
                    }
                elif role == "assistant" and part_type == "text":
                    entry = {
                        "type": "answer",
                        "text": str(part.get("text", "")),
                    }
                elif role == "assistant" and part_type == "reasoning":
                    entry = {
                        "type": "thought",
                        "text": str(part.get("text", "")),
                    }
                elif role == "assistant" and part_type == "tool":
                    state = part.get("state") if isinstance(part.get("state"), dict) else {}
                    status = self._map_tool_status(state.get("status"))
                    entry = {
                        "type": "action",
                        "tool": str(part.get("tool") or "unknown"),
                        "code": json.dumps(state.get("input", {}), sort_keys=True),
                    }
                    if "output" in state:
                        entry["output"] = str(state.get("output") or "")
                    if status:
                        entry["status"] = status
                    call_id = part.get("callID") or part.get("id")
                    if call_id:
                        entry["correlation_id"] = str(call_id)

                if entry is None:
                    continue
                timestamp = self._part_timestamp(part, message_time)
                if timestamp is not None:
                    entry["timestamp"] = timestamp
                entry["provenance"] = {
                    "confidence": "confirmed",
                    "source": "export",
                }
                # Retain upstream IDs as source metadata, not as AgentSON IDs.
                source_ids = {}
                if message_id:
                    source_ids["message_id"] = str(message_id)
                if part.get("id"):
                    source_ids["part_id"] = str(part["id"])
                if source_ids:
                    entry["source_ids"] = source_ids
                entries.append(entry)

        model = {}
        for message in messages:
            info = message.get("info") if isinstance(message.get("info"), dict) else {}
            candidate = info.get("model")
            if isinstance(candidate, dict):
                model = candidate
                break

        created = self._time_value(session.get("time"), "created")
        updated = self._time_value(session.get("time"), "updated")
        heartbeat = max(
            (entry["timestamp"] for entry in entries if isinstance(entry.get("timestamp"), int)),
            default=updated,
        )

        result: Dict[str, Any] = {
            "$schema": "https://agentson.dev/schema/v1.json",
            "id": session_id,
            "tool": {
                "name": "opencode",
                "session_id": session_id,
            },
            "agent": {
                "name": model.get("modelID", "unknown"),
                "provider": model.get("providerID", "opencode"),
            },
            "entries": entries,
            "metadata": {
                "capture": {
                    "source_interface": "http-api",
                    "source_endpoint": "/session/{sessionID}/message",
                    "capture_mode": "snapshot",
                    "completeness": "snapshot_only",
                    "adapter": "agentson.readers.opencode_api",
                    "adapter_version": "0.1.0",
                },
                "source_message_count": source_message_count,
                "source_part_count": source_part_count,
            },
        }
        if created is not None:
            result["started_at"] = self._millis_to_iso(created)
        if updated is not None:
            result["ended_at"] = self._millis_to_iso(updated)
        if heartbeat is not None:
            result["heartbeat"] = self._millis_to_iso(heartbeat)
        directory = session.get("directory")
        if directory:
            result["context"] = {"working_directory": directory}
        return result

    @staticmethod
    def _map_tool_status(value: Any) -> Optional[str]:
        mapping = {
            "completed": "success",
            "success": "success",
            "error": "error",
            "failed": "error",
            "running": "running",
            "pending": "pending",
            "partial": "partial",
        }
        return mapping.get(str(value).lower()) if value is not None else None

    @staticmethod
    def _time_value(time_object: Any, key: str) -> Optional[int]:
        if not isinstance(time_object, dict):
            return None
        value = time_object.get(key)
        return value if isinstance(value, int) and not isinstance(value, bool) else None

    @classmethod
    def _part_timestamp(
        cls, part: Dict[str, Any], fallback: Optional[int]
    ) -> Optional[int]:
        state = part.get("state") if isinstance(part.get("state"), dict) else {}
        part_time = part.get("time") if isinstance(part.get("time"), dict) else {}
        state_time = state.get("time") if isinstance(state.get("time"), dict) else {}
        for candidate in (
            state_time.get("start"),
            part_time.get("start"),
            fallback,
        ):
            if isinstance(candidate, int) and not isinstance(candidate, bool):
                return candidate
        return None

    @staticmethod
    def _millis_to_iso(value: int) -> str:
        return datetime.fromtimestamp(
            value / 1000, tz=timezone.utc
        ).isoformat().replace("+00:00", "Z")


def read_api_session(
    session_id: str,
    base_url: str = "http://127.0.0.1:4096",
    password: Optional[str] = None,
    timeout: float = 10.0,
) -> Dict[str, Any]:
    """Convenience function for one OpenCode HTTP API snapshot."""
    return OpenCodeAPIReader(
        base_url=base_url, password=password, timeout=timeout
    ).read_session(session_id)
