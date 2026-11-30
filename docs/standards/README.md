# AgentSON Engineering Standards

This directory documents the project's technical principles, coding standards, architecture decisions and repeatable engineering workflows.

## Project principles

- **Data ownership:** users retain control of exported records.
- **Portability:** avoid unnecessary provider-specific dependencies.
- **Privacy by default:** do not commit real session exports, credentials, personal data or customer information.
- **Traceable transformations:** preserve source provenance and document information loss.
- **Honest capability claims:** distinguish implemented, experimental, planned and unsupported behaviour.
- **Compatibility:** schema and reader changes require tests and migration notes.

## Coding standards

See [coding-standards.md](coding-standards.md).

## Mental models

See [mental-models.md](mental-models.md).

## Architecture decision records

ADRs explain durable technical decisions. The index is maintained in [adrs/](adrs/). Schema-level decisions are also documented under [spec/](../../spec/).

Only committed ADRs are listed as decisions. Proposed ideas belong in issues or clearly marked proposals, not in an accepted-decision index.

## Workflow

See [workflow.md](workflow.md) for branch, review, testing and release practices.

## Security and privacy

Never commit raw agent sessions or production exports. Use synthetic fixtures with fictional content and neutral paths. Report vulnerabilities using [SECURITY.md](../../SECURITY.md).
