"""Tests for the optional Chrome DevTools MCP adapter dependency."""
import asyncio
import builtins
import os

import pytest

from stream.lib import mcp_adapter


def test_adapter_module_import_does_not_require_mcp_use():
    """The core test environment can import the adapter without mcp-use."""
    assert mcp_adapter.AgentSONMCPAdapter is not None


def test_missing_mcp_use_fails_with_install_guidance_and_no_auto_install(
    monkeypatch, tmp_path
):
    """Missing optional dependencies must not trigger an implicit pip install."""
    monkeypatch.delenv("MCP_USE_ANONYMIZED_TELEMETRY", raising=False)
    original_import = builtins.__import__

    def import_without_mcp_use(name, *args, **kwargs):
        if name == "mcp_use":
            raise ImportError("mcp_use intentionally unavailable in this test")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", import_without_mcp_use)
    adapter = mcp_adapter.AgentSONMCPAdapter(str(tmp_path / "capture.agentson"))

    with pytest.raises(RuntimeError, match=r"pip install.*\[mcp\]"):
        asyncio.run(adapter.connect())

    assert os.environ["MCP_USE_ANONYMIZED_TELEMETRY"] == "false"


def test_explicit_mcp_telemetry_setting_is_preserved(monkeypatch):
    """An explicit operator setting takes precedence over the safe default."""
    monkeypatch.setenv("MCP_USE_ANONYMIZED_TELEMETRY", "true")
    original_import = builtins.__import__

    def import_without_mcp_use(name, *args, **kwargs):
        if name == "mcp_use":
            raise ImportError("mcp_use intentionally unavailable in this test")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", import_without_mcp_use)

    with pytest.raises(RuntimeError, match="optional 'mcp' extra"):
        mcp_adapter._load_mcp_client()

    assert os.environ["MCP_USE_ANONYMIZED_TELEMETRY"] == "true"
