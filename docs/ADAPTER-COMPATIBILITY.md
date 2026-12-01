# Runtime Adapter Compatibility Matrix

**Status:** Initial assessment, 1 December 2026  
**Purpose:** Separate interface availability from capture fidelity and enforcement capability. Statuses describe the integration surface, not a claim that AgentSON adapters are already implemented.

| Runtime / protocol | Candidate interface | Interface class | Capture approach | Important limits | AgentSON status |
|---|---|---|---|---|---|
| OpenCode v2 session routes | HTTP API: `/api/info`, `/api/session`, `/api/session/{id}/message` | Public documented experimental API | Snapshot pull with cursor pagination plus a separate pending-inbox read | Session routes may change without compatibility guarantees; message-list excludes pending inbox items; `/api/event` is volatile; slow consumers overflow and events during disconnection are missed | Existing SQLite reader; v2 HTTP snapshot reader in this branch; separate v2 archive-capsule consumer |
| OpenCode v2 experimental session log | `GET /api/experimental/session/{id}/log` | Public documented experimental API | Sequence-based per-session event log; `log.synced` marks the captured watermark | Experimental and may change without compatibility guarantees; separate parser/checkpoint tests required | Planned; not consumed by the snapshot reader |
| OpenCode | Plugin hooks | Public lifecycle hook | Observe tool lifecycle at plugin boundary | Hook coverage and version compatibility must be tested; not a durable event store | Planned |
| Claude Code | Hooks: PreToolUse, PostToolUse, failure and session events | Public lifecycle hook | Hook event ingestion | Permission denials and pre-execution failures need separate event coverage; hook delivery is not a durable ledger | Research complete; adapter planned |
| Claude Code | OpenTelemetry | Public telemetry interface | Correlate traces and operational spans | Telemetry is not a substitute for semantic tool lifecycle events; configuration-dependent | Planned |
| Cursor | Hooks | Public lifecycle hook | JSON-over-stdio lifecycle ingestion | Hook failure policy matters; fail-open/fail-closed behaviour must be explicit | Planned |
| Cursor | Enterprise OpenTelemetry | Public telemetry interface | Operational telemetry and correlation | Signal coverage differs by product surface; do not conflate IDE and Agent SDK telemetry | Planned |
| Codex CLI | Hooks | Public lifecycle hook | JSON-on-stdin lifecycle ingestion | Synchronous hooks are needed for blocking decisions; async hooks cannot enforce | Planned |
| MCP | JSON-RPC, notifications, tool results | Open protocol | Protocol-level request/result capture | JSON-RPC IDs, W3C trace IDs and runtime tool-call IDs are distinct | Correlation profile planned |
| MCP | SEP-414 trace context | Open protocol extension | Preserve `traceparent`, `tracestate`, `baggage` metadata | Propagation is contextual, not proof that every downstream service received a trace | Planned |
| MCP | SEP-2322 multi-round-trip | Open protocol extension | Preserve request state and input request/response sequence | Opaque `requestState` is not a trace ID | Planned |
| Cisco L8/L9 research | Agent communication and semantic layers | Research proposal | Architecture input for semantic envelopes/context | Not an established deployed standard or protocol | Research reference only |

## Status vocabulary

- **Existing** — code exists in the repository; check tests and release scope.
- **In this branch** — implementation is being added here; not yet merged or released.
- **Planned** — candidate work, not implemented.
- **Research complete** — interface reviewed; no production-ready adapter implied.
- **Research reference only** — informs architecture but is not a normative standard.

## Design decisions

1. Prefer documented APIs, lifecycle hooks and open protocols over private runtime storage.
2. Keep local database readers as separately named fallbacks where they remain useful.
3. Treat live streams as observations, not durable event logs, unless the source guarantees replay and continuity. OpenCode v2 distinguishes its volatile global `/api/event` stream from its experimental per-session durable log; do not conflate them.
4. Keep evidence capture separate from semantic interpretation and policy enforcement.
5. A missing event means **unknown**, not **did not happen**.
6. Do not claim conformance, full fidelity or production readiness based only on a successful connection.

## Upstream references

- OpenCode v2 API: https://opencode.ai/docs/api
- OpenCode v2 server: https://opencode.ai/docs/server/
- OpenCode plugins: https://opencode.ai/docs/plugins/
- Claude Code hooks: https://docs.anthropic.com/en/docs/claude-code/hooks
- Claude Code monitoring: https://docs.anthropic.com/en/docs/claude-code/monitoring-usage
- Cursor hooks: https://docs.cursor.com/agent/hooks
- Codex hooks: https://developers.openai.com/codex/hooks/
- MCP specification: https://modelcontextprotocol.io/specification/
- W3C Trace Context: https://www.w3.org/TR/trace-context/
- Cisco L8/L9 paper: https://arxiv.org/abs/2511.19699


## OpenCode API snapshot reader

The experimental `readers.opencode_api.OpenCodeAPIReader` is separate from the existing SQLite reader:

```python
from readers.opencode_api import OpenCodeAPIReader

reader = OpenCodeAPIReader(
    base_url="http://127.0.0.1:4096",
    # password can also be supplied through OPENCODE_PASSWORD
    # local paths and attachment filenames remain omitted by default
)
sessions = reader.list_sessions(limit=20)
snapshot = reader.read_session(sessions[0]["id"])
```

This returns an AgentSON v1.2 session envelope. The capture metadata records the HTTP interface, OpenCode server version, adapter version, response SHA-256 digests, and whether all persisted message pages and the separate pending inbox were read, plus the non-atomic capture window. It does not consume `GET /api/event` or the experimental per-session log, claim gap-free native-event capture, or provide policy enforcement. Working-directory paths and attachment names/descriptions are omitted by default; callers can opt in. Base64 attachment contents are never copied into the archive. Review and redact sensitive session content before storing or sharing the result.
