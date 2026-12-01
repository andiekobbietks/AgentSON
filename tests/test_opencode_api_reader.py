import base64
import json
from unittest.mock import patch
from urllib.parse import urlparse, parse_qs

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


def server_info():
    return {"version": "2.4.1", "pid": 123, "urls": [], "paths": {}}


def session_info():
    return {
        "id": "ses_123",
        "title": "Fix the bug",
        "time": {"created": 1000, "updated": 5000},
        "model": {"providerID": "example", "modelID": "model-x"},
        "location": {"directory": "/workspace/demo"},
        "cost": 0.25,
        "outcome": "succeeded",
    }


def message_page():
    return {
        "data": [
            {
                "id": "msg_1",
                "type": "user",
                "time": {"created": 1500},
                "text": "Fix the bug",
                "files": [{
                    "data": "c2VjcmV0",
                    "mime": "text/plain",
                    "name": "notes.txt",
                    "source": {"type": "file"},
                }],
                "agents": [{"name": "explore"}],
                "skills": [{"name": "review"}],
            },
            {
                "id": "msg_2",
                "type": "assistant",
                "time": {"created": 2000},
                "agent": "build",
                "model": {"providerID": "example", "modelID": "model-x"},
                "content": {
                    "type": "reasoning",
                    "text": "Inspect source",
                    "time": {"start": 2100},
                },
            },
            {
                "id": "msg_3",
                "type": "assistant",
                "time": {"created": 2200},
                "agent": "build",
                "model": {"providerID": "example", "modelID": "model-x"},
                "content": {
                    "type": "text",
                    "text": "I found the issue",
                },
            },
            {
                "id": "msg_4",
                "type": "assistant",
                "time": {"created": 2500},
                "agent": "build",
                "model": {"providerID": "example", "modelID": "model-x"},
                "content": [{
                    "id": "call_1",
                    "type": "tool",
                    "name": "bash",
                    "executed": True,
                    "state": {
                        "status": "completed",
                        "input": {"command": "pytest"},
                        "content": [{"type": "text", "text": "2 passed"}],
                    },
                    "time": {"start": 2500, "end": 3000},
                }],
            },
            {
                "id": "msg_5",
                "type": "synthetic",
                "time": {"created": 3500},
                "text": "Imported historical context",
            },
        ],
        "cursor": {"next": None, "previous": None},
    }


def inbox_page():
    return {
        "data": [
            {
                "id": "inbox_1",
                "sessionID": "ses_123",
                "time": {"created": 4000},
                "type": "user",
                "payload": {
                    "text": "Queued follow-up",
                    "files": [{
                        "data": "c2VjcmV0",
                        "mime": "text/plain",
                        "name": "queued.txt",
                        "source": {"type": "file"},
                    }],
                },
                "delivery": "queue",
            },
            {
                "id": "inbox_2",
                "sessionID": "ses_123",
                "time": {"created": 4500},
                "type": "synthetic",
                "payload": {
                    "text": "Imported archive capsule",
                    "description": "Historical context",
                },
                "delivery": "queue",
            },
        ]
    }


def test_v2_snapshot_maps_projected_messages_and_tool_content():
    responses = [
        FakeResponse(server_info()),
        FakeResponse(session_info()),
        FakeResponse(message_page()),
        FakeResponse(inbox_page()),
    ]
    with patch("readers.opencode_api.urllib.request.urlopen", side_effect=responses) as urlopen:
        result = OpenCodeAPIReader(
            include_working_directory=True,
            include_attachment_metadata=True,
        ).read_session("ses_123")

    assert result["$schema"] == "https://agentson.dev/schema/v1.2.json"
    assert result["tool"]["name"] == "opencode"
    assert result["tool"]["version"] == "2.4.1"
    assert result["agent"]["provider"] == "example"
    assert result["metadata"]["capture"]["source_interface"] == "http-api-v2-experimental-session-routes"
    assert result["metadata"]["capture"]["source_interface_version"] == "v2"
    assert result["metadata"]["capture"]["event_stream_consumed"] is False
    assert result["metadata"]["capture"]["global_event_stream_consumed"] is False
    assert result["metadata"]["capture"]["durable_event_log_consumed"] is False
    assert result["metadata"]["capture"]["pagination_complete"] is True
    assert result["metadata"]["capture"]["pending_inbox_included"] is True
    assert result["metadata"]["capture"]["pending_inbox_count"] == 2
    assert result["metadata"]["capture"]["consistency"] == "best_effort_non_atomic_multi_endpoint_read"
    assert result["metadata"]["capture"]["capture_started_at"].endswith("Z")
    assert result["metadata"]["capture"]["capture_completed_at"].endswith("Z")
    assert [entry["type"] for entry in result["entries"]] == [
        "user-query", "thought", "answer", "action", "observation", "observation"
    ]
    action = result["entries"][3]
    tool_observation = result["entries"][4]
    assert action["tool"] == "bash"
    assert action["status"] == "success"
    assert action["tool_call_id"] == "call_1"
    assert action["correlation_id"] == "call_1"
    assert action["args"] == {"command": "pytest"}
    assert action["timestamp"] == 2500
    assert tool_observation["source"] == "tool"
    assert tool_observation["text"] == "2 passed"
    assert tool_observation["timestamp"] == 3000
    assert result["entries"][0]["provenance"]["source"] == "user"
    assert result["entries"][1]["provenance"]["source"] == "export"
    assert result["entries"][5]["source"] == "system"
    assert result["metadata"]["source_id_map"]["3"] == {
        "message_id": "msg_4", "part_id": "call_1"
    }
    assert result["metadata"]["capture"]["response_sha256"]
    assert result["context"]["working_directory"] == "/workspace/demo"
    assert result["task"] == "Fix the bug"
    assert result["outcome"] == "succeeded"
    assert result["metadata"]["cost"] == 0.25
    assert result["metadata"]["pending_inbox"][0]["id"] == "inbox_1"
    assert result["metadata"]["pending_inbox"][0]["delivery"] == "queue"
    assert result["metadata"]["pending_inbox"][0]["text"] == "Queued follow-up"
    assert result["metadata"]["pending_inbox"][0]["file_descriptors"][0]["name"] == "queued.txt"
    assert result["metadata"]["pending_inbox"][1]["type"] == "synthetic"
    assert result["metadata"]["pending_inbox"][1]["description"] == "Historical context"
    assert all("Queued follow-up" not in entry.get("text", "") for entry in result["entries"])
    attachment_meta = result["metadata"]["source_message_metadata"]["msg_1"]
    assert attachment_meta["file_descriptors"][0]["name"] == "notes.txt"
    assert attachment_meta["file_descriptors"][0]["content_retained"] is False
    assert attachment_meta["attachment_content_retained"] is False
    assert attachment_meta["agents"] == ["explore"]
    assert attachment_meta["skills"] == ["review"]
    assert "data" not in json.dumps(attachment_meta)
    assert len(urlopen.call_args_list) == 4
    assert urlopen.call_args_list[0].args[0].full_url.endswith("/api/info")
    assert urlopen.call_args_list[1].args[0].full_url.endswith("/api/session/ses_123")
    assert "/api/session/ses_123/message?" in urlopen.call_args_list[2].args[0].full_url
    assert urlopen.call_args_list[3].args[0].full_url.endswith("/api/session/ses_123/inbox")


def test_message_pagination_reads_all_pages_and_detects_cursor():
    first = {
        "data": [{"id": "msg_1", "type": "user", "time": {"created": 1}, "text": "one"}],
        "cursor": {"next": "cursor-next"},
    }
    second = {
        "data": [{"id": "msg_2", "type": "user", "time": {"created": 2}, "text": "two"}],
        "cursor": {"next": None},
    }
    responses = [
        FakeResponse(server_info()),
        FakeResponse(session_info()),
        FakeResponse(first),
        FakeResponse(second),
        FakeResponse({"data": []}),
    ]
    with patch("readers.opencode_api.urllib.request.urlopen", side_effect=responses) as urlopen:
        result = OpenCodeAPIReader().read_session("ses_123")
    assert [entry["text"] for entry in result["entries"]] == ["one", "two"]
    second_page_url = urlopen.call_args_list[3].args[0].full_url
    assert "cursor=cursor-next" in second_page_url
    assert "order=" not in second_page_url


def test_list_sessions_uses_v2_endpoint_and_explicit_order():
    payload = {
        "data": [{"id": "ses_new"}, {"id": "ses_old"}],
        "cursor": {"next": None},
    }
    with patch(
        "readers.opencode_api.urllib.request.urlopen",
        return_value=FakeResponse(payload),
    ) as urlopen:
        sessions = OpenCodeAPIReader().list_sessions(limit=2)
    assert [item["id"] for item in sessions] == ["ses_new", "ses_old"]
    parsed = urlparse(urlopen.call_args.args[0].full_url)
    assert parsed.path == "/api/session"
    assert parse_qs(parsed.query) == {"limit": ["2"], "order": ["desc"]}


def test_rejects_invalid_session_id():
    with pytest.raises(ValueError):
        OpenCodeAPIReader().read_session("../other")
    with pytest.raises(ValueError):
        OpenCodeAPIReader().read_session("bad.id")


def test_remote_endpoint_requires_explicit_opt_in_and_https():
    with pytest.raises(ValueError, match="allow_remote"):
        OpenCodeAPIReader(base_url="http://opencode.example.test:4096")
    with pytest.raises(ValueError, match="HTTPS"):
        OpenCodeAPIReader(
            base_url="http://opencode.example.test:4096",
            allow_remote=True,
        )


def test_response_size_limit_is_enforced():
    with patch(
        "readers.opencode_api.urllib.request.urlopen",
        return_value=FakeResponse(server_info()),
    ):
        with pytest.raises(OpenCodeAPIError, match="size limit"):
            OpenCodeAPIReader(max_response_bytes=2).server_info()


def test_invalid_json_raises_api_error():
    class InvalidResponse(FakeResponse):
        def __init__(self):
            self.payload = b"not-json"

    with patch(
        "readers.opencode_api.urllib.request.urlopen",
        return_value=InvalidResponse(),
    ):
        with pytest.raises(OpenCodeAPIError):
            OpenCodeAPIReader().server_info()


def test_unmapped_message_types_are_explicitly_recorded():
    page = {
        "data": [
            {"id": "msg_x", "type": "future-event-v3", "time": {"created": 10}}
        ],
        "cursor": {"next": None},
    }
    responses = [FakeResponse(server_info()), FakeResponse(session_info()), FakeResponse(page), FakeResponse({"data": []})]
    with patch("readers.opencode_api.urllib.request.urlopen", side_effect=responses):
        result = OpenCodeAPIReader().read_session("ses_123")
    assert result["metadata"]["unmapped_message_types"] == {"future-event-v3": 1}
    assert "not mapped" in result["entries"][0]["text"]


def test_snapshot_output_validates_against_canonical_v1_2_schema():
    from pathlib import Path
    import jsonschema

    responses = [FakeResponse(server_info()), FakeResponse(session_info()), FakeResponse(message_page()), FakeResponse(inbox_page())]
    with patch("readers.opencode_api.urllib.request.urlopen", side_effect=responses):
        result = OpenCodeAPIReader().read_session("ses_123")
    schema_path = Path(__file__).parents[1] / "spec" / "v1.2.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator(schema).validate(result)


def test_password_environment_variable_is_opencode_password():
    with patch.dict("os.environ", {"OPENCODE_PASSWORD": "secret"}, clear=True):
        reader = OpenCodeAPIReader()
    assert reader.password == "secret"



def test_known_session_lifecycle_messages_are_mapped_not_marked_unmapped():
    page = {
        "data": [
            {"id": "msg_idle", "type": "idle", "time": {"created": 20}, "outcome": "succeeded"},
            {"id": "msg_model", "type": "model-switched", "time": {"created": 30},
             "model": {"providerID": "example", "modelID": "model-y"}},
        ],
        "cursor": {"next": None},
    }
    responses = [FakeResponse(server_info()), FakeResponse(session_info()), FakeResponse(page), FakeResponse({"data": []})]
    with patch("readers.opencode_api.urllib.request.urlopen", side_effect=responses):
        result = OpenCodeAPIReader().read_session("ses_123")
    assert result["metadata"]["unmapped_message_types"] == {}
    assert "execution ended: succeeded" in result["entries"][0]["text"]
    assert "example/model-y" in result["entries"][1]["text"]



def test_sensitive_path_and_attachment_names_are_omitted_by_default():
    responses = [FakeResponse(server_info()), FakeResponse(session_info()), FakeResponse(message_page()), FakeResponse(inbox_page())]
    with patch("readers.opencode_api.urllib.request.urlopen", side_effect=responses):
        result = OpenCodeAPIReader().read_session("ses_123")
    assert "context" not in result
    source_meta = result["metadata"]["source_message_metadata"]["msg_1"]
    assert source_meta["file_count"] == 1
    assert source_meta["attachment_content_retained"] is False
    assert "file_descriptors" not in source_meta
    assert "agents" not in source_meta
    assert "skills" not in source_meta
