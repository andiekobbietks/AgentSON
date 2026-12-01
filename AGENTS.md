# AgentSON Contributor Guide

This file contains repository-wide guidance for contributors and coding agents.

## Before changing code

1. Read [README.md](README.md), [CONTRIBUTING.md](CONTRIBUTING.md) and the relevant specification.
2. Inspect the current implementation and tests before assuming a feature exists.
3. Check open issues and pull requests for overlapping work.
4. Keep changes scoped and explain compatibility implications.

## Engineering requirements

- Treat the canonical schema and ontology as the source of truth.
- Preserve source provenance and distinguish observed data from inferred or generated content.
- Do not silently discard fields or imply lossless conversion when information is lost.
- Prefer documented APIs and supported extension points over private implementation details.
- Keep optional integrations optional; the core format must remain independently usable.
- Add or update tests for behaviour changes and schema compatibility.
- Document limitations and mark planned functionality as planned.

## Privacy and security

- Never commit raw agent conversations, production traces, personal data, credentials, access tokens, private repository content or customer data.
- Use synthetic fixtures with fictional values and neutral paths such as `/workspace/example`.
- Do not place secrets in tests, logs, documentation or examples.
- If a credential may have been exposed, revoke or rotate it and follow [SECURITY.md](SECURITY.md).
- Treat exported traces as potentially sensitive even when they appear to contain only development activity.

## Pull requests

- Explain the problem, implementation, tests and known limitations.
- Keep unrelated refactors separate.
- Include schema or migration notes where applicable.
- Do not claim CI passed unless the relevant checks were actually run.

## Capability status

- **Implemented:** present in the default branch and covered by tests.
- **Experimental:** implemented but subject to change or incomplete validation.
- **Planned:** not yet implemented.
- **Unsupported:** explicitly outside the project's supported scope.
