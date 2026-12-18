# AgentSON Observatory prototype

A static, responsive interface prototype for the AgentSON Factory.

## What this is

This is a first-pass visual shell for:
- factory overview and execution activity heat map;
- repository inventory;
- visual verification policy and responsive viewport coverage;
- AgentSON evidence ingestion and verification workflow.

## Important status

**Prototype only.** All counts, activity, PR rows, verification results and heat-map cells are illustrative demo fixtures. No GitHub API, browser worker, AgentSON archive, cryptographic verifier, authentication or backend is connected. The UI must not be represented as live operational telemetry or proof of compliance.

## Source-of-truth boundary

- GitHub remains canonical for source code, branches, commits, issues and pull requests.
- AgentSON Core remains canonical for execution-record format and verification semantics.
- Browser workers produce test artifacts; they do not independently establish the truth of an agent's claims.
- Observatory is a read-only presentation and orchestration surface. It must not become a second source of truth.

## Open locally

Open `index.html` in a modern browser. No build step or external dependency is required.

## Amplify Hosting

The prototype can be deployed as a static site from this repository by configuring the Amplify app's **root directory** as `observatory`, with no install command, no build command, and output directory `.`. Connect GitHub using the AWS Amplify GitHub App with access restricted to this repository.

See [AWS Amplify: deploy an app](https://docs.aws.amazon.com/amplify/latest/userguide/deploy-your-app-app.html).

## Next implementation gates

1. Replace demo fixtures with read-only GitHub App/API data; never place a GitHub token in browser code.
2. Add an authenticated, least-privilege server-side integration for repository and PR metadata.
3. Define a versioned AgentSON evidence ingestion contract and preserve original archive bytes.
4. Integrate browser verification workers against PR preview URLs, capturing viewport, browser version, steps, screenshots, console/network results and accessibility findings.
5. Verify evidence server-side; distinguish observed events from agent-reported claims.
6. Add audit logging, access controls, retention configuration and threat modelling before handling sensitive execution records.
7. Add automated tests for the Observatory itself at 375px, 390px, 768px and 1280px.

## Non-goals

- No claim of EU AI Act compliance.
- No automatic merge authority.
- No live agent execution in this prototype.
- No hosted storage of private repository content or sensitive evidence.
