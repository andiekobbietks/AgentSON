# AgentSON Beta Readiness

**Current release stage:** Alpha / pre-release  
**Assessment baseline:** 2026-12-10  
**Integration branch:** `feat/jsonl-reader-conformance` (PR #62)  
**Release authority:** [Beta criteria issue #35](https://github.com/andiekobbietks/AgentSON/issues/35)

This plan is written against the integration branch, not the default branch. Changes on PR #62 are not released or available to default-branch users until reviewed and merged. Beta is an evidence-backed release state, not a README or package-classifier edit.

## Beta exit contract

The first beta of AgentSON Core is ready only when all required gates below have reproducible evidence:

1. **Format contract:** v1.2 JSONL is the canonical interchange wire format. The first event is `stream-meta`; each subsequent line is a v1.2 event. `spec/v1.2-entries.json` validates events. `spec/v1.2.json` validates the materialised session-envelope representation; it is not the JSONL stream schema. Legacy v1/v1.1 representations remain clearly identified.
2. **Schema and ontology:** accepted ADRs, versioned vocabulary, generated-schema consistency and compatibility rules agree. The 12 primitive claim applies to v1.2, not retroactively to legacy versions.
3. **Validation:** `agentson validate` validates JSONL entries and materialised JSON documents against their respective schemas, rejects malformed/empty input, provides deterministic non-zero failure status and actionable diagnostics.
4. **BDD minimum:** the `spec_validation` Gherkin family passes in CI against committed synthetic fixtures. The remaining historical Gherkin families are follow-on work, not part of the minimum in #35.
5. **Packaging and CI:** tests run across supported Python versions; dependency consistency passes; wheel and source distributions build; both schemas are included; an installed-wheel smoke test works outside the source checkout.
6. **Dependency boundary:** core dependencies are declared and minimal. Optional integrations do not install themselves or silently add network behaviour. MCP tooling remains an experimental, separately provisioned source-checkout adapter, not a core dependency.
7. **Reader interoperability:** each advertised reader has source-versioned fixtures, conformance results, provenance and documented unsupported/lossy fields. A reader count is not evidence of universal interoperability.
8. **Security and privacy:** imported traces are untrusted; sensitive fixtures are synthetic or explicitly sanitised; redaction limitations are explicit; no unsupported tamper-evidence, audit-grade, clinical or regulatory-compliance claims are made.
9. **Product boundary:** the public Core remains independently usable. Platform services, proprietary detection/enforcement and hosted commercial features remain outside the open format/core contract.
10. **Release discipline:** version metadata, changelog, tag, wheel and release notes agree. The beta release links to the exact CI evidence and states supported runtimes and known limitations.

## Current evidence on the integration branch

| Area | Branch evidence | Remaining work |
|---|---|---|
| Canonical format | README, ADR references and status record state v1.2 JSONL as canonical; document envelope is a compatibility/materialised form | Reconcile any remaining ADR numbering or wiki/document duplication; re-check ADR-024 is not treated as accepted |
| Schema validation | `cmd_validate` uses the document and entry schemas, a format checker, one-event JSONL detection and non-zero failure status | Keep regression coverage and verify final CI after branch updates |
| Schema consistency | Tests compare ontology/schema enums and generated entry-schema output | Confirm legacy v1/v1.1 compatibility is described without conflating their vocabularies with v1.2 |
| BDD | This branch now includes a six-scenario `spec_validation` feature and synthetic JSON/JSONL fixtures | Require the updated four-version CI matrix to pass on the final PR head |
| CI and packaging | Existing workflow tests Python 3.9–3.12, checks dependencies, builds wheel/sdist, verifies schema inclusion and smoke-tests the installed wheel | Re-run on final head; retain artifacts and exact run link |
| Readers | PR #62 adds reader conformance guidance, synthetic fixtures and provenance/fidelity notes | Do not claim source coverage beyond the tested fixtures; collect permissioned native samples where needed |
| MCP adapter | This branch removes runtime auto-install, lazy-loads the client and defaults its documented telemetry setting off; adapter remains experimental and un-packaged | Verify the separate Python 3.11/3.12 compatibility workflow; no live Chrome server conformance is claimed |
| Public/private boundary | README and product documentation describe Core/Platform separation | Audit `agentson_platform*` and `agentson_mcp*` package inclusion and CLI exposure against the boundary decision |
| CLI scope | `push`/`pull` are removed; `finetune` remains under the proposed ADR-013 scope discussion | Maintainer decision required on whether `finetune` remains optional or moves to a downstream extension |
| Type checking | This branch now adds a core-scoped `pyrefly.toml` and a Python 3.12 CI check; issue #44 records historical findings | Final type-check run is pending; reproduce current errors and resolve confirmed defects before beta |
| Release metadata | Project metadata still declares version `0.1.0` and Alpha | Reconcile with changelog/release history before choosing a beta version; do not change the classifier early |

## Required next sequence

### 1. Finish integration branch review

- [ ] Review the complete PR #62 diff and all current review threads against the latest head.
- [ ] Re-run CI on the final PR head, including the six Gherkin scenarios, Python matrix, dependency check, package build, schema packaging and installed-wheel smoke test.
- [ ] Resolve any merge conflicts against current `master`; do not assume historical CI evidence applies to the final head.
- [ ] Update `STATUS.md` with the exact verified head SHA and current open PR queue.

### 2. Close the remaining beta blockers

- [ ] Reconcile the accepted schema/ontology ADRs with the checked-in standards directory and historical wiki source.
- [ ] Decide and implement the public Core versus Platform package/CLI boundary.
- [ ] Resolve ADR-013's remaining `finetune` scope decision with a compatibility/deprecation note.
- [ ] Re-run Pyrefly and address confirmed null-safety/type errors.
- [ ] Reconcile package version, changelog, tag and distribution metadata.

### 3. Release candidate

- [ ] Build wheel and sdist from the exact proposed tag.
- [ ] Install the wheel in a clean environment outside the repository.
- [ ] Run the CLI smoke tests and schema validation against the release fixtures.
- [ ] Publish a beta release note with exact tested Python/runtime versions, known omissions, data-handling warnings and rollback guidance.
- [ ] Keep the Alpha label until every required gate has evidence.

## Capability language

AgentSON currently provides a format, readers/importers, exporters, validators and inspection/continuation tooling at different maturity levels. A reader or collector is not an agent execution runner. AgentSON is not itself a Claude Code-, Codex- or OpenCode-style execution runtime. Cross-harness continuation, lossless conversion, complete capture and production-grade interoperability must be claimed only where specific evidence supports them.

## Governance

Follow SOP-015 and SOP-016. The WIP limit is three open PRs. Do not create another branch or PR while the queue is at the limit; work in the existing integration PR or ask the maintainer to explicitly flex the limit. Re-read `STATUS.md` before each GitHub action and update it at the end of the session.
