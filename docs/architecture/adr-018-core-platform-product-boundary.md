# ADR-018: Define AgentSON Core as an independent open implementation

- **Status:** Accepted
- **Date:** 2026-12-01
- **Decision owner:** AgentSON maintainer

## Context

AgentSON needs a clear public technical boundary so that its portable interchange format remains useful across runtimes, tools and independent implementations. The repository contains both foundational format components and higher-level utilities. Directory names alone are not a reliable guide to long-term API ownership.

## Decision

1. This repository is the canonical public implementation of AgentSON Core.
2. Core owns the open interchange format, schemas, provenance semantics, validators, readers/adapters, generic local tools and offline CLI.
3. The versioned file/schema contract, rather than private package layout, is the interoperability boundary.
4. Existing public code and its licence history remain intact. Public code is not made proprietary by moving or copying it.
5. Public import paths and CLI behaviour are compatibility surfaces; changes require tests, release notes and a documented deprecation path where appropriate.
6. Schema, distribution and downstream-consumer versions evolve independently.

## Consequences

- Independent implementations can consume and produce AgentSON artefacts without adopting this repository's internal package layout.
- Core remains useful without a hosted service or network dependency for basic local workflows.
- Some existing utilities may be reviewed over time, but no bulk extraction or removal is implied by this decision.
- The package metadata/changelog discrepancy must be reconciled against actual tags and published distributions before the next release.

## Rejected alternatives

- Making the file format depend on one implementation's internal Python modules.
- Breaking existing import paths or CLI commands without a compatibility window.
- Treating a directory name as sufficient evidence that a module should be removed or moved.

## Validation

This decision is validated through public conformance fixtures, offline-install checks, compatibility tests and accurate release documentation. It does not claim that future refactoring or downstream integrations are complete.
