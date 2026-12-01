# AgentSON Roadmap

This roadmap describes technical areas of ongoing work. It is intentionally non-binding: priorities may change as compatibility evidence, implementation experience and community contributions develop.

## Current engineering focus

- Keep the canonical schema versioned and validate it consistently.
- Improve reader conformance and document source-specific fidelity limitations.
- Preserve provenance, timestamps and identifiers through import and export.
- Make conversion loss explicit rather than silently dropping information.
- Expand automated compatibility tests using synthetic fixtures.
- Improve privacy, redaction and safe handling of exported execution records.
- Keep installation and local workflows portable across supported platforms.

## Longer-term areas

- Additional runtime readers and import adapters.
- More consistent streaming and capture interfaces.
- Interoperability with established observability formats where mappings are well-defined.
- Better inspection, filtering and reconstruction tools.
- Clear migration guidance between schema versions.

## Contribution guidance

New reader proposals should include a documented source format, a minimal synthetic fixture, tests for successful and malformed inputs, and a clear statement of unsupported fields or known fidelity gaps.

The presence of an item here does not mean it is implemented or committed to a release. Check the source tree, release notes and tests for current capability.
