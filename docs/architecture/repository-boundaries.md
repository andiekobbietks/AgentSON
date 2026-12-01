# AgentSON Core and Platform repository boundary

**Status:** Accepted architecture direction; migration is staged.  
**Applies to:** `andiekobbietks/AgentSON` (public) and `andiekobbietks/agentson-platform` (private).

## Product structure

| Product layer | Repository | Licence / access | Responsibility |
|---|---|---|---|
| AgentSON Core | `AgentSON` | Apache-2.0, public | Portable interchange contract, schemas, provenance, validators, readers/adapters, local CLI and generic export |
| AgentSON Platform | `agentson-platform` | Private, proprietary | Hosted/product workflows, orchestration beyond local glue, cross-source intelligence, advanced classification, customer identity, billing and commercial services |
| Agent Session Insights | `agent-session-insights` | Separate product repository | Offline analysis and evidence-linked reports consuming portable session evidence; must remain useful without Platform |
| AKCloud | Separate product | Separate decision | Infrastructure / managed-service delivery; no runtime dependency on AgentSON Platform is implied |

The public repository is the canonical home of **AgentSON Core**. Do not rename it merely to make the product-layer name explicit. “AgentSON Core” is the architectural/product name; the existing repository and Python distribution retain their current identifiers unless a separately approved migration justifies a rename.

## Core boundary

Core owns capabilities that should remain useful to any implementer, including competing products:

- versioned AgentSON schemas, ontology and normative format documentation;
- source provenance, event identity and explicit transformation/loss metadata;
- validators, canonical readers and generic import/export adapters;
- local-first capture/inspection utilities and a usable offline CLI;
- public compatibility fixtures, conformance tests and reference examples;
- generic security/privacy utilities whose disclosure does not expose customer-specific or proprietary detection logic.

Core must not require Platform credentials, network access, a hosted account or proprietary services for its basic workflows.

## Platform boundary

Platform owns commercial services and differentiated implementation:

- hosted tenancy, authentication, authorisation, billing and customer administration;
- advanced classifiers, private prompts, proprietary detection rules and cross-source intelligence;
- customer-specific orchestration, workflow automation and managed integrations;
- private operational services and deployment configuration.

The private repository already contains a Data Rights Intelligence product direction. **That product remains within AgentSON Platform as a product layer**, rather than being deleted, renamed away or forced into the public Core. Its public interchange formats and generic client-side utilities may be proposed for Core independently, with explicit review.

Do not move secrets, private prompts, proprietary detection recipes, customer data, raw session captures or deployment credentials into Core. Do not assume that a component is safe to publish merely because it is currently present in a public repository.

## Staged extraction policy

The current public repository contains an `agentson_platform` Python package and CLI integration. Its presence is an existing compatibility fact, not proof that every module belongs in the long-term Core boundary.

1. Inventory each module, import path, CLI command, licence/provenance and test dependency.
2. Classify each item as Core, Platform, Agent Session Insights, or retired.
3. For public generic functionality, retain it in Core.
4. For genuinely commercial functionality, implement the private Platform replacement before deprecating the public path.
5. Keep a thin compatibility shim in Core for at least one documented deprecation window where practical.
6. Publish migration notes, tests and an explicit removal version. Never silently break downstream imports.
7. Do not transfer or relicense already-published Apache-2.0 code as proprietary. New private implementations must be independently authored or use appropriately licensed code.

No bulk move is authorised by this document. File-level moves require an inventory and tests proving the destination owns the capability.

## Interoperability contract

- The versioned AgentSON schema is the exchange contract, not an internal Python package layout.
- Consumers should accept documented files/streams and preserve source identity and provenance.
- Producers must declare the schema version and any transformation performed.
- Consumers must not infer missing events, timestamps, token counts or provenance.
- Unknown optional fields should be preserved where feasible; unsupported required semantics must fail visibly.
- Core remains independently usable. Platform and Agent Session Insights are optional consumers/producers, not mandatory dependencies.

## Versioning and release policy

Keep version axes independent:

1. **Schema version:** versioned independently (currently v1.2); incompatible format changes require a new schema major and a documented migration path.
2. **Core distribution / CLI:** Semantic Versioning. While the distribution is below 1.0.0, breaking public API or CLI changes require a minor-version increment and clear migration notes; after 1.0.0, use a major-version increment.
3. **Platform services and APIs:** independent SemVer; pin the Core schema/API compatibility range explicitly.
4. **Agent Session Insights:** independent SemVer; publish its tested Core schema range and optional integration requirements.

Before the next Core release, reconcile the current metadata discrepancy: `pyproject.toml` declares `0.1.0`, while the changelog contains `0.2.1`. Do not infer the next release number until the actual published package/tag state is checked.

Every release must include: changelog entry, schema/API compatibility statement, automated tests, migration notes for breaking changes, and a verified built distribution. A schema version does not automatically dictate the Python package version.

## Acceptance criteria for migration

- Core installs and runs offline without Platform.
- Platform can consume Core artefacts without importing private implementation details into Core.
- Agent Session Insights can consume AgentSON files without requiring a Platform account.
- Public tests cover format compatibility, provenance preservation and explicit lossy transformations.
- Private product functionality remains private and has no accidental public build artefacts.
- No already-published Apache-2.0 implementation is represented as proprietary.
