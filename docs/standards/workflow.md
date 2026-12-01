# Contributor Workflow

This document describes the public contribution and release workflow for AgentSON.

## Git workflow

Use short, descriptive branch names:

- `feat/<description>` for features
- `fix/<description>` for bug fixes
- `docs/<description>` for documentation
- `refactor/<description>` for code maintenance

Use concise commit messages that explain the change. Keep pull requests focused and submit changes to `master` through review rather than direct pushes.

## Pull requests

A pull request should describe:

- the problem being addressed;
- the implementation and affected areas;
- tests actually run and their results;
- known limitations and compatibility impact.

Review the complete diff before merging. Check for secrets, personal data, private repository content, generated exports, stale documentation and unrelated changes. Do not state that tests or CI passed unless the relevant checks ran.

## Testing

Run the relevant unit and schema tests for the affected components. Use synthetic fixtures in the public repository. Any real-world data used for private validation must remain access-controlled and must not be copied into public artifacts.

## Releases

Keep the package version in `pyproject.toml`, the changelog and published release metadata consistent. Validate the built distribution before publishing. Prefer short-lived, scoped credentials or trusted publishing mechanisms; never place credentials in remote URLs, shell history or repository files.

## Incident handling

If a credential is exposed, revoke or rotate it immediately and investigate where it was used. If personal or confidential data has been published, assess the affected commits and branches, remove it from the current tree, and determine whether a coordinated history rewrite and Git hosting provider intervention are required. A normal deletion commit does not erase earlier Git objects, forks, clones or cached copies.

## Deployment

Document the actual deployment source and build process for each published site or package. Verify the deployed result after a release rather than assuming that a successful commit means deployment succeeded.
