# Readers

Readers convert supported runtime-specific records into the AgentSON representation.

## Support model

Reader support is implementation- and version-specific. A reader may capture only part of a source runtime's data model. Consult the corresponding implementation, tests and release notes for current support.

## Adding or improving a reader

A reader contribution should include:

1. A documented description of the source format and version.
2. A minimal synthetic fixture with fictional values.
3. Tests for valid input, malformed input and missing optional fields.
4. Explicit provenance and timestamp handling.
5. A description of fields that cannot be represented or are not captured.
6. No live session exports, personal data, customer data or credentials.

Do not infer reader coverage from a planned issue or roadmap entry. Only implemented code and passing tests establish current support.
