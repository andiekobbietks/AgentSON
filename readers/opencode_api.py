"""Snapshot reader for OpenCode's documented HTTP API.

Separate from readers.opencode (the local SQLite reader). This module reads
persisted session/message state through the public HTTP API; it does not claim
complete live-event capture or replay of a disconnected event stream.
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


class OpenCodeAPIError(RuntimeError):
    """Raised when the OpenCode HTTP API cannot provide a usable response."""


class OpenCodeAPIReader:
    """Read OpenCode sessions through its documented HTTP API."""

    SCHEMA_VERSION = "1.2"
    ADAPTER_VERSION = "0.1.0"

    def __init__(
        self,
        base_url: str = "http://127.0.0.1:4096",
        password: Optional[str] = None,
        username: str = "opencode",
        timeout: float = 10.0,
        max_response_bytes: int = 10 * 1024 * 1024,
    ) -> None:
        parsed = urllib.parse.urlsplit(base_url)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            raise ValueError("base_url must be an absolute HTTP(S) URL")
        if max_response_bytes < 1:
            raise ValueError("max_response_bytes must be positive")
        self.base_url = base_url.rstrip("/")
        self.password = password if password is not None else os.getenv(
            "OPENCODE_SERVER_PASSWORD"
        )
        self.username = username
        self.timeout = timeout
        self.max_response_bytes = max_response_bytes
        self.response_digests: Dict[str, str] = {}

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
                payload = response.read(self.max_response_bytes + 1)
        except urllib.error.HTTPError as exc:
            raise OpenCodeAPIError(
                "OpenCode API returned HTTP %s for %s" % (exc.code, path)
            ) from exc
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            raise OpenCodeAPIError(
                "Could not reach OpenCode API at %s: %s" % (url, exc)
            ) from exc

        if len(payload) > self.max_response_bytes:
            raise OpenCodeAPIError(
                "OpenCode API response exceeded the configured size limit"
            )
        self.response_digests[path] = hashlib.sha256(payload).hexdigest()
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
            key=lambda item: self._time_value(item.get("time"), "updated") or 0,
            reverse=True,
        )
        return sessions[:limit]

    def read_session(self, session_id: str) -> Dict[str, Any]:
        """Read a persisted session snapshot via GET /session/{id}/message."""
        if not session_id or "/" in session_id or "\\" in session_id:
            raise ValueError("session_id must be a non-empty opaque identifier")
        if not re.fullmatch(r"[a-zA-Z0-9_-]+", session_id):
            raise ValueError("session_id cannot be represented by the AgentSON v1.2 id field")

        encoded_id = urllib.parse.quote(session_id, safe="")
        session_payload = self._request_json("/session")
        sessions = self._unwrap_list(session_payload, ("data", "sessions"))
        session = next(
            (item for item in sessions if item.get("id") == session_id), None
        )
        if session is None:
            raise ValueError("Session %s not found" % session_id)

        message_path = "/session/%s/message" % encoded_id
        message_payload = self._request_json(message_path)
        messages = self._unwrap_list(message_payload, ("data", "messages"))
        entries: List[Dict[str, Any]] = []
        source_id_map: Dict[str, Dict[str, str]] = {}
        source_message_count = 0
        source_part_count = 0

        created = self._time_value(session.get("time"), "created")
        updated = self._time_value(session.get("time"), "updated")
        roster = [
            {"id": "user", "name": "user", "capabilities": ["input"]},
            {"id": "opencode", "name": "OpenCode", "capabilities": ["tool-use"]},
        ]
        entries.append({
            "type": "stream-meta",
            "stream_id": session_id,
            "mode": "single",
            "agents": roster,
            **({"timestamp": created} if created is not None else {}),
            "provenance": {
                "confidence": "confirmed",
                "source": "system",
                **({"timestamp_ms": created} if created is not None else {}),
            },
        })

        model: Dict[str, Any] = {}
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
            candidate = info.get("model")
            if not model and isinstance(candidate, dict):
                model = candidate

            for part in parts:
                if not isinstance(part, dict):
                    continue
                part_type = part.get("type")
                agent_id = "user" if role == "user" else "opencode"
                provenance_source = "user" if role == "user" else "export"
                timestamp = self._part_timestamp(
                    part, message_time if part_type != "tool" else None
                )
                common: Dict[str, Any] = {
                    "agent": agent_id,
                    "provenance": {
                        "confidence": "confirmed",
                        "source": provenance_source,
                        **({"timestamp_ms": timestamp} if timestamp is not None else {}),
                    },
                }
                if timestamp is not None:
                    common["timestamp"] = timestamp

                mapped: List[Dict[str, Any]] = []
                if role == "user" and part_type == "text":
                    mapped.append({
                        "type": "user-query",
                        "text": str(part.get("text", "")),
                        **common,
                        "_transparency": {
                            "ai_generated": False,
                            "detectable": False,
                        },
                    })
                elif role == "assistant" and part_type == "text":
                    mapped.append({
                        "type": "answer",
                        "text": str(part.get("text", "")),
                        **common,
                        "_transparency": {
                            "ai_generated": True,
                            "marking_scheme": "agentson-v1.2",
                            "detectable": True,
                        },
                    })
                elif role == "assistant" and part_type == "reasoning":
                    mapped.append({
                        "type": "thought",
                        "text": str(part.get("text", "")),
                        **common,
                        "_transparency": {
                            "ai_generated": True,
                            "marking_scheme": "agentson-v1.2",
                            "detectable": True,
                        },
                    })
                elif role == "assistant" and part_type == "tool":
                    state = part.get("state") if isinstance(part.get("state"), dict) else {}
                    call_id = part.get("callID") or part.get("id")
                    correlation = {"correlation_id": str(call_id)} if call_id else {}
                    tool_entry: Dict[str, Any] = {
                        "type": "action",
                        "tool": str(part.get("tool") or "unknown"),
                        "args": state.get("input", {}) if isinstance(state.get("input", {}), dict) else {},
                        **common,
                        **correlation,
                    }
                    if call_id:
                        tool_entry["tool_call_id"] = str(call_id)
                    status = self._map_tool_status(state.get("status"))
                    if status:
                        tool_entry["status"] = status
                    mapped.append(tool_entry)

                    if "output" in state:
                        end_time = self._tool_end_timestamp(part)
                        observation: Dict[str, Any] = {
                            "type": "observation",
                            "agent": "opencode",
                            "source": "tool",
                            "text": str(state.get("output") or ""),
                            "provenance": {
                                "confidence": "confirmed",
                                "source": "export",
                                **({"timestamp_ms": end_time} if end_time is not None else {}),
                            },
                            **correlation,
                        }
                        if end_time is not None:
                            observation["timestamp"] = end_time
                        mapped.append(observation)

                for entry in mapped:
                    entries.append(entry)
                    source_ids: Dict[str, str] = {}
                    if message_id:
                        source_ids["message_id"] = str(message_id)
                    if part.get("id"):
                        source_ids["part_id"] = str(part["id"])
                    if source_ids:
                        source_id_map[str(len(entries) - 1)] = source_ids

        heartbeat = max(
            (
                entry["timestamp"]
                for entry in entries
                if isinstance(entry.get("timestamp"), int)
                and not isinstance(entry.get("timestamp"), bool)
            ),
            default=updated,
        )
        by_type: Dict[str, int] = {}
        by_confidence: Dict[str, int] = {}
        for entry in entries:
            entry_type = entry.get("type", "unknown")
            by_type[entry_type] = by_type.get(entry_type, 0) + 1
            confidence = (entry.get("provenance") or {}).get("confidence", "unknown")
            by_confidence[confidence] = by_confidence.get(confidence, 0) + 1

        result: Dict[str, Any] = {
            "$schema": "https://agentson.dev/schema/v1.2.json",
            "version": self.SCHEMA_VERSION,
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
                    "source_platform": "opencode",
                    "source_interface": "http-api",
                    "source_interface_version": "unknown",
                    "source_endpoint": message_path,
                    "capture_mode": "snapshot",
                    "observation_state": "observed",
                    "completeness": "snapshot_only",
                    "event_stream_consumed": False,
                    "status_mapping": "OpenCode tool state.status normalized to AgentSON action.status",
                    "adapter_name": "agentson.readers.opencode_api",
                    "adapter_version": self.ADAPTER_VERSION,
                    "response_sha256": dict(self.response_digests),
                },
                "source_id_map": source_id_map,
                "source_message_count": source_message_count,
                "source_part_count": source_part_count,
            },
            "digest": {
                "total_entries": len(entries),
                "by_type": by_type,
                "by_confidence": by_confidence,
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
        title = session.get("title")
        if title:
            result["task"] = title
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
    def _tool_end_timestamp(part: Dict[str, Any]) -> Optional[int]:
        state = part.get("state") if isinstance(part.get("state"), dict) else {}
        state_time = state.get("time") if isinstance(state.get("time"), dict) else {}
        value = state_time.get("end")
        return value if isinstance(value, int) and not isinstance(value, bool) else None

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
