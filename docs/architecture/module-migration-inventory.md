# AgentSON module migration inventory

**Status:** Initial repository-backed inventory; not a completed code migration  
**Date:** 2026-12-01  
**Source branch reviewed:** master at the time this inventory was prepared

This inventory prevents a mistaken bulk move based only on the agentson_platform directory name. All code already published in the public Apache-2.0 repository remains Apache-2.0. A private successor may be developed separately, but existing public code cannot be made proprietary by moving or copying it.

## Current public modules

| Module / surface | Observed responsibility | Target disposition | Migration action |
|---|---|---|---|
| agentson_platform/digest.py | ComplianceDigest, Finding and ToolSummary data structures / serialisation | Public Core contract, if confirmed generic | Keep public; document/version the digest independently from the AgentSON session schema |
| agentson_platform/crawler.py | Reads local session stores through Core readers and flattens text for scanning | Public local adapter / legacy scan utility | Keep existing Apache implementation; do not make it a Platform dependency |
| agentson_platform/tool_registry.py | Runtime path detection and registry | Public adapter utility | Keep generic path detection public; test path safety and per-runtime coverage |
| agentson_platform/classifier.py | Tier 1 rules for PII, secrets, telemetry, paths and URLs | Public legacy/basic classifier | Keep already-published implementation public; advanced private classifiers must be independently developed |
| agentson_platform/classifier_slm.py | Local-runtime probe and rules fallback; currently does not perform inference | Public legacy stub or deprecate | Do not represent as a working SLM integration; retain accurate fallback semantics |
| agentson_platform/report.py | Generic Markdown/JSON scan report rendering | Public generic renderer | Keep generic output and report contracts public |
| agentson_platform/scan.py | Crawl → classify → digest → report orchestration | Public local scan workflow / legacy product utility | Keep existing command functional; do not imply it is the hosted Platform implementation |
| agentson_platform/structure.py | Local graph, entity/relation CSV and training export from .agentson streams | Public optional local utility pending contract review | Keep public as published; validate malformed input and document its own output schema |
| agentson_platform/server.py | Local HTTP preview and digest/evidence routes | Public local preview utility pending security review | Keep distinct from hosted Platform dashboard; audit path access, binding, request handling and exposure before recommending network use |
| agentson_platform/netdoctor.py | DNS/TCP/TLS/HTTP diagnostics and offline check | Public generic diagnostic utility | Keep public; explicit network probes must remain opt-in |
| agentson_platform/dev_serve.py | Development reload supervisor for local server | Public development utility | Keep or retire based on usage; not a hosted product service |
| cli/main.py platform subcommands | Entrypoints for scan/detect/serve/structure | Public CLI compatibility surface | Preserve commands; deprecate only with release notes and a replacement path |
| cli/licensing.py | Local premium-feature licence gate | Public code already published | Do not move/relicense; review whether the current commercial gate is still wanted |
| cli/grc_export.py | GRC export pipeline referencing scan digest | Public export utility | Keep public; define its output contract and avoid implying certification |
| cli/help_system.py | User-facing platform command help | Public CLI surface | Update only when command behaviour changes |

The list above is based on source files confirmed during this review. It is not an exhaustive file-system listing.

## Private Platform modules

The private repository already declares product modules for classifier/, injection/, deletion/, correlation/, reconstruct/, supabase/ and stripe/. These remain in AgentSON Platform as the Data Rights Intelligence product layer. The repository's own development status distinguishes planned work from completed work; do not treat a directory or roadmap entry as proof that a capability is implemented.

The private package currently declares a dependency on agentson>=0.1.0. Keep this dependency at the public package boundary. Avoid importing public agentson_platform internals as a long-term API unless that interface is separately documented and tested.

## Important architectural correction

The current public agentson_platform package is not a clean proxy for the future private Platform. It mixes:
- reusable local utilities and output structures;
- a Data Rights scanning workflow;
- premium-gated CLI features and local preview functionality.

Because this code is already public under Apache-2.0, the correct strategy is separation by new interfaces and explicit ownership, not moving the whole directory to the private repository.

The future Platform may reuse the open file/schema and generic digest contracts. It must not depend on private modifications to public Core, and Core must not require the hosted Platform.

## Required next steps before code movement

1. Enumerate the complete package tree and all imports of agentson_platform.* across the public repo, tests, docs, workflows and private repo.
2. Record public CLI behaviour and downstream import compatibility.
3. Define a stable public package/API for the portable session format separately from the legacy Data Rights scan package.
4. Add fixtures and tests for the digest schema, source provenance, malformed streams and lossy conversion.
5. Audit local server routes and filesystem access before any network-facing use.
6. Reconcile Core's distribution version metadata with published PyPI versions and Git tags; current source metadata and changelog do not agree.
7. Only then propose package extraction, shims or deprecation in a separate implementation PR.

## Non-goals

- No code is moved by this inventory.
- No Apache-2.0 code is reclassified as proprietary.
- No existing CLI command is removed.
- No claim is made that the private classifier, injection, deletion or SaaS modules are complete.
