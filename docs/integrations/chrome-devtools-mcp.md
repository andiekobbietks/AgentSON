# Chrome DevTools MCP adapter

**Status:** Experimental source-checkout integration. It is not included in the packaged AgentSON core and is not an agent execution runner.

The adapter connects to a locally launched Chrome DevTools MCP server and writes the tool-call activity exposed by that server as AgentSON JSONL entries. It does not guarantee complete or lossless capture.

## Requirements

- Python 3.11 or newer.
- Node.js and npm/npx for launching `chrome-devtools-mcp`.
- A local Chrome/Chromium instance configured for the MCP server.
- An isolated Python environment for the optional `mcp-use` client.

## Provision the optional client

AgentSON deliberately does not declare `mcp-use` as a core or project extra. It adds a substantial dependency tree and has had an upstream MCP SDK major-version incompatibility. If you choose to experiment with this adapter, isolate it from the normal AgentSON environment:

```bash
python -m venv .venv-mcp
# Activate .venv-mcp using the command for your shell.
python -m pip install "mcp-use>=1.7.1,<2" "mcp>=1.24,<2"
python -c "from mcp_use import MCPClient; print('MCP client import passed')"
```

The SDK constraint keeps this adapter on the MCP Python SDK 1.x API. Re-run the import check after changing either dependency. This is a manually provisioned experimental integration, not a supported packaged extra.

## Run

From an AgentSON source checkout, with the isolated environment active:

```bash
python stream/lib/mcp_adapter.py capture.agentson
```

For the demonstration sequence:

```bash
python stream/lib/mcp_adapter.py capture.agentson --demo
```

The demo navigates to `example.com`, captures a screenshot, evaluates the page title and takes a snapshot. Run it only where browser automation is permitted.

## Telemetry and privacy

Before importing `mcp-use`, the adapter sets `MCP_USE_ANONYMIZED_TELEMETRY=false` unless the operator has explicitly set that variable. This controls the documented `mcp-use` telemetry setting; it is not a guarantee about every third-party dependency or MCP server.

Browser traces may contain URLs, page content, tool arguments, screenshots and other sensitive information. Treat output as sensitive session data. Inspect and sanitise captures before sharing or committing them. Use synthetic pages and synthetic data in tests.

## Limitations

- The adapter is a capture/collection integration. It does not schedule, plan or execute an autonomous agent.
- It records only the events exposed by the MCP server; it cannot claim complete or lossless browser/runtime provenance.
- Tool mappings are best-effort semantic mappings. Unknown tools are retained under an `mcp.` name.
- No compatibility guarantee is made for unpinned future MCP server releases. Record the tested server/client versions when publishing interoperability evidence.
