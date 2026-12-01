# ADR-018: AgentSON Core and Platform product boundary

- **Status:** Accepted
- **Date:** 2026-12-01
- **Decision owners:** AgentSON maintainer
- **Related:** ADR-015, ADR-016, ADR-017; `docs/architecture/repository-boundaries.md`

## Context

AgentSON has a public Apache-2.0 repository containing the portable format, readers, CLI and some higher-level session analysis utilities. A private `agentson-platform` repository already exists and contains a commercial Data Rights Intelligence direction, including advanced classification, enforcement, deletion workflows and SaaS concerns. Agent Session Insights is also a separate public product focused on offline reports.

The existing code placement does not, by itself, define the long-term product boundary. A rushed repository split risks breaking imports and CLI commands, duplicating capabilities, or treating already-published Apache-2.0 code as proprietary.

## Decision

1. The public `AgentSON` repository is the canonical implementation of **AgentSON Core**.
2. Core owns the open interchange format, schemas, provenance, validators, readers/adapters, generic local tools and offline CLI.
3. The private `agentson-platform` repository remains the commercial Platform layer. Its existing Data Rights Intelligence product remains part of that Platform rather than being removed or merged into Core.
4. Proprietary intelligence, private prompts/rules, hosted identity, billing, customer workflows and enforcement services remain private.
5. Agent Session Insights remains an independent consumer of portable evidence and must not require Platform.
6. Existing public code is not moved wholesale. A module-by-module inventory, compatibility plan, tests and release notes are required before extraction or deprecation.
7. Schema, Core distribution, Platform API and Agent Session Insights versions evolve independently under the policy in `repository-boundaries.md`.

## Consequences

- Core remains independently useful and can support competing implementations.
- Platform may build commercial value on top of an open, stable interchange contract.
- Data Rights Intelligence retains its existing product investment and proprietary roadmap.
- Some current public package paths may be transitional. Their future disposition must be decided by inventory, not by directory name alone.
- The package metadata/changelog version discrepancy must be reconciled before selecting the next Core release.
- Compatibility shims and a documented deprecation window are preferred over abrupt removals.

## Rejected alternatives

- **Put all functionality in Core:** weakens the commercial boundary and risks coupling the open standard to one vendor's hosted product.
- **Move every `agentson_platform` module to the private repository immediately:** breaks consumers and may misclassify generic or already-published Apache-2.0 code.
- **Fold Agent Session Insights into Platform:** removes a valuable independent/offline consumer and creates unnecessary product coupling.
- **Rename the public repository immediately:** adds migration cost without improving the technical boundary; retain the current repository name.

## Validation

The decision is considered implemented only when the repository inventory, compatibility tests, migration notes and independent-install checks pass. This ADR records the target architecture; it does not claim that code extraction is complete.
