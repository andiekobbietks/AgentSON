"""Tests for the experimental Chrome DevTools MCP adapter boundary."""
import asyncio
import builtins
import os
import subprocess

import pytest

from stream.lib import mcp_adapter


def _block_mcp_use(monkeypatch):
    original_import = builtins.__import__

    def import_without_mcp_use(name, *args, **kwargs):
        if name == "mcp_use":
            raise ImportError("mcp_use intentionally unavailable in this test")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", import_without_mcp_use)


def test_adapter_module_import_does_not_require_mcp_use():
    """The packaged core test environment can import the adapter module."""
    assert mcp_adapter.AgentSONMCPAdapter is not None


def test_missing_mcp_use_fails_without_automatic_install(monkeypatch, tmp_path):
    monkeypatch.delenv("MCP_USE_ANONYMIZED_TELEMETRY", raising=False)
    _block_mcp_use(monkeypatch)

    def forbidden_install(*args, **kwargs):
        raise AssertionError("AgentSON must never install dependencies at runtime")

    monkeypatch.setattr(subprocess, "run", forbidden_install)
    adapter = mcp_adapter.AgentSONMCPAdapter(str(tmp_path / "capture.agentson"))

    with pytest.raises(RuntimeError, match="No packages are installed automatically"):
        asyncio.run(adapter.connect())

    assert os.environ["MCP_USE_ANONYMIZED_TELEMETRY"] == "false"


def test_explicit_mcp_telemetry_setting_is_preserved(monkeypatch):
    monkeypatch.setenv("MCP_USE_ANONYMIZED_TELEMETRY", "true")
    _block_mcp_use(monkeypatch)

    with pytest.raises(RuntimeError, match="experimental"):
        mcp_adapter._load_mcp_client()

    assert os.environ["MCP_USE_ANONYMIZED_TELEMETRY"] == "true"
