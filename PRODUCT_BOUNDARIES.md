# AgentSON Core: Product Boundary

**Status:** Proposed architecture for review; migrations are incremental.
**Repository:** `andiekobbietks/AgentSON` (keep this GitHub name and package identifiers stable).
**License:** Apache-2.0.

## Identity

The existing public AgentSON repository is **AgentSON Core**: the independently usable, open-source interoperability foundation for portable agent-execution records.

## Core owns

- Canonical schemas, ontology, format specification and compatibility policy.
- Python SDK, CLI, validators and local utilities for creating, inspecting and exchanging records.
- Runtime readers/adapters that translate source execution records into AgentSON.
- Generic import/export, conformance fixtures and compatibility tests.
- Provenance, source attribution, explicit transformation-loss reporting and portable integrity primitives.

Core must remain useful without a hosted service, proprietary Platform, Agent Session Insights or AKCloud.

## Outside Core

- Multi-user catalogues, hosted ingestion APIs, indexing services and tenant administration.
- Hosted dashboards, billing, cross-customer analytics and managed retention.
- Application-specific replay/visualisation workflows.
- Enterprise governance administration and hosted audit workflows.
- Runtime hosting, sandbox orchestration, egress enforcement and infrastructure management.

A local CLI or reference viewer may remain when independently useful and not service-dependent.

## Product relationships

This document describes repository-level boundaries only. It does not enumerate unreleased product names, proprietary modules, commercial roadmap items or internal Platform architecture.

| Product | Responsibility | Dependency |
|---|---|---|
| AgentSON Core | Open format, SDK, adapters, validation and local tools | Independent |
| AgentSON Platform | Optional ingestion, catalogue, indexing, reporting and integration services | Consumes released Core interfaces |
| Agent Session Insights | Standalone session inspection/analysis consumer | Consumes Core records and documented interfaces |
| AKCloud | Governed execution, sandboxing, host-side controls | Integrates through documented contracts |

Agent Session Insights is not automatically absorbed into Platform. Keep it independently usable while evaluating reusable backend services.

## Migration rules

1. Do not move or delete code merely to match an architecture diagram.
2. Inventory exact paths, responsibilities, licenses, dependencies, tests, data flows and consumers first.
3. Classify each component as Core, Platform, standalone consumer, AKCloud or shared contract.
4. Apache-2.0 code already published remains available under its existing license; moving/deleting it cannot revoke prior grants.
5. Do not copy proprietary code into Core or assume private code is suitable for redistribution.
6. Extract shared contracts into documented, versioned interfaces. Core must never import private Platform internals.
7. Migrate in small reviewed changes, preserving history where practical and adding tests before removing old paths.
8. Never commit raw customer sessions, credentials, secrets or production data.
9. Keep the current public `agentson_platform/` package until an audited migration and deprecation plan is approved.

## Versioning

- Schema version and Python package version are independent.
- Package versions follow SemVer. While package version is `0.y.z`, APIs may change; breaking changes require clear notes.
- Schema changes require compatibility analysis and conformance fixtures, not automatic package-version mirroring.
- Platform must declare and test supported Core package/schema ranges.
- Diagrams and roadmap entries are not evidence of implementation.

## Immediate sequence

1. Reconcile Core package metadata, changelog, published artifacts and Git tags.
2. Define and test the adapter contract and conformance suite.
3. Keep runtime adapters and canonical format work in Core.
4. Audit the existing public `agentson_platform/` package before extraction.
5. Reconcile Platform's existing product commitments with the broader product boundary without exposing private implementation details.
6. Integrate Agent Session Insights through documented contracts.
7. Integrate AKCloud only through explicit, tested interfaces.

This document defines intended boundaries. It does not claim that planned services, OpenClaw/OTel adapters or host-side evidence collection are implemented.
