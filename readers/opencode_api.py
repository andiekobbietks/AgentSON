"""OpenCode v2 experimental session-route HTTP API snapshot reader.

This complements readers.opencode (the local SQLite reader) and
consumers.opencode (the receiving-harness archive-capsule consumer).
It reads persisted session/message snapshots through documented /api routes.
It does not consume the live /api/event stream.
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
    """Read OpenCode v2 sessions through its documented experimental session routes."""

    SCHEMA_VERSION = "1.2"
    ADAPTER_VERSION = "0.1.0"
    API_PREFIX = "/api"

    def __init__(
        self,
        base_url: str = "http://127.0.0.1:4096",
        password: Optional[str] = None,
        username: str = "opencode",
        timeout: float = 10.0,
        max_response_bytes: int = 10 * 1024 * 1024,
        max_pages: int = 100,
        allow_remote: bool = False,
        include_working_directory: bool = False,
        include_attachment_metadata: bool = False,
    ) -> None:
        parsed = urllib.parse.urlsplit(base_url)
        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            raise ValueError("base_url must be an absolute HTTP(S) URL")
        if parsed.username or parsed.password or parsed.query or parsed.fragment:
            raise ValueError("base_url cannot contain credentials, query or fragment")
        if parsed.hostname not in {"127.0.0.1", "::1", "localhost"}:
            if not allow_remote:
                raise ValueError("remote OpenCode endpoints require allow_remote=True")
            if parsed.scheme != "https":
                raise ValueError("remote OpenCode endpoints must use HTTPS")
        if max_response_bytes < 1 or max_pages < 1 or timeout <= 0:
            raise ValueError("response limit, page limit and timeout must be positive")

        self.base_url = base_url.rstrip("/")
        self.password = password if password is not None else os.getenv("OPENCODE_PASSWORD")
        self.username = username
        self.timeout = timeout
        self.max_response_bytes = max_response_bytes
        self.max_pages = max_pages
        self.include_working_directory = include_working_directory
        self.include_attachment_metadata = include_attachment_metadata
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
    def _unwrap_list(payload: Any, key: str = "data") -> List[Dict[str, Any]]:
        if isinstance(payload, list):
            return [item for item in payload if isinstance(item, dict)]
        if isinstance(payload, dict) and isinstance(payload.get(key), list):
            return [item for item in payload[key] if isinstance(item, dict)]
        raise OpenCodeAPIError("Unexpected OpenCode v2 list response shape")

    @staticmethod
    def _unwrap_object(payload: Any) -> Dict[str, Any]:
        if isinstance(payload, dict) and isinstance(payload.get("data"), dict):
            return payload["data"]
        if isinstance(payload, dict):
            return payload
        raise OpenCodeAPIError("Unexpected OpenCode v2 object response shape")

    def server_info(self) -> Dict[str, Any]:
        """Return the server identity from GET /api/info."""
        return self._unwrap_object(self._request_json(self.API_PREFIX + "/info"))

    def list_sessions(self, limit: int = 50) -> List[Dict[str, Any]]:
        """List sessions using the API's explicit newest-first ordering."""
        if limit < 1:
            raise ValueError("limit must be at least 1")
        query = urllib.parse.urlencode({"limit": str(limit), "order": "desc"})
        payload = self._request_json(self.API_PREFIX + "/session?" + query)
        return self._unwrap_list(payload)[:limit]

    def _read_all_messages(self, session_id: str) -> List[Dict[str, Any]]:
        messages: List[Dict[str, Any]] = []
        seen_cursors = set()
        query = urllib.parse.urlencode({"limit": "100", "order": "asc"})
        path = "%s/session/%s/message?%s" % (
            self.API_PREFIX,
            urllib.parse.quote(session_id, safe=""),
            query,
        )

        for page_number in range(self.max_pages):
            payload = self._request_json(path)
            messages.extend(self._unwrap_list(payload))
            cursor_info = payload.get("cursor", {}) if isinstance(payload, dict) else {}
            next_cursor = cursor_info.get("next") if isinstance(cursor_info, dict) else None
            if not next_cursor:
                return messages
            if not isinstance(next_cursor, str) or next_cursor in seen_cursors:
                raise OpenCodeAPIError("OpenCode message pagination returned a repeated or invalid cursor")
            seen_cursors.add(next_cursor)
            path = "%s/session/%s/message?%s" % (
                self.API_PREFIX,
                urllib.parse.quote(session_id, safe=""),
                urllib.parse.urlencode({"cursor": next_cursor}),
            )

        raise OpenCodeAPIError(
            "OpenCode message pagination exceeded max_pages; increase the configured limit"
        )

    def _read_inbox(self, session_id: str) -> List[Dict[str, Any]]:
        """Read pending, not-yet-delivered inbox items for a session."""
        path = "%s/session/%s/inbox" % (
            self.API_PREFIX, urllib.parse.quote(session_id, safe="")
        )
        return self._unwrap_list(self._request_json(path))

    def _normalise_inbox_item(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """Preserve pending inbox state without mislabelling it as executed history."""
        payload = item.get("payload") if isinstance(item.get("payload"), dict) else {}
        item_type = str(item.get("type", "unknown"))
        result: Dict[str, Any] = {
            "id": str(item.get("id", "")),
            "type": item_type,
            "delivery": str(item.get("delivery", "unknown")),
            "payload_retained": False,
        }
        timestamp = self._time_value(item.get("time"), "created")
        if timestamp is not None:
            result["timestamp_ms"] = timestamp

        if item_type in {"user", "synthetic"}:
            result["text"] = str(payload.get("text", ""))
            result["payload_retained"] = True
        if item_type == "synthetic" and payload.get("description") is not None:
            result["description"] = str(payload["description"])
        if item_type == "user":
            files = payload.get("files", [])
            result["file_count"] = len(files) if isinstance(files, list) else 0
            if self.include_attachment_metadata:
                result["file_descriptors"] = self._file_descriptors(files)
                result["agents"] = [
                    str(value.get("name")) for value in payload.get("agents", [])
                    if isinstance(value, dict) and value.get("name")
                ] if isinstance(payload.get("agents"), list) else []
                result["skills"] = [
                    str(value.get("name")) for value in payload.get("skills", [])
                    if isinstance(value, dict) and value.get("name")
                ] if isinstance(payload.get("skills"), list) else []
        if item_type == "move":
            result["project_id"] = str(payload.get("projectID", ""))
            if self.include_working_directory:
                result["subpath"] = str(payload.get("subpath", ""))
                location = payload.get("location")
                if isinstance(location, dict) and location.get("directory"):
                    result["location_directory"] = str(location["directory"])
        return result

    @staticmethod
    def _file_descriptors(files: Any) -> List[Dict[str, Any]]:
        descriptors: List[Dict[str, Any]] = []
        for file_item in files if isinstance(files, list) else []:
            if not isinstance(file_item, dict):
                continue
            descriptor = {
                "mime": str(file_item.get("mime", "unknown")),
                "content_retained": False,
            }
            for key in ("name", "description"):
                if file_item.get(key) is not None:
                    descriptor[key] = str(file_item[key])
            source = file_item.get("source")
            if isinstance(source, dict) and source.get("type"):
                descriptor["source_type"] = str(source["type"])
            descriptors.append(descriptor)
        return descriptors

    def read_session(self, session_id: str) -> Dict[str, Any]:
        """Read one persisted session and every message page available to the API."""
        capture_started_at = self._now_iso()
        if not session_id or not re.fullmatch(r"[a-zA-Z0-9_-]+", session_id):
            raise ValueError("session_id cannot be represented by the AgentSON v1.2 id field")

        server = self.server_info()
        encoded_id = urllib.parse.quote(session_id, safe="")
        session_path = "%s/session/%s" % (self.API_PREFIX, encoded_id)
        session = self._unwrap_object(self._request_json(session_path))
        if session.get("id") != session_id:
            raise OpenCodeAPIError("OpenCode API returned a different session identifier")

        messages = self._read_all_messages(session_id)
        inbox_items = self._read_inbox(session_id)
        pending_inbox = [
            self._normalise_inbox_item(item) for item in inbox_items
        ]
        entries: List[Dict[str, Any]] = []
        source_id_map: Dict[str, Dict[str, str]] = {}
        source_message_metadata: Dict[str, Dict[str, Any]] = {}
        unmapped_types: Dict[str, int] = {}
        content_count = 0
        model: Dict[str, Any] = session.get("model") or {}

        def append_entry(entry: Dict[str, Any], message_id: Optional[str], part_id: Optional[str] = None) -> None:
            entries.append(entry)
            ids: Dict[str, str] = {}
            if message_id:
                ids["message_id"] = str(message_id)
            if part_id:
                ids["part_id"] = str(part_id)
            if ids:
                source_id_map[str(len(entries) - 1)] = ids

        for message in messages:
            message_type = message.get("type", "unknown")
            message_id = message.get("id")
            message_time = self._time_value(message.get("time"), "created")
            agent_id = str(message.get("agent") or "opencode")
            provenance_source = "export"

            if message_type == "user":
                text_value = str(message.get("text", ""))
                append_entry({
                    "type": "user-query",
                    "agent": "user",
                    "text": text_value,
                    **({"timestamp": message_time} if message_time is not None else {}),
                    "provenance": self._provenance("user", message_time),
                    "_transparency": {"ai_generated": False, "detectable": False},
                }, message_id)
                files = message.get("files", [])
                agents = message.get("agents", [])
                skills = message.get("skills", [])
                if message_id and (files or agents or skills):
                    file_items = files if isinstance(files, list) else []
                    source_meta: Dict[str, Any] = {
                        "file_count": len(file_items),
                        "attachment_content_retained": False,
                    }
                    if self.include_attachment_metadata:
                        source_meta["file_descriptors"] = self._file_descriptors(file_items)
                        source_meta["agents"] = [
                            str(item.get("name")) for item in agents
                            if isinstance(item, dict) and item.get("name")
                        ] if isinstance(agents, list) else []
                        source_meta["skills"] = [
                            str(item.get("name")) for item in skills
                            if isinstance(item, dict) and item.get("name")
                        ] if isinstance(skills, list) else []
                    source_message_metadata[str(message_id)] = source_meta
                content_count += 1
                continue

            if message_type == "assistant":
                message_model = message.get("model")
                if isinstance(message_model, dict):
                    model = message_model
                message_error = message.get("error")
                if isinstance(message_error, dict) and message_error.get("message"):
                    append_entry({
                        "type": "observation",
                        "agent": agent_id,
                        "source": "system",
                        "text": str(message_error["message"]),
                        **({"timestamp": message_time} if message_time is not None else {}),
                        "provenance": self._provenance("export", message_time),
                    }, message_id)
                raw_content = message.get("content", [])
                if isinstance(raw_content, dict):
                    content_items = [raw_content]
                elif isinstance(raw_content, list):
                    content_items = raw_content
                else:
                    content_items = []
                content_count += len(content_items)

                for part in content_items:
                    if not isinstance(part, dict):
                        continue
                    part_type = part.get("type")
                    part_id = part.get("id")
                    part_time = self._part_timestamp(part, message_time)
                    common = {
                        "agent": agent_id,
                        **({"timestamp": part_time} if part_time is not None else {}),
                        "provenance": self._provenance(provenance_source, part_time),
                    }

                    if part_type == "text":
                        append_entry({
                            "type": "answer",
                            "text": str(part.get("text", "")),
                            **common,
                            "_transparency": {
                                "ai_generated": True,
                                "marking_scheme": "agentson-v1.2",
                                "detectable": True,
                            },
                        }, message_id, part_id)
                    elif part_type == "reasoning":
                        append_entry({
                            "type": "thought",
                            "text": str(part.get("text", "")),
                            **common,
                            "_transparency": {
                                "ai_generated": True,
                                "marking_scheme": "agentson-v1.2",
                                "detectable": True,
                            },
                        }, message_id, part_id)
                    elif part_type == "tool":
                        state = part.get("state") if isinstance(part.get("state"), dict) else {}
                        call_id = part_id
                        correlation = {"correlation_id": str(call_id)} if call_id else {}
                        raw_input = state.get("input", {})
                        action: Dict[str, Any] = {
                            "type": "action",
                            "agent": agent_id,
                            "tool": str(part.get("name") or "unknown"),
                            **common,
                            **correlation,
                        }
                        if isinstance(raw_input, dict):
                            action["args"] = raw_input
                        elif isinstance(raw_input, str):
                            action["code"] = raw_input
                        status = self._map_tool_status(state.get("status"))
                        if part.get("executed") is False:
                            status = "pending"
                        if status:
                            action["status"] = status
                        if call_id:
                            action["tool_call_id"] = str(call_id)
                        append_entry(action, message_id, part_id)

                        output_text, attachments = self._tool_output(state)
                        if output_text or attachments or state.get("error"):
                            error = state.get("error")
                            if isinstance(error, dict) and error.get("message"):
                                output_text = (output_text + "\n" if output_text else "") + str(error["message"])
                            end_time = self._tool_end_timestamp(part)
                            observation: Dict[str, Any] = {
                                "type": "observation",
                                "agent": agent_id,
                                "source": "tool",
                                "text": output_text,
                                "provenance": self._provenance("export", end_time),
                                **correlation,
                            }
                            if end_time is not None:
                                observation["timestamp"] = end_time
                            if attachments:
                                observation["attachments"] = attachments
                            append_entry(observation, message_id, part_id)
                    else:
                        unknown_type = "assistant-content:" + str(part_type)
                        unmapped_types[unknown_type] = unmapped_types.get(unknown_type, 0) + 1
                        self._append_unmapped(
                            append_entry, message_id, part_id, unknown_type, part_time
                        )
                continue

            if message_type in {"synthetic", "system", "skill", "compaction", "idle",
                                "agent-switched", "model-switched", "location-switched"}:
                text_value = self._message_event_text(message_type, message)
                append_entry({
                    "type": "observation",
                    "agent": "opencode",
                    "source": "system",
                    "text": text_value,
                    **({"timestamp": message_time} if message_time is not None else {}),
                    "provenance": self._provenance("system", message_time),
                }, message_id)
                content_count += 1
                continue

            if message_type == "shell":
                shell_status = message.get("status")
                action = {
                    "type": "action",
                    "agent": "opencode",
                    "tool": "shell",
                    "args": {"command": str(message.get("command", ""))},
                    **({"timestamp": message_time} if message_time is not None else {}),
                    "provenance": self._provenance("export", message_time),
                }
                shell_status_value = self._map_shell_status(shell_status)
                if shell_status == "exited" and isinstance(message.get("exit"), (int, float)) and message["exit"] != 0:
                    shell_status_value = "error"
                if shell_status_value:
                    action["status"] = shell_status_value
                append_entry(action, message_id)
                if message.get("output"):
                    append_entry({
                        "type": "observation",
                        "agent": "opencode",
                        "source": "tool",
                        "text": json.dumps(message["output"], sort_keys=True),
                        **({"timestamp": message_time} if message_time is not None else {}),
                        "provenance": self._provenance("export", message_time),
                    }, message_id)
                content_count += 1
                continue

            # Preserve the fact that an unhandled message type occurred. Its
            # native semantics are not guessed or silently dropped.
            unmapped_types[message_type] = unmapped_types.get(message_type, 0) + 1
            append_entry({
                "type": "observation",
                "agent": "opencode",
                "source": "other",
                "text": "OpenCode message type not mapped by this adapter: " + str(message_type),
                **({"timestamp": message_time} if message_time is not None else {}),
                "provenance": self._provenance("export", message_time),
            }, message_id)

        created = self._time_value(session.get("time"), "created")
        updated = self._time_value(session.get("time"), "updated")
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

        server_version = server.get("version")
        capture_completed_at = self._now_iso()
        result: Dict[str, Any] = {
            "$schema": "https://agentson.dev/schema/v1.2.json",
            "id": session_id,
            "tool": {
                "name": "opencode",
                **({"version": str(server_version)} if server_version else {}),
                "session_id": session_id,
            },
            "agent": {
                "name": model.get("modelID", "unknown"),
                "provider": model.get("providerID", "opencode"),
            },
            "entries": entries,
            "metadata": {
                "messages": len(messages),
                "parts": content_count,
                "capture": {
                    "source_platform": "opencode",
                    "source_interface": "http-api-v2-experimental-session-routes",
                    "source_interface_version": "v2",
                    "source_server_version": str(server_version) if server_version else "unknown",
                    "source_openapi_version": "3.1.0",
                    "source_endpoint": session_path + "/message and /inbox",
                    "capture_mode": "snapshot",
                    "consistency": "best_effort_non_atomic_multi_endpoint_read",
                    "capture_started_at": capture_started_at,
                    "capture_completed_at": capture_completed_at,
                    "observation_state": "observed",
                    "completeness": "persisted_message_pages_and_pending_inbox_read",
                    "pagination_complete": True,
                    "message_endpoint_excludes_inbox": True,
                    "pending_inbox_included": True,
                    "pending_inbox_count": len(pending_inbox),
                    "event_stream_consumed": False,
                    "global_event_stream_consumed": False,
                    "durable_event_log_consumed": False,
                    "adapter_name": "agentson.readers.opencode_api",
                    "adapter_version": self.ADAPTER_VERSION,
                    "response_sha256": dict(self.response_digests),
                },
                "source_id_map": source_id_map,
                "source_message_metadata": source_message_metadata,
                "pending_inbox": pending_inbox,
                "unmapped_message_types": unmapped_types,
            },
            "digest": {
                "total_entries": len(entries),
                "by_type": by_type,
                "by_confidence": by_confidence,
            },
        }
        if created is not None:
            iso_created = self._millis_to_iso(created)
            if iso_created:
                result["started_at"] = iso_created
        if updated is not None:
            iso_updated = self._millis_to_iso(updated)
            if iso_updated:
                result["ended_at"] = iso_updated
        if heartbeat is not None:
            iso_heartbeat = self._millis_to_iso(heartbeat)
            if iso_heartbeat:
                result["heartbeat"] = iso_heartbeat
        if session.get("title"):
            result["task"] = str(session["title"])
        if session.get("outcome"):
            result["outcome"] = str(session["outcome"])
        location = session.get("location")
        if self.include_working_directory and isinstance(location, dict) and location.get("directory"):
            result["context"] = {"working_directory": str(location["directory"])}
        if isinstance(session.get("cost"), (int, float)):
            result["metadata"]["cost"] = session["cost"]
        return result

    @staticmethod
    def _append_unmapped(append_entry, message_id, part_id, message_type, timestamp):
        append_entry({
            "type": "observation",
            "agent": "opencode",
            "source": "other",
            "text": "OpenCode content type not mapped by this adapter: " + message_type,
            **({"timestamp": timestamp} if timestamp is not None else {}),
            "provenance": OpenCodeAPIReader._provenance("export", timestamp),
        }, message_id, part_id)

    @staticmethod
    def _message_event_text(message_type: str, message: Dict[str, Any]) -> str:
        if message_type in {"synthetic", "system"}:
            return str(message.get("text", ""))
        if message_type == "skill":
            return str(message.get("text") or message.get("name") or "OpenCode skill event")
        if message_type == "compaction":
            return str(message.get("summary") or "OpenCode session compaction")
        if message_type == "idle":
            return "OpenCode session execution ended: " + str(message.get("outcome", "unknown"))
        if message_type == "agent-switched":
            return "OpenCode agent changed to: " + str(message.get("agent", "unknown"))
        if message_type == "model-switched":
            model = message.get("model") if isinstance(message.get("model"), dict) else {}
            return "OpenCode model changed to: %s/%s" % (
                model.get("providerID", "unknown"), model.get("modelID", "unknown")
            )
        if message_type == "location-switched":
            location = message.get("location") if isinstance(message.get("location"), dict) else {}
            return "OpenCode location changed to: " + str(location.get("directory", "unknown"))
        return "OpenCode event: " + message_type

    @staticmethod
    def _provenance(source: str, timestamp: Optional[int]) -> Dict[str, Any]:
        value: Dict[str, Any] = {"confidence": "confirmed", "source": source}
        if timestamp is not None:
            value["timestamp_ms"] = timestamp
        return value

    @staticmethod
    def _map_tool_status(value: Any) -> Optional[str]:
        return {
            "completed": "success",
            "success": "success",
            "error": "error",
            "failed": "error",
            "running": "running",
            "streaming": "running",
            "pending": "pending",
            "partial": "partial",
        }.get(str(value).lower()) if value is not None else None

    @staticmethod
    def _map_shell_status(value: Any) -> Optional[str]:
        return {
            "exited": "success",
            "running": "running",
            "timeout": "error",
            "killed": "error",
        }.get(str(value).lower()) if value is not None else None

    @staticmethod
    def _tool_output(state: Dict[str, Any]):
        text_parts: List[str] = []
        attachments: List[Dict[str, Any]] = []
        for item in state.get("content", []) if isinstance(state.get("content"), list) else []:
            if not isinstance(item, dict):
                continue
            if item.get("type") == "text":
                text_parts.append(str(item.get("text", "")))
            elif item.get("type") == "file":
                attachment = {
                    "type": "file",
                    "uri": str(item.get("uri", "")),
                    "mime": str(item.get("mime", "application/octet-stream")),
                }
                if item.get("name") is not None:
                    attachment["name"] = str(item["name"])
                attachments.append(attachment)
        return "\n".join(part for part in text_parts if part), attachments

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
        part_time = part.get("time") if isinstance(part.get("time"), dict) else {}
        for candidate in (part_time.get("start"), fallback):
            if isinstance(candidate, int) and not isinstance(candidate, bool):
                return candidate
        return None

    @staticmethod
    def _tool_end_timestamp(part: Dict[str, Any]) -> Optional[int]:
        part_time = part.get("time") if isinstance(part.get("time"), dict) else {}
        value = part_time.get("end")
        return value if isinstance(value, int) and not isinstance(value, bool) else None

    @staticmethod
    def _now_iso() -> str:
        return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    @staticmethod
    def _millis_to_iso(value: int) -> Optional[str]:
        try:
            return datetime.fromtimestamp(
                value / 1000, tz=timezone.utc
            ).isoformat().replace("+00:00", "Z")
        except (OverflowError, OSError, ValueError):
            return None


def read_api_session(
    session_id: str,
    base_url: str = "http://127.0.0.1:4096",
    password: Optional[str] = None,
    timeout: float = 10.0,
    allow_remote: bool = False,
    include_working_directory: bool = False,
    include_attachment_metadata: bool = False,
) -> Dict[str, Any]:
    """Convenience function for one OpenCode v2 HTTP API snapshot."""
    return OpenCodeAPIReader(
        base_url=base_url,
        password=password,
        timeout=timeout,
        allow_remote=allow_remote,
        include_working_directory=include_working_directory,
        include_attachment_metadata=include_attachment_metadata,
    ).read_session(session_id)
