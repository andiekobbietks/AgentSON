# AgentSON Architecture Guidance

Use this guide when changing AgentSON's schema, readers, importers, exporters or command-line tooling.

## Source of truth

- Treat the versioned schemas and ontology as normative.
- Read the relevant ADR before changing a settled architectural decision.
- Verify the implementation and tests; do not infer capability from a roadmap entry or documentation alone.

## Core design principles

- AgentSON is a portable representation of agent execution history, not a runtime-specific database.
- Preserve source identifiers, timestamps, provenance and event ordering wherever available.
- Distinguish observed source data from inferred, generated or transformed values.
- Never silently discard information. Document lossy mappings and unsupported fields.
- Keep provider-specific readers and integrations optional.
- Do not imply that an export is complete if the source runtime exposes only partial history.

## Schema changes

1. Check compatibility with existing documents and readers.
2. Update the canonical schema and ontology together where required.
3. Add positive, negative and migration tests.
4. Document versioning and migration consequences.
5. Keep examples valid against the exact schema version they declare.

## Reader changes

- Document the source runtime and supported versions.
- Handle missing fields and malformed input explicitly.
- Preserve provenance and source event identifiers.
- Use synthetic fixtures with fictional values.
- Test information loss and unsupported event types.

## Privacy and security

- Treat prompts, tool arguments, outputs, paths and environment metadata as sensitive by default.
- Never commit raw sessions, customer data, personal information, credentials or private repository content.
- Use neutral paths such as `/workspace/example`.
- Redact before sharing and rotate credentials if exposure is suspected.

## Capability language

Use **implemented**, **experimental**, **planned** and **unsupported** precisely. Do not claim production readiness, complete fidelity, legal compliance or successful CI without evidence.

## Pull request expectations

Keep changes scoped. Explain the problem, implementation, tests, compatibility impact and known limitations. Report exactly which checks were run.
