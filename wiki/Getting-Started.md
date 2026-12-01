# Getting Started

## Install

```bash
python -m pip install agentson
agentson --help
```

## Inspect available sessions

```bash
agentson list --tool opencode
```

## Export a session

```bash
agentson export --tool opencode --session SESSION_ID --output ./records/
```

## Inspect the output

Use the command-line help for validation and rendering options, or open the local viewer included in the repository.

## Privacy and security

Execution records may contain prompts, source code, tool arguments, environment details, personal data or credentials. Treat exports as sensitive. Review and redact them before sharing.

Public documentation and tests should use synthetic examples with fictional content and neutral paths. Never commit raw session exports or private repository data.
