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

---

## Why I started AgentSON

I started AgentSON because I did not want valuable AI-agent execution history to remain trapped in the database, logs or interface of whichever runtime happened to create it. When a tool changes, disappears or cannot expose its records, the context needed to understand, reproduce or continue previous work can disappear with it.

My aim is to provide a portable, structured way to preserve that history. I want the same format to work across coding agents, multi-agent workflows, automation and research, while keeping the source provenance visible, making transformations explicit, and leaving records usable independently of the runtime that produced them.

There is also a wider data-governance context. GDPR Article 20 provides a right to data portability in defined circumstances, and the EU AI Act establishes transparency and record-keeping obligations for certain AI systems. I see AgentSON as an open technical format that may support relevant workflows, not as a legal-compliance mechanism or a substitute for the obligations of controllers, providers or deployers.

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
- [MedLog, MedGemma 2 and healthcare-data provenance](docs/research/medlog-medgemma-healthcare-interoperability.md) — research chronology, blood-pressure scenario, interoperability proposal and implementation boundaries
- [Security Policy](SECURITY.md) — responsible vulnerability reporting
- [Code of Conduct](CODE_OF_CONDUCT.md) — community participation expectations
- [Support](SUPPORT.md) — where to ask questions and report problems
- [Citation metadata](CITATION.cff) — how to cite AgentSON in research and software
