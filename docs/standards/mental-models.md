# Engineering Principles

These principles guide technical decisions in AgentSON.

## Simplicity first

Prefer the smallest design that satisfies the requirements. Avoid introducing services, frameworks or dependencies without a clear need.

## Data ownership and portability

Records should remain accessible without requiring a particular provider, hosted platform or proprietary runtime.

## Build to learn

Use small, testable implementations to validate assumptions. Document what experiments demonstrate and what they do not.

## Constraint-driven design

Treat limited resources, partial data, missing fields and incompatible runtimes as normal conditions. Make limitations explicit rather than hiding them.

## One source of truth

Keep schemas, enumerations and compatibility rules authoritative and versioned. Avoid duplicating normative definitions across documentation.

## Transparency over polish

State what is implemented, experimental, planned or unsupported. Do not imply completeness, fidelity or regulatory compliance without evidence.

## Privacy by design

Assume execution records may contain personal, confidential or security-sensitive information. Minimise collection, redact before sharing and use synthetic fixtures in public tests.
