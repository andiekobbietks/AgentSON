# Beta Readiness Plan

**Status:** Alpha. Beta is a release target, not a label change.
**Baseline reviewed:** 2026-12-10
**Target:** A defensible first beta of the open AgentSON core, delivered in small, reviewable increments.

This plan adopts the project-specific alpha/beta contract in [issue #35](https://github.com/andiekobbietks/AgentSON/issues/35). It does not silently broaden or weaken that contract. The public repository remains independently usable; proprietary intelligence, enforcement, hosted services and revenue features remain in `agentson-platform`.

## Beta exit contract

AgentSON may be labelled beta only when all of the following have reproducible evidence:

1. **Canonical format is unambiguous.** The supported document and stream shapes, schema versions, entry vocabularies, compatibility rules and migration behaviour are documented in accepted ADRs. No schema, ontology, example or reader contradicts another.
2. **Validation is enforceable.** The canonical JSON Schema rejects malformed documents and malformed entries. The CLI validates both supported document and JSONL forms with deterministic exit codes and actionable diagnostics.
3. **Ontology and schemas agree.** Each schema version has an explicit vocabulary. The 12 v1.2 primitives are not incorrectly presented as the vocabulary of legacy v1/v1.1 documents.
4. **Core dependency metadata is honest.** Every import used by an installed core path is declared; optional integrations are optional extras with clear installation guidance. Core installation does not pull in platform-only or unrelated dependencies.
5. **Core CLI contract works.** Import, export, validate, search and render are installable and exercised end-to-end. Commands outside the core interchange boundary are extracted, made optional, or have an explicit compatibility/deprecation decision.
6. **The `spec_validation` Gherkin/BDD family passes** against committed synthetic fixtures. The complete 71-scenario suite is not a beta prerequisite, consistent with issue #35.
7. **Release evidence is reproducible.** CI runs the agreed test/type-check/package-build gates on pull requests. Release notes identify exact versions, compatibility changes, known limitations and tested runtime integrations.

A beta claim must link to the passing CI run, test report and release artifact. A green documentation build alone is not release evidence.

## Progressive delivery

### Stage 0 — Baseline and scope lock

- [x] Read the public contributor contract and repository engineering guidance.
- [x] Confirm the public/private boundary against `agentson-platform/AGENTS.md`.
- [x] Confirm the evidence-first workflow against `agentson-ai-native-os/AGENTS.md` and `CONTRIBUTING.md`.
- [x] Record the existing beta definition from issue #35.
- [ ] Reconcile open issue labels with the current default-branch implementation. Several old findings appear to have been partly or fully addressed; close them only after tests reproduce the fix.
- [ ] Capture a clean baseline: test suite, type checker, package build/install, schema validation and latest CI run.

**Boundary:** public repository = open format, schemas, ontology, generic readers/importers/exporters, CLI, validation and interoperability glue. Private repository = proprietary classifiers/prompts, advanced detection, enforcement recipes, deletion automation, cross-tool commercial intelligence, hosted dashboard and billing. Never move private implementation or secrets into the public repository to accelerate beta.

### Stage 1 — Make the format contract authoritative

- [ ] Publish one authoritative ADR set for canonical schema versioning, ontology/version alignment and document-vs-stream separation. Resolve numbering/name collisions between the historical wiki ADRs and `docs/standards/adrs/`.
- [ ] State precisely whether v1.2 is a session document containing entries, a JSONL event stream, or both through separately named schemas. Do not conflate a document schema with a per-line entry schema.
- [ ] Make the canonical schema and flattened/entry schema generated or mechanically checked against one source of truth.
- [ ] Add positive and negative conformance fixtures for every primitive, required field, enum, malformed JSON line, empty file, mixed-version file and invalid ordering rule.
- [ ] Define compatibility guarantees and migration behaviour for v1, v1.1 and v1.2. Preserve source provenance and report information loss explicitly.
- [ ] Add a test that fails if ontology primitives, schema discriminators, generated schemas and examples drift.

**Exit evidence:** accepted ADRs, generated-schema consistency check, conformance tests, and a documented compatibility matrix.

### Stage 2 — Stabilise the public core

- [ ] Make `agentson validate` the authoritative CLI path for both document and stream inputs, with stable exit codes and machine-readable output where appropriate.
- [ ] Keep the core CLI aligned with the interchange responsibility. Resolve the remaining `finetune` command boundary and confirm that archive/push/pull functionality is not required by core.
- [ ] Audit `pyproject.toml` against actual imports and supported install paths. Put MCP/streaming integrations behind optional extras if they are not required by core.
- [ ] Fix and re-run the scoped Pyrefly findings, prioritising null-safety in SQLite readers and correct handling of optional dependencies.
- [ ] Test clean installation from a built wheel in a fresh environment, not only editable installation from the repository.
- [ ] Add regression tests for every bug fixed. Keep unrelated refactors separate.

**Exit evidence:** clean core install, passing core tests, passing scoped type check, working CLI smoke tests and dependency audit output.

### Stage 3 — Prove runtime interoperability

AgentSON is an interchange/evidence format with runtime-specific producers and readers. A reader/collector is not an agent execution runner. Do not describe AgentSON itself as a Claude Code-, Codex- or OpenCode-style execution runtime unless a separately scoped execution engine is actually implemented.

- [ ] Maintain a runtime compatibility matrix for every advertised integration: runtime/version, capture method, supported event types, source fidelity, known omissions, timestamp semantics, privacy risks and fixture provenance.
- [ ] Use sanitised, synthetic or explicitly redistributable fixtures. Never commit raw user sessions, patient data, credentials, private paths or proprietary runtime databases.
- [ ] Test each reader against fixtures captured from the stated runtime version, not only hand-authored examples.
- [ ] Test round-trip and cross-consumer behaviour: producer → AgentSON → validator → independent reader/renderer. State where conversion is lossy.
- [ ] Keep unsupported integrations marked planned or experimental. Do not inflate reader counts into claims of universal compatibility.
- [ ] Keep MedLog/healthcare work research-only. No clinical validation, clinical decision support or regulatory compliance claim is implied by format conformance.

**Exit evidence:** published compatibility matrix, fixture provenance, per-reader conformance results and at least two independently exercised producer/consumer paths.

### Stage 4 — Security, privacy and release discipline

- [ ] Treat all imported sessions as untrusted input. Test malformed, oversized, deeply nested and hostile strings across parsers, CLI and viewer.
- [ ] Ensure renderers escape untrusted content and never execute commands, HTML or code embedded in a session.
- [ ] Document that unsigned records are not cryptographic proof of origin or integrity. Do not call them tamper-evident or audit-grade proof without a separately reviewed mechanism.
- [ ] Audit telemetry and network behaviour. No optional integration may silently transmit session content or usage data.
- [ ] Add dependency and licence review to release checks. Record third-party source, version/commit, licence and modifications before adapting upstream code.
- [ ] Publish a beta changelog, known-limitations list, supported Python versions, installation instructions and rollback/migration guidance.
- [ ] Use semantic versioning consistently. Do not change the package version or PyPI development classifier to beta until the exit contract is met.

**Exit evidence:** security/privacy tests, dependency/licence report, release checklist, reproducible wheel and signed/tagged release provenance where supported.

## Baseline findings from the default branch

These are observations from repository inspection, not claims that CI or tests have passed in this session.

| Area | Observed state | Next action |
|---|---|---|
| Project metadata | `pyproject.toml` still declares version `0.1.0` and Development Status Alpha | Reconcile package version, changelog and release tags before beta |
| Schema | `spec/v1.2.json` has required document fields and entry discriminators; `spec/v1.2-entries.json` provides an entry-level validator | Prove both with conformance tests and document their distinct roles |
| CLI validation | `cmd_validate` and the `validate` subcommand exist | Exercise JSON, JSONL, directory, malformed and invalid-input behaviour |
| Dependencies | `jsonschema` is declared; `stream/lib/mcp_adapter.py` imports `mcp_use`, which is not declared in the inspected project metadata | Decide optional-extra vs removal, then verify clean installs |
| CLI scope | `finetune` remains registered in `cli/main.py` | Resolve against ADR-013 and the core/downstream boundary |
| Type checking | Open issue #44 records 11 scoped Pyrefly findings; no `pyrefly.toml` was present on the inspected default branch | Reproduce findings on current HEAD, add a checked-in scoped config and fix confirmed defects |
| Ontology/ADR | Issue #38 and #40 remain open; historical ADR numbering differs between wiki and `docs/standards/adrs/` | Resolve vocabulary by schema version and publish one discoverable accepted decision trail |
| BDD | Issue #41 records an incomplete Gherkin suite | Implement the `spec_validation` family first, as required by #35 |

### Issue reconciliation queue

The following issues must be checked against current code and tests before they are closed or retained as blockers:

- [#26](https://github.com/andiekobbietks/AgentSON/issues/26) — core CLI scope.
- [#27](https://github.com/andiekobbietks/AgentSON/issues/27) — superseded by #38; close or link as superseded after confirming.
- [#28](https://github.com/andiekobbietks/AgentSON/issues/28) — validate command appears implemented.
- [#36](https://github.com/andiekobbietks/AgentSON/issues/36) — schema enforcement appears materially improved; reproduce the original counterexample.
- [#37](https://github.com/andiekobbietks/AgentSON/issues/37) — canonical schema decision and migration documentation.
- [#38](https://github.com/andiekobbietks/AgentSON/issues/38) — ontology/schema vocabulary reconciliation.
- [#39](https://github.com/andiekobbietks/AgentSON/issues/39) — dependency inversion; `jsonschema` now appears declared, but audit all imports.
- [#40](https://github.com/andiekobbietks/AgentSON/issues/40) — ADR coverage for v1.2.
- [#41](https://github.com/andiekobbietks/AgentSON/issues/41) — executable BDD coverage.
- [#43](https://github.com/andiekobbietks/AgentSON/issues/43) — undeclared MCP dependency.
- [#44](https://github.com/andiekobbietks/AgentSON/issues/44) — scoped Pyrefly findings.

## Definition of done for the beta pull request

- [ ] All beta-blocking issues are closed with linked commits/tests, or explicitly re-scoped through an accepted ADR.
- [ ] The issue #35 exit contract is satisfied.
- [ ] CI passes on the proposed release commit.
- [ ] A clean wheel install and CLI smoke test pass in a fresh environment.
- [ ] Compatibility, privacy, security and known limitations are published.
- [ ] Version metadata, changelog, tag and release artifact agree.
- [ ] Maintainer review confirms that no unsupported capability or compliance claim has slipped into the README.

**Release rule:** if evidence is missing, the item remains open and the project remains Alpha. The schedule can be aggressive; the claims must remain accurate.
