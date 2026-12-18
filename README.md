# AgentSON

**Canonical schema:** v1.2 (2026-10-23)

**Project status:** Alpha, pre-release software. Reader, CLI and capture support varies by runtime and release. Check the implementation, tests and release notes before relying on a capability.

**Open format:** AgentSON is independently usable and does not require a particular provider or hosted environment.

> *'Cause This is Exactly What Happens When an Agent + JSON Have a SON!*

```text
 ______                         __    ____    _____   __  __     
/\  _  \                       /\ \__/\  _`\ /\  __`\/\ \/\ \    
\ \ \L\ \     __      __    ___\ \ ,_\ \,\L\_\ \ \/\ \ \ `\\ \   
 \ \  __ \  /'_ `\  /'__`\/' _ `\ \ \/\/_\__ \\ \ \ \ \ \ , ` \  
  \ \ \/\ \/\ \L\ \/\  __//\ \/\ \ \ \_ /\ \L\ \ \ \_\ \ \ \`\ \ 
   \ \_\ \_\ \____ \ \____\ \_\ \_\ \__\\ `\____\ \_____\ \_\ \_\
    \/_/\/_/\/___L\ \/____/\/_/\/_/\/__/ \/_____/\/_____/\/_/\/_/
              /\____/                                            
              \_/__/                                             
```

> ⚠️ **Alpha, pre-release software.** This is not production-ready. Interfaces, the file format, and CLI commands can change without notice between versions. Known open design questions and gaps are tracked publicly at [github.com/andiekobbietks/AgentSON/issues](https://github.com/andiekobbietks/AgentSON/issues) — check there before depending on this for anything you can't afford to break. If you find a security issue, please open an issue or contact the maintainer directly rather than assuming it's already known.

**Preserve the operational life of an AI agent, independently of the runtime that hosted it.**

[![PyPI version](https://img.shields.io/pypi/v/agentson.svg)](https://pypi.org/project/agentson/)
[![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/pypi/pyversions/agentson.svg)](https://pypi.org/project/agentson/)
[![CI](https://github.com/andiekobbietks/AgentSON/actions/workflows/ci.yml/badge.svg)](https://github.com/andiekobbietks/AgentSON/actions)

> Portable execution records for AI-agent workflows.


## Project dashboard

The sections below expose the project's product definition, engineering decisions, delivery workflow and release evidence directly from this README. They are expandable so contributors can inspect the detail without making the main project overview unwieldy.

<details>
<summary><strong>Product definition and delivery methodology</strong> — briefs, PRDs, epics, stories and acceptance criteria</summary>

AgentSON uses an evidence-led workflow to connect product intent to implementation.

- [GitHub Projects](https://github.com/andiekobbietks/AgentSON/projects) — prioritised work and delivery tracking.
- [Open issues](https://github.com/andiekobbietks/AgentSON/issues) — requirements, defects, investigations and release blockers.
- [Project charter](PROJECT_CHARTER.md) — purpose, scope and project status vocabulary.
- [Contributing guide](CONTRIBUTING.md) — contribution, schema-change and pull-request expectations.
- [Roadmap](ROADMAP.md) — planned priorities; roadmap entries are not claims of completed functionality.

A work item should identify the user or problem, expected outcome, scope, exclusions, dependencies and risks. Implementation stories should carry testable acceptance criteria and identify the evidence required to close them. Spikes should be time-boxed and end with a documented decision.

</details>

<details>
<summary><strong>Beta readiness and release gates</strong> — current status, criteria and release evidence</summary>

**Current published status on the default branch: Alpha / pre-release.** A beta release has not been declared.

- [Release-readiness PR #82](https://github.com/andiekobbietks/AgentSON/pull/82) — previous evidence-led beta-readiness work; inspect its merge status and current applicability before treating its contents as authoritative.
- [Beta-blocking issues](https://github.com/andiekobbietks/AgentSON/issues?q=is%3Aissue+is%3Aopen+label%3Ablocks%3Abeta) — live list of issues labelled `blocks:beta`.
- [All open issues](https://github.com/andiekobbietks/AgentSON/issues?q=is%3Aissue+is%3Aopen) — current backlog.
- [All releases](https://github.com/andiekobbietks/AgentSON/releases) — published release history.
- [All tags](https://github.com/andiekobbietks/AgentSON/tags) — version tags.

A beta claim requires evidence from the exact release candidate commit: schema and JSONL conformance, reader/import/export fidelity within documented support, integrity and provenance behaviour, privacy controls, CLI and packaging checks, supported Python versions, documentation accuracy, and usable PWA/browser workflows. Historical CI results do not establish that a newer commit passes.

</details>

<details>
<summary><strong>Active integration work and pull requests</strong> — review implementation before relying on it</summary>

These links are live GitHub views. PR state and mergeability can change; a PR is not part of the default branch until merged.

- [PR #62 — JSONL reader conformance and integration work](https://github.com/andiekobbietks/AgentSON/pull/62) — large integration effort touching schema conformance, provenance, security, packaging and CI. Its mergeability and current checks must be resolved before its changes are treated as delivered.
- [PR #72](https://github.com/andiekobbietks/AgentSON/pull/72)
- [PR #75](https://github.com/andiekobbietks/AgentSON/pull/75)
- [PR #87](https://github.com/andiekobbietks/AgentSON/pull/87)
- [PR #88](https://github.com/andiekobbietks/AgentSON/pull/88)
- [All open pull requests](https://github.com/andiekobbietks/AgentSON/pulls)

</details>

<details>
<summary><strong>Beta readiness work branch</strong> — audit and remediation workspace</summary>

The baseline-audit workspace is [`beta/0.2.0-readiness`](https://github.com/andiekobbietks/AgentSON/tree/beta/0.2.0-readiness).

It is intended to reconcile existing beta criteria, issues, pull requests and implementation evidence before adding changes. It does not change the default branch, publish a release or establish beta readiness by itself.

- [Browse the branch](https://github.com/andiekobbietks/AgentSON/tree/beta/0.2.0-readiness)
- [Compare the branch with master](https://github.com/andiekobbietks/AgentSON/compare/master...beta/0.2.0-readiness)
- [Branch commit history](https://github.com/andiekobbietks/AgentSON/commits/beta/0.2.0-readiness)

</details>

<details>
<summary><strong>Architecture decisions and engineering procedures</strong> — the rationale behind implementation</summary>

- [Architecture decision records](docs/standards/adrs/) — project-level architecture history.
- [ADR-015: canonical schema](spec/ADR-015-canonical-schema.md) — schema authority and canonical representation.
- [ADR-016: ontology and enum reconciliation](spec/ADR-016-ontology-enum-reconciliation.md) — vocabulary consistency.
- [ADR-017: Core versus streaming separation](spec/ADR-017-core-vs-streaming.md) — boundary between canonical records and streaming concerns.
- [ADR-022: reader and ontology reconciliation](spec/ADR-022-reconciling-readers-with-ontology.md) — reader alignment.
- [Engineering standards](docs/standards/README.md) — shared engineering conventions.
- [Security policy](SECURITY.md) — responsible vulnerability reporting.

Procedures and decisions on unmerged branches or pull requests are proposals until accepted into the default branch. Always check the source file's branch and review status.

</details>

<details>
<summary><strong>Automation, tests and verification</strong> — inspect what runs and what it proves</summary>

- [GitHub Actions](https://github.com/andiekobbietks/AgentSON/actions) — workflow runs and their commit-specific outcomes.
- [CI workflow](.github/workflows/ci.yml) — automated checks configured in the repository.
- [Test suite](tests/) — automated tests and synthetic fixtures.
- [Schema directory](spec/) — versioned schemas and specification artefacts.
- [Reader implementations](readers/) — source-specific adapters.
- [Importers](importers/) and [exporters](exporters/) — interchange paths.
- [PWA viewer](docs/viewer/) and [offline PWA](pwa/) — browser-facing inspection interfaces.

A green workflow only proves the checks that actually ran. It does not, by itself, prove complete source capture, lossless conversion, clinical suitability, legal compliance or production readiness. Browser acceptance checks should exercise rendered pages at desktop and narrow mobile widths, including cookie overlays, navigation, keyboard access and primary user journeys where those features exist.

</details>

<details>
<summary><strong>Healthcare provenance, synthetic examples and MedLog context</strong> — domain scope and safeguards</summary>

- [Libre reader](readers/libre.py) — supported FreeStyle Libre CSV ingestion.
- [Synthetic examples](examples/) — fixtures for demonstrations and tests.
- [MedLog interoperability context](https://medlogprotocol.ai/) — related clinical-workflow provenance work.

AgentSON records technical agent execution and source provenance. It is not a clinical record system, diagnostic device or proof of healthcare regulatory compliance. Use synthetic data in public fixtures; never commit identifiable patient records, raw health exports, credentials or confidential traces.

</details>

<details>
<summary><strong>Repository governance and contribution</strong> — how changes are proposed and reviewed</summary>

- [Contributing](CONTRIBUTING.md)
- [Security policy](SECURITY.md)
- [Code of Conduct](CODE_OF_CONDUCT.md)
- [Support](SUPPORT.md)
- [Project charter](PROJECT_CHARTER.md)
- [Changelog](CHANGELOG.md)
- [Citation metadata](CITATION.cff)

Changes should be reviewable, tested against their stated acceptance criteria and accompanied by evidence. Do not infer that a feature is supported solely because it appears in a roadmap, README diagram, issue or unmerged pull request.

</details>

---

## Why I started AgentSON

I started AgentSON because I did not want valuable AI-agent execution history to remain trapped in the database, logs or interface of whichever runtime happened to create it. When a tool changes, disappears or cannot expose its records, the context needed to understand, reproduce or continue previous work can disappear with it.

My aim is to provide a portable, structured way to preserve that history. I want the same format to work across coding agents, multi-agent workflows, automation and research, while keeping the source provenance visible, making transformations explicit, and leaving records usable independently of the runtime that produced them.

There is also a wider data-governance context. GDPR Article 20 provides a right to data portability in defined circumstances, and the EU AI Act establishes transparency and record-keeping obligations for certain AI systems. I see AgentSON as an open technical format that may support relevant workflows, not as a legal-compliance mechanism or a substitute for the obligations of controllers, providers or deployers.

## Healthcare data provenance: the Libre CGM work and the MedLog connection

The healthcare thread in AgentSON did not begin as a retrospective comparison with MedLog. It was already part of the project's early practical work in July 2026, when I explored how continuous glucose-monitoring data could be read, structured, analysed and retained with its provenance.

### From FreeStyle Libre 2 data to structured records

The original work documented a workflow for reading a FreeStyle Libre 2 reader over USB, extracting its sensor-history CSV with Python tooling, and processing the resulting timestamped glucose readings. The initial v0.1 repository history includes the Libre reader, a sensor-reading procedure and diabetes-monitoring user stories. Those historical commits are preserved as project provenance:

- [AgentSON v0.1 origin commit (5 July 2026): Libre reader, SOP and diabetes-monitoring work](https://github.com/andiekobbietks/AgentSON/commit/d5d0e85bf28153899e5db482b9f8a69375e7e27e)
- [Libre reader and v1.2 conformance work](https://github.com/andiekobbietks/AgentSON/commit/029b99af270f1261892a5bcfb9a0ed15454fb10a)
- [Libre time-series export and related follow-on work](https://github.com/andiekobbietks/AgentSON/commit/5d14c6854a9c33684357483c982e517f692a913e)
- [Current Libre CSV reader](readers/libre.py)

The Python reader turns supported Libre CSV rows into AgentSON v1.2 `observation` entries. It preserves the reading timestamp, value and unit, distinguishes CGM readings from scans, records the source and retains the original local timestamp basis instead of silently treating a timezone-naive timestamp as UTC. It also derives summary measures such as average, minimum and maximum glucose, time in range, and low/high proportions using the reader's documented thresholds.

The follow-on work added a time-series export path that extracts timestamped numeric observations into CSV or JSONL for downstream time-series experimentation, including workflows involving GlucoFM and Chronos. The important architectural point is not that AgentSON is a glucose-monitoring product or a clinical decision system. It is that device-derived observations can be represented alongside the agent session and its processing steps, with the source, transformation and timestamp context retained.

### Why this connects to MedLog

This practical CGM work exposed a broader question: a reading does not stop being sensitive when it moves from a device export into a Python script, an analytics pipeline, an AI prompt, a training dataset or another service. To understand a consequential AI interaction, it matters which information was supplied, how it was transformed, what the model and tools did with it, who reviewed the result, and what happened afterwards.

That is where the MedLog research creates a meaningful point of convergence:

- **AgentSON** records the technical execution path: supported agent events, observations, tool calls, transformations and outputs.
- **MedLog** records medical-AI interactions in their clinical workflow, including context and what follows.
- **A future bridge** could correlate the two views, so a device observation and its provenance can be followed through agent execution and related medical-AI workflow events.

This also connects with the blood-pressure and medication-adjustment scenario explored in the project's data-governance thinking: provenance, control over secondary use of sensitive information, and escalation of decisions that require clinical judgement. The common concern is not just what a model answered, but what information it used and what happened to that information afterwards.

> **AgentSON records how the agent executed. MedLog records how medical AI interacted with the clinical workflow and what followed.**

The relationship is an independently developed architectural convergence and an opportunity to explore interoperability. It is **not** a claim that MedLog has adopted AgentSON, that an AgentSON–MedLog adapter already exists, or that either project has clinically validated the other's implementation.

### Privacy, safety and scope

The historical repository contains early research artefacts and commit history. This README describes the technical work without republishing identifiable patient details or raw health readings. Do not commit real sensor exports, patient records, credentials or other sensitive health information as examples. Use synthetic data for tests and demonstrations. AgentSON's records and summaries are not medical advice, a diagnostic device, a treatment recommendation or a substitute for clinical review. Device access, data processing, consent, retention and downstream sharing require appropriate technical, clinical and legal safeguards.

---

## The Problem

AI-agent runtimes store execution history in different formats and systems. Export capabilities and available detail vary, making it difficult to inspect, preserve or move records between tools.

## The Solution

AgentSON provides a structured representation for supported execution events, including prompts, actions, observations, tool outputs and outcomes. The format is designed to preserve source provenance and make transformations explicit.

```
┌───────────────────────────────────────────────────────────────────┐
│                  Agent Runtime Layer (producers)                   │
├───────────────────────────────────────────────────────────────────┤
│  ┌─────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌─────────┐ │
│  │ OpenClaw│ │ClaudeCode│ │  Cursor  │ │ opencode │ │LangGraph│ │
│  └────┬────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬────┘ │
│  ┌────┴────┐ ┌────┴─────┐ ┌────┴─────┐ ┌────┴─────┐ ┌────┴────┐ │
│  │ CrewAI  │ │ AutoGen  │ │ OpenAI   │ │  Gemini  │ │  Cline  │ │
│  │         │ │          │ │ Agents   │ │   CLI    │ │  Aider  │ │
│  └────┬────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬────┘ │
│       │           │            │           │             │       │
│       ▼           ▼            ▼           ▼             ▼       │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │                   .AgentSON Files (Open Spec)               │ │
│  │               Portable, vendor-neutral, file-based          │ │
│  └───────────────────────────┬─────────────────────────────────┘ │
│                              │                                    │
│               ┌──────────────┼──────────────┐                   │
│               ▼              ▼              ▼                   │
│  ┌─────────────────┐ ┌──────────────┐ ┌──────────────────┐    │
│  │   Local CLI     │ │ Optional adapter │ │  Web Viewer      │    │
│  │  (search/replay)│ │  (optional)  │ │  (shared replay) │    │
│  └─────────────────┘ └──────────────┘ └──────────────────┘    │
│                                                                   │
└───────────────────────────────────────────────────────────────────┘
```

---

## Compatibility

AgentSON uses adapters to convert supported runtime records into a common representation. Reader availability and fidelity vary by source tool and version. Consult the [readers directory](readers/), the relevant tests and the release notes for current support.

A reader being present does not imply that every event, field or private runtime detail can be captured. Check documented limitations before relying on an export.

---

## Design Goals

- **Portability:** keep execution records usable independently of the runtime that produced them.
- **Provenance:** retain source identifiers and distinguish observed, inferred and transformed information.
- **Interoperability:** use adapters to map different runtime records into a shared representation.
- **Inspectability:** support local validation, search and review of supported records.
- **Privacy:** treat prompts, tool arguments, outputs and environment metadata as potentially sensitive.

AgentSON is a technical interchange format. It does not guarantee complete capture, lossless conversion, legal compliance or suitability for a particular operational purpose.

## Regulatory Context

Some legal and organisational frameworks require data portability or event record-keeping in defined circumstances. Applicability depends on the data, system, organisational role and legal context. AgentSON may support technical workflows involving export, inspection and provenance, but using the format does not fulfil a legal obligation or establish compliance by itself.

---

## Quick Start

```bash
# Install
pip install agentson

# List sessions
agentson list --tool opencode

# Export a session
agentson export --tool opencode --session ses_xxx --output ./sessions/

# Fine-tuning export (Unsloth format)
agentson finetune *.AgentSON --format unsloth --output training.jsonl

# Search across sessions
agentson search "nightscout" --tool opencode

# Render as Markdown
agentson render session.AgentSON --format md

# Validate against the canonical schema
agentson validate ./sessions/
```

---

## Schema (v1.2 — canonical)

> v1 and v1.1 are deprecated. v1.2 is the canonical schema
> (`spec/v1.2.json`); individual entries validate against
> `spec/v1.2-entries.json`.

```json
{
  "$schema": "https://agentson.dev/schema/v1.2.json",
  "id": "session-2026-07-04-001",
  "task": "Fix the authentication bug in the login flow",
  "outcome": "success",
  "tool": {"name": "opencode", "session_id": "ses_xxx"},
  "agent": {"name": "mimo-v2.5-free", "provider": "opencode"},
  "entries": [
    {"type": "user-query", "text": "Fix the auth bug"},
    {"type": "thought", "text": "Looking at the auth module..."},
    {"type": "action", "tool": "bash", "code": "grep -r 'auth' src/", "tool_call_id": "tc_001"},
    {"type": "observation", "text": "Found 3 files", "correlation_id": "tc_001"},
    {"type": "answer", "text": "Fixed the null check in auth.py"}
  ]
}
```

### Entry Types

| Type | Description |
|------|-------------|
| `stream-meta` | Session header; first entry of a JSONL stream |
| `user-query` | User's input or question |
| `thought` | Agent's reasoning |
| `action` | Tool execution (code + output) |
| `observation` | Reading from a tool, user, system or sensor |
| `answer` | Agent's response |
| `side-effect` | File change or state mutation |
| `user-feedback` | User's reaction or correction |
| `system-event` | Runtime or system signal |
| `capabilities` | What the agent can do |
| `handoff` | Transfer of control between agents |
| `presence` | An agent joining or leaving |

---

## Fine-Tuning Export

```bash
# Unsloth/ShareGPT format (for LLaMA, Mistral, etc.)
agentson finetune *.AgentSON --format unsloth --output train.jsonl

# Olive format (Microsoft Olive pipeline)
agentson finetune *.AgentSON --format olive --output train.jsonl
```

Example output:
```json
{
  "conversations": [
    {"from": "human", "value": "How do I fix the auth bug?"},
    {"from": "gpt", "value": "I'll look at the auth module..."}
  ],
  "source": "opencode",
  "session_id": "ses_xxx"
}
```

---

## PWA Viewer

Open `pwa/index.html` in a browser, drag-and-drop an `.AgentSON` file. Works offline.

Full-featured web viewer at `docs/viewer/`: validation, download, search, sort, side-by-side layout, role-based colors.

---

## Example data and privacy

The committed examples are synthetic and use fictional content. Do not add raw agent sessions, production traces, personal information, credentials, customer data or private repository content. Use neutral paths such as `/workspace/example` and review fixtures before publishing them.

## Repository Structure

```text
agentson/
├── spec/             # Versioned schemas and canonical ontology
├── readers/          # Runtime-specific readers
├── importers/        # Import adapters
├── exporters/        # Export and dataset adapters
├── cli/              # Command-line interface
├── tests/            # Automated tests and synthetic fixtures
├── examples/         # Curated synthetic AgentSON examples
├── pwa/              # Progressive web app viewer
├── docs/             # User and engineering documentation
├── ROADMAP.md        # Public reader and engineering priorities
├── CHANGELOG.md      # Version history
└── LICENSE           # Apache 2.0
```

---

## Roadmap

See [ROADMAP.md](ROADMAP.md) for current technical priorities. Roadmap items are non-binding; planned work is not a statement of implemented capability.

---

## Engineering Documentation

- [Engineering standards](docs/standards/README.md)
- [Architecture decision records](docs/standards/adrs/)
- [Contributing](CONTRIBUTING.md)

---

## License

[Apache 2.0](LICENSE) — Patent grant + attribution required.

---

*"The operational life of an AI agent, preserved independently of the runtime that hosted it."*

## Project governance and contribution

- [Project Charter](PROJECT_CHARTER.md) — purpose, scope, status vocabulary and continuation principles
- [Contributing](CONTRIBUTING.md) — contribution workflow, schema changes and pull request expectations
- [Security Policy](SECURITY.md) — responsible vulnerability reporting
- [Code of Conduct](CODE_OF_CONDUCT.md) — community participation expectations
- [Support](SUPPORT.md) — where to ask questions and report problems
- [Citation metadata](CITATION.cff) — how to cite AgentSON in research and software
