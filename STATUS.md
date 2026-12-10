# Project Status

This page is a public, high-level status summary. Release notes, the canonical schema, tests and open issues are the authoritative sources for detailed implementation state.

## Current project

- **Canonical schema:** v1.2
- **Distribution:** open-source Python package and command-line tooling
- **Primary purpose:** portable, structured records of AI-agent execution history
- **Compatibility:** reader and adapter support varies by runtime; consult the documentation and tests before relying on a particular integration.

## Development status

- **Release stage: Alpha.** Beta is not declared. The project-specific beta exit contract is tracked in [Beta Readiness](docs/release/BETA_READINESS.md) and defined in [issue #35](https://github.com/andiekobbietks/AgentSON/issues/35).
- Schema changes require compatibility review and tests.
- Reader support is documented by the relevant reader and test suite.
- Experimental capture paths are identified as experimental.
- Planned integrations are not represented as shipped functionality.
- A reader or collector is not an agent execution runner. AgentSON is currently positioned as an interchange and evidence-capture format, not a standalone agent execution runtime.

## Reporting issues

Use GitHub Issues for reproducible defects and feature proposals. Follow [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).

Do not include raw sessions, personal information, credentials, customer data or private repository content in public reports. Use a minimal synthetic reproduction.
