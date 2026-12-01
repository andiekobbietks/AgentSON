import io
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

    def read(self):
        return self.payload


def test_snapshot_maps_user_assistant_reasoning_and_tool_parts():
    session_payload = [{
        "id": "ses_123",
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
                    "time": {"start": 2500},
                },
            },
        ],
    }]
    responses = [FakeResponse(session_payload), FakeResponse(message_payload)]
    with patch("readers.opencode_api.urllib.request.urlopen", side_effect=responses):
        result = OpenCodeAPIReader().read_session("ses_123")

    assert result["tool"]["name"] == "opencode"
    assert result["agent"]["provider"] == "example"
    assert result["metadata"]["capture"]["source_interface"] == "http-api"
    assert result["metadata"]["capture"]["completeness"] == "snapshot_only"
    assert [entry["type"] for entry in result["entries"]] == [
        "user-query", "thought", "answer", "action"
    ]
    action = result["entries"][-1]
    assert action["tool"] == "bash"
    assert action["status"] == "success"
    assert action["correlation_id"] == "call_1"
    assert action["output"] == "2 passed"
    assert action["timestamp"] == 2500
    assert action["provenance"]["confidence"] == "confirmed"
    assert result["context"]["working_directory"] == "/workspace/demo"


def test_rejects_unsafe_session_id():
    reader = OpenCodeAPIReader()
    with pytest.raises(ValueError):
        reader.read_session("../other")


def test_list_sessions_orders_by_updated_time_and_limits():
    payload = [
        {"id": "old", "time": {"updated": 100}},
        {"id": "new", "time": {"updated": 900}},
        {"id": "mid", "time": {"updated": 500}},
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
