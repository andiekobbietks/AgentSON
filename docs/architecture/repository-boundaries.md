# AgentSON Core architecture

**Status:** Public project architecture  
**Applies to:** This repository and implementations consuming the public AgentSON format.

## Project responsibility

AgentSON Core is the open, independently usable implementation of the portable AgentSON interchange contract.

Core owns:
- versioned schemas and normative format documentation;
- event identity, source provenance and transformation metadata;
- validators, canonical readers and generic import/export adapters;
- local-first capture and inspection utilities;
- offline CLI functionality, conformance fixtures and reference examples.

Core must remain useful without a hosted account, proprietary service or network connection for its basic file and validation workflows.

## Interoperability principles

- The versioned AgentSON schema is the exchange contract, not an internal Python package layout.
- Producers declare the schema version and any transformation performed.
- Consumers preserve source identity and provenance and must not invent missing events, timestamps, token counts or other evidence.
- Unknown optional fields should be preserved where feasible; unsupported required semantics must fail visibly.
- Lossy transformations must be identified rather than silently normalised.

## Compatibility and versioning

Keep these version axes independent:
1. **Schema version:** versioned independently; incompatible format changes require a new schema major and a documented migration path.
2. **Python distribution and CLI:** use Semantic Versioning and publish migration notes for breaking changes.
3. **Downstream consumers:** declare supported schema and public API ranges independently.

Before the next distribution release, reconcile package metadata with the changelog, Git tags and published package state. The reviewed source showed a discrepancy between `pyproject.toml` (`0.1.0`) and the changelog (`0.2.1`); verify the authoritative release state before selecting a version.

## Public compatibility policy

- Treat existing public import paths and CLI commands as compatibility surfaces.
- Add tests before changing public behaviour.
- Prefer documented deprecation windows and migration notes over abrupt removal.
- Keep the public implementation and its licence history intact.
- Do not put credentials, customer data, private prompts or non-public operational material in this repository.

## Acceptance criteria

- Core installs and validates supported AgentSON files independently.
- Public fixtures cover schema compatibility, provenance preservation and explicit lossy transformations.
- Basic workflows operate offline.
- Release artifacts and documentation accurately describe implemented capabilities.
