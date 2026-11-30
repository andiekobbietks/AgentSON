# AgentSON

**Agent + JSON** — an open interchange format for structured AI-agent execution records.

AgentSON aims to preserve execution history independently of the runtime that produced it. It provides a versioned data model, readers, command-line tools and a portable file representation.

## Project principles

- **Portability:** records should remain usable outside the originating runtime.
- **Provenance:** retain source identifiers and distinguish observed, inferred and transformed data.
- **Interoperability:** support adapters rather than requiring one provider or framework.
- **Privacy:** treat prompts, tool arguments, outputs and environment metadata as potentially sensitive.
- **Honest capability claims:** distinguish implemented functionality from proposals.

## Documentation

| Resource | Description |
|---|---|
| [Getting Started](Getting-Started) | Installation and first export |
| [Schema](Schema) | Format and event model |
| [Readers](Readers) | Runtime-specific support |
| [ADRs](ADRs) | Architecture decisions |
| [Coding Standards](Coding-Standards) | Engineering and privacy requirements |
| [Contributing](Contributing) | Tests, changes and pull requests |

## Quick links

- [GitHub repository](https://github.com/andiekobbietks/AgentSON)
- [PyPI package](https://pypi.org/project/agentson/)
- [Canonical schema](https://github.com/andiekobbietks/AgentSON/blob/master/spec/v1.2.json)
- [License](https://github.com/andiekobbietks/AgentSON/blob/master/LICENSE)

Do not publish raw sessions, personal data, credentials, customer information or private repository content as examples. Use synthetic fixtures with fictional values and neutral paths.
