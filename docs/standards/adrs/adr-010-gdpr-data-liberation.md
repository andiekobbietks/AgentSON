# ADR-010: Data Portability and Regulatory Scope

**Status:** Accepted
**Date:** 30 November 2026

---

## Context

AgentSON represents structured execution records from AI-agent runtimes. Data portability, traceability and record-keeping can be relevant to legal and organisational requirements, but those requirements have distinct scopes and cannot be satisfied merely by producing a file in a particular format.

## Legal scope

### GDPR Article 20

The right to data portability applies under defined conditions. It concerns personal data relating to the data subject that they have provided to a controller, where processing is based on consent or contract and carried out by automated means. It is not a general right to export every record held by every software provider, and it does not automatically require a provider to support AgentSON.

### EU AI Act logging and transparency

Article 12 concerns the technical capability of high-risk AI systems to automatically record events over their lifetime. It is not a universal logging obligation for every AI system.

Article 50 contains transparency obligations for specified AI systems and circumstances, including certain direct interactions with people and certain AI-generated or manipulated content. The applicable duty depends on the system, role and use case.

Other provisions address log retention and responsibilities for providers and deployers. Those duties must be assessed against the relevant system and role.

## Decision

AgentSON is an interoperability format and tooling project. It may support data-portability, logging, inspection and evidence workflows where the source data, applicable law and surrounding controls make those workflows appropriate.

AgentSON does not:

- establish that a controller has fulfilled a GDPR request;
- guarantee that an export contains all personal data covered by a request;
- establish that a high-risk AI system's logs are complete or retained correctly;
- satisfy an AI Act transparency obligation by itself;
- provide legal advice, certification or a compliance guarantee.

Implementations should preserve provenance, identify missing or transformed information, support appropriate redaction and access controls, and document retention limitations.

## Consequences

Public documentation must describe legal provisions narrowly and distinguish technical support from legal compliance. Any claim of compliance must be evaluated in the context of the specific system, data, organisational role and applicable controls. Revalidate the applicable consolidated legal text and guidance before relying on a particular implementation.
