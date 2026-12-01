# Contributing

Contributions are welcome for schema improvements, readers, import/export adapters, documentation and tests.

## Before opening a pull request

- Read the project README and the relevant schema.
- Check existing issues and pull requests.
- Keep changes scoped and document compatibility implications.
- Distinguish implemented behaviour from proposals.
- Run relevant tests and report exactly what was run.

## Reader contributions

Create a reader under `readers/` and document the source runtime and version. Preserve provenance and timestamps. Explicitly document unsupported fields and information loss.

## Test fixtures

Use synthetic fixtures with fictional prompts, identifiers, paths and tool output. Do not commit real session data, even if usernames or obvious secrets have been removed. A real trace can contain indirect identifiers and confidential content.

## Security

Never include credentials, tokens, personal data, customer data or private repository content in issues, pull requests, logs or fixtures. Report vulnerabilities using [SECURITY.md](../SECURITY.md).

## Pull requests

Include the problem, implementation, tests, known limitations and any schema or migration impact. Do not claim that CI passed unless it actually ran.
