# AgentSON Runtime Adapter Contract

**Status:** Draft implementation contract  
**Version:** 0.1  
**Scope:** Runtime-facing adapters that ingest supported public interfaces and emit AgentSON records.

## 1. Purpose

An adapter translates evidence exposed by a runtime into AgentSON without claiming more than the source interface establishes. It MUST preserve source identity, record the interface used, and make missing or uncertain observations explicit.

An adapter is not a runtime controller unless a separate, explicitly authorised control interface is implemented. Reading an event feed does not imply permission to approve, deny, or execute tools.

## 2. Interface classes

Every adapter capability MUST declare one of these classes:

| Class | Meaning | Example |
|---|---|---|
| Public documented API | Explicitly documented and intended for integration, with a stated stability commitment | Stable versioned APIs |
| Public documented experimental API | Documented but explicitly experimental or version-sensitive | OpenCode v2 session routes and experimental per-session event log |
| Public lifecycle hook | Documented callback or hook with a defined lifecycle | Claude Code hooks |
| Open protocol | Interoperable protocol specification | MCP / JSON-RPC |
| Export or local store | User-accessible persisted data, potentially version-sensitive | OpenCode SQLite |
| Private implementation detail | Undocumented internal storage or behaviour | Internal cache/database layout |

Private implementation details MUST NOT be the only basis for a supported integration. Where a local-store reader exists, label it as a distinct source path from a public API adapter.

## 3. Required adapter identity

Each adapter MUST report:

- `metadata.capture.source_platform`: stable platform identifier, e.g. `opencode`
- `metadata.capture.source_interface`: exact interface, e.g. `http-api`, `plugin-hook`, `mcp`
- `metadata.capture.source_interface_version`: documented version, OpenAPI version, or `unknown`
- `metadata.capture.adapter_name` and `metadata.capture.adapter_version`
- source session and message/part identifiers where exposed, retained in metadata when the entry schema has no dedicated field

Adapter-specific metadata extensions must be documented. For the OpenCode reader, `metadata.source_id_map`, `metadata.source_message_metadata`, `metadata.unmapped_message_types` and `metadata.pending_inbox` are capture extensions, not new canonical event primitives. `pending_inbox` records queued user/synthetic/compaction/move inputs that have not yet been delivered; it must not be re-labelled as executed history. Consumers that do not understand these extensions may ignore them, but must not then claim that pending session state was preserved.

Do not invent an interface version when the runtime does not expose one.

## 4. Observation and evidence rules

Adapters MUST distinguish:

- **observed** — directly returned by the source interface
- **reconciled** — recovered by comparing independent source reads
- **inferred** — derived by the adapter; the derivation must be documented
- **unknown** — not exposed or not recoverable

A missing event MUST NOT be interpreted as proof that an action did not happen.

The adapter MUST preserve raw source identifiers and, where practical, a digest of the raw response. Raw payload retention is configurable because prompts, tool arguments and outputs may contain secrets or personal data.

A transformed AgentSON entry MUST NOT be described as a lossless representation unless field-level conformance tests establish that claim.

## 5. Correlation model

Keep identifiers from different layers separate:

| Identifier | Meaning | Do not confuse with |
|---|---|---|
| W3C trace ID | Distributed trace correlation | JSON-RPC request ID |
| JSON-RPC request ID | One protocol request/response exchange | Runtime tool-call ID |
| Runtime tool-call ID | Provider/runtime identity for a tool invocation | AgentSON session ID |
| AgentSON correlation ID | Adapter-defined link between related canonical entries | Any upstream ID unless explicitly mapped |

If an upstream ID is unavailable, omit it. Do not synthesise an upstream identifier.

## 6. Reliability and completeness

Streaming interfaces can disconnect, buffer, or drop events. An adapter consuming a stream MUST:

1. record connection start, reconnects, disconnects and parse failures;
2. record whether the source provides replay/resume or sequence numbers;
3. expose gaps or uncertain coverage in capture metadata;
4. reconcile against a durable source when one exists;
5. avoid using incomplete observations as a positive enforcement signal.

A snapshot adapter MUST state that it captures the state returned at read time, not a guaranteed complete event history.

## 7. Security and privacy

- Use loopback or explicitly configured trusted endpoints by default.
- Never log credentials, authorization headers, prompts, tool arguments or tool output by default.
- Apply timeouts and response-size limits.
- Validate session identifiers before constructing request paths.
- Treat imported payloads as untrusted data.
- Do not execute commands or replay side effects during import.
- Keep capture and policy enforcement separate.

## 8. Conformance tests

Every adapter MUST test:

- successful minimal session capture;
- empty sessions and missing optional fields;
- malformed or unexpected source payloads;
- HTTP/authentication/timeout failures where applicable;
- stable mapping of source IDs;
- provenance labels for observed versus inferred values;
- stream interruption and reconciliation behaviour if streaming is supported;
- output validation against the AgentSON schema version it claims to emit.

## 9. OpenCode initial profile

The first OpenCode source adapter targets documented v2 session routes that OpenCode currently labels experimental:

- `GET /api/info` to identify the server version;
- `GET /api/session` and `GET /api/session/{sessionID}` for session metadata;
- `GET /api/session/{sessionID}/message` for projected messages, following the documented cursor pagination;
- `GET /api/session/{sessionID}/inbox` for pending user, synthetic, compaction and move items not yet delivered to the agent.
- `GET /api/event` is a volatile live event stream and is not treated as a durable log.

Because these session routes are experimental, the adapter records the exact server version and must be treated as version-sensitive. The implementation uses Basic authentication with username `opencode` and the `OPENCODE_PASSWORD` environment variable when configured. It follows the message cursor until all persisted message pages have been read, and records source attachment descriptors without copying base64 file content. The first implementation is snapshot-based. It does not claim complete live-event capture, resume support, or enforcement capability. Existing `readers/opencode.py` remains the separate SQLite reader; `consumers/opencode.py` remains the receiving-harness archive-capsule adapter.

## 10. References

- OpenCode v2 API: https://opencode.ai/docs/api
- OpenCode v2 server: https://opencode.ai/docs/server/
- OpenCode plugins: https://opencode.ai/docs/plugins/
- W3C Trace Context: https://www.w3.org/TR/trace-context/
- Model Context Protocol: https://modelcontextprotocol.io/specification/
