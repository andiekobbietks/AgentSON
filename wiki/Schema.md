# Schema Reference

The canonical AgentSON schema is versioned in the repository under `spec/`.

## Current specification

- **Document schema:** [`spec/v1.2.json`](../spec/v1.2.json)
- **Entry schema:** [`spec/v1.2-entries.json`](../spec/v1.2-entries.json)
- **Ontology:** [`spec/ontology.md`](../spec/ontology.md)

Use the schema version declared by a document. Do not assume that every reader emits every optional field or every event type.

## Document structure

A document contains version metadata, a source tool description, optional agent and execution context metadata, and an ordered collection of entries.

## Entry semantics

Entries represent observed or explicitly transformed parts of an execution. The ontology defines the canonical event vocabulary and the schema defines its structural constraints.

## Compatibility

Older schema versions are retained for compatibility and migration reference. A newer reader or validator must not silently reinterpret older documents. Document any migration or lossy conversion.

## Validation

Use the repository's current validation command and test suite. Public fixtures must be synthetic and must validate against the exact schema version they declare.

## Privacy

Execution records may contain personal data, source code, credentials, tool arguments and environment metadata. Treat exported documents as sensitive and redact before sharing.
