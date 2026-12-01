import json
from unittest.mock import patch

import pytest

from readers.opencode_api import OpenCodeAPIError, OpenCodeAPIReader


class FakeResponse:
    def __init__(self, payload):
        self.payload = json.dumps(payload).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self, size=-1):
        return self.payload if size < 0 else self.payload[:size]


def test_snapshot_maps_user_assistant_reasoning_tool_and_provenance():
    session_payload = [{
        "id": "ses_123",
        "title": "Fix the bug",
        "directory": "/workspace/demo",
        "time": {"created": 1000, "updated": 5000},
    }]
    message_payload = [{
        "info": {
            "id": "msg_1",
            "role": "user",
            "time": {"created": 1500},
        },
        "parts": [{"id": "prt_user", "type": "text", "text": "Fix the bug"}],
    }, {
        "info": {
            "id": "msg_2",
            "role": "assistant",
            "time": {"created": 2000},
            "model": {"providerID": "example", "modelID": "model-x"},
        },
        "parts": [
            {"id": "prt_reason", "type": "reasoning", "text": "Inspect source"},
            {"id": "prt_text", "type": "text", "text": "I found the issue"},
            {
                "id": "prt_tool",
                "callID": "call_1",
                "type": "tool",
                "tool": "bash",
                "state": {
                    "status": "completed",
                    "input": {"command": "pytest"},
                    "output": "2 passed",
                    "time": {"start": 2500, "end": 3000},
                },
            },
        ],
    }]
    responses = [FakeResponse(session_payload), FakeResponse(message_payload)]
    with patch("readers.opencode_api.urllib.request.urlopen", side_effect=responses):
        result = OpenCodeAPIReader().read_session("ses_123")

    assert result["$schema"] == "https://agentson.dev/schema/v1.2.json"
    assert result["version"] == "1.2"
    assert result["tool"]["name"] == "opencode"
    assert result["agent"]["provider"] == "example"
    assert result["metadata"]["capture"]["source_interface"] == "http-api"
    assert result["metadata"]["capture"]["completeness"] == "snapshot_only"
    assert [entry["type"] for entry in result["entries"]] == [
        "stream-meta", "user-query", "thought", "answer", "action", "observation"
    ]
    action = result["entries"][-2]
    observation = result["entries"][-1]
    assert action["tool"] == "bash"
    assert action["status"] == "success"
    assert action["tool_call_id"] == "call_1"
    assert action["correlation_id"] == "call_1"
    assert action["args"] == {"command": "pytest"}
    assert action["timestamp"] == 2500
    assert observation["source"] == "tool"
    assert observation["text"] == "2 passed"
    assert observation["timestamp"] == 3000
    assert result["entries"][1]["provenance"]["source"] == "user"
    assert result["entries"][2]["provenance"]["source"] == "export"
    assert result["metadata"]["source_id_map"]["4"] == {
        "message_id": "msg_2", "part_id": "prt_tool"
    }
    assert result["metadata"]["capture"]["response_sha256"]
    assert result["context"]["working_directory"] == "/workspace/demo"
    assert result["task"] == "Fix the bug"

    # Keep the adapter honest against the repository's canonical schema.
    from pathlib import Path
    import jsonschema
    schema_path = Path(__file__).parents[1] / "spec" / "v1.2.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator(schema).validate(result)


def test_rejects_unsafe_session_id():
    reader = OpenCodeAPIReader()
    with pytest.raises(ValueError):
        reader.read_session("../other")


def test_list_sessions_orders_by_updated_time_and_limits():
    payload = [
        {"id": "old", "time": {"updated": 100}},
        {"id": "new", "time": {"updated": 900}},
        {"id": "mid", "time": {"updated": 500}},
        {"id": "unknown", "time": {}},
    ]
    with patch(
        "readers.opencode_api.urllib.request.urlopen",
        return_value=FakeResponse(payload),
    ):
        sessions = OpenCodeAPIReader().list_sessions(limit=2)
    assert [item["id"] for item in sessions] == ["new", "mid"]


def test_invalid_json_raises_api_error():
    class InvalidResponse(FakeResponse):
        def __init__(self):
            self.payload = b"not-json"

    with patch(
        "readers.opencode_api.urllib.request.urlopen",
        return_value=InvalidResponse(),
    ):
        with pytest.raises(OpenCodeAPIError):
            OpenCodeAPIReader().list_sessions()


def test_response_size_limit_is_enforced():
    with patch(
        "readers.opencode_api.urllib.request.urlopen",
        return_value=FakeResponse([{"id": "session"}]),
    ):
        with pytest.raises(OpenCodeAPIError, match="size limit"):
            OpenCodeAPIReader(max_response_bytes=2).list_sessions()
