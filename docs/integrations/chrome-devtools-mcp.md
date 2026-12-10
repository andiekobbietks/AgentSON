# Chrome DevTools MCP adapter

**Status:** Experimental optional integration. It is not part of the default AgentSON installation and is not an agent execution runner.

The adapter connects to a locally launched Chrome DevTools MCP server and writes supported tool-call activity as AgentSON JSONL entries. Runtime behaviour and available tools depend on the installed MCP server version.

## Requirements

- Python 3.11 or newer for the optional `mcp-use` integration.
- The `mcp` extra constrains both `mcp-use` and the MCP Python SDK to major version 1. This avoids the known MCP 2.x API incompatibility in this adapter.
- Node.js and npm/npx for launching `chrome-devtools-mcp`.
- A local Chrome/Chromium instance configured for the MCP server.

## Install

From an AgentSON source checkout:

```bash
python -m pip install -e ".[mcp]"
```

The MCP client is deliberately an optional extra. It is not installed with the default AgentSON package. The optional dependency tree is substantial, so install it only when using this adapter. The adapter never invokes pip or changes the environment to install packages automatically. A dedicated compatibility workflow smoke-tests the optional import on Python 3.11 and 3.12.

## Run

```bash
python stream/lib/mcp_adapter.py capture.agentson
```

For the adapter's demonstration sequence:

```bash
python stream/lib/mcp_adapter.py capture.agentson --demo
```

The demo navigates to `example.com`, captures a screenshot, evaluates the page title and takes a snapshot. Run it only in an environment where browser automation is permitted.

## Telemetry and privacy

The adapter sets `MCP_USE_ANONYMIZED_TELEMETRY=false` before importing `mcp-use`, unless the operator has explicitly set that environment variable already. This is a default for this adapter, not a guarantee about every third-party dependency or server.

Browser traces may contain URLs, page content, tool arguments, screenshots and other sensitive information. Treat output as sensitive session data. Inspect and sanitise captures before sharing or committing them. Use synthetic pages and synthetic data in tests.

## Limitations

- The adapter is a capture/collection integration. It does not schedule, plan or execute an autonomous agent.
- It records the subset of events exposed by the MCP server. It cannot claim complete or lossless browser/runtime provenance.
- Tool mappings are best-effort semantic mappings. Unknown tools are retained under an `mcp.` name.
- No compatibility guarantee is made for unpinned future MCP server releases. Record the tested server/client versions when publishing interoperability evidence.
