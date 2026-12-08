# MedLog, MedGemma 2 and healthcare-data provenance

**Status:** Research and interoperability proposal  
**Last reviewed:** 2026-12-08  
**Scope:** AgentSON core, healthcare-specific adapters and downstream applications  
**Implementation status:** No MedLog adapter or MedGemma 2 integration is claimed by this document.

## Executive summary

AgentSON began from a general systems problem: AI-agent execution history is fragmented across runtimes, databases and interfaces, making it difficult to preserve, inspect and move that history independently of the tool that created it. Its public README describes this portability and provenance motivation. The public Git history verifies a substantial v0.2.0 dogfood/documentation milestone on 2026-07-06; that commit is a dated development milestone, not evidence of the project's original conception date.

A healthcare-oriented design scenario considered in AgentSON work asks: **“What does my blood-pressure reading mean, and should I adjust my medication?”** The scenario broadens the question beyond the model's answer: where did the measurement originate, what transformations and tools were applied, what information informed the response, whether a medication-related request was escalated to an appropriately qualified professional, and whether the data were later reused for analytics, model training or marketing.

Two developments make this scenario timely:

1. **MedLog**, a medical-AI event logging protocol introduced in the Nature paper *A universal log for medical AI*, published 2026-12-08.
2. **MedGemma 2**, Google's healthcare foundation-model release announced 2026-12-03, adding multimodal and tool-enabled capabilities for developers building clinical workflows.

These projects do not make AgentSON redundant. They create an opportunity to investigate a layered architecture in which medical interaction events, agent execution provenance and policy enforcement remain distinct but interoperable.

## 1. Project history and chronology

### AgentSON's motivation

AgentSON's documented starting point is runtime-independent preservation of agent execution history. The problem is that valuable execution context can remain trapped in the database, logs or interface of the runtime that produced it. When a runtime changes, disappears or exposes only a partial export, the record needed to understand or continue work may be lost.

The project therefore focuses on a portable, structured representation, source provenance, explicit transformations and interoperability across supported agent runtimes.

The public Git history provides a verifiable milestone on **2026-07-06**: the v0.2.0 dogfood release included a first-party session artifact, a strategy whitepaper, a paper outline and a healthcare sister-paper research direction. This should be described as a documented milestone, not as the definitive date on which the idea was first conceived.

### Healthcare scenario

A healthcare-oriented scenario considered in AgentSON design work uses a connected blood-pressure monitor and a user asking what a reading means and whether medication should be changed. It examines:

- preserving the source and timestamp of a measurement;
- distinguishing device readings from user-entered values and derived calculations;
- recording which model, tools and evidence were used;
- recording the model's output separately from human feedback and subsequent outcomes;
- escalating medication-change decisions rather than presenting an AI response as a prescribing decision;
- governing secondary use of health information, including analytics, model training and marketing.

This is a design scenario, not a claim that AgentSON is a medical device, a clinical decision-support product or a deployed healthcare enforcement system. The current AgentSON implementation and tests must be assessed before claiming any particular control is implemented.

## 2. MedLog: paper, authorship and contribution

**Paper:** Noori, A., Boussina, A.E., Bich, H.H. et al., “A universal log for medical AI,” *Nature* (2026).  
**Published:** 8 December 2026.  
**Received by Nature:** 8 October 2025.  
**Accepted:** 30 November 2026.  
**DOI:** https://doi.org/10.1038/s41586-026-11510-7  
**Preprint:** https://arxiv.org/abs/2510.04033

Ayush Noori is the lead author. Isaac S. Kohane and Marinka Zitnik are the corresponding authors. The work was developed through a broad collaboration across healthcare systems, AI research, academia and industry. The Harvard Medical School announcement describes participation spanning 54 institutions and 11 countries.

The paper's central argument is that healthcare has no broadly adopted equivalent of syslog for recording how, when, by whom and for whom medical AI systems are used. Without event-level records, it is harder to measure real-world performance and outcomes, detect adverse events, or identify bias and dataset drift.

MedLog defines nine core event fields:

1. **Header** — event identity and context.
2. **Model** — the model involved.
3. **User** — the initiating user or actor.
4. **Target** — the person, record or system the interaction concerns.
5. **Inputs** — information supplied to the model.
6. **Artifacts** — supporting files or data.
7. **Outputs** — what the model produced.
8. **Outcomes** — what happened downstream.
9. **Feedback** — human or system feedback.

The paper reports four deployments: ICU deterioration prediction in Switzerland, tetanus progression monitoring using wearable signals in Vietnam, sepsis quality-reporting support in California, and patient attendance prediction in New York. The examples show why model benchmarks alone do not reveal all behaviour in live workflows.

The paper also discusses risk-based sampling, lifecycle-aware retention and write-behind caching. MedLog supports detailed traces for complex, agentic and multi-stage workflows.

### What MedLog does not establish

MedLog is an event-logging protocol. Logging is not itself proof that every event was captured, that an AI decision was correct, that a policy was enforced, or that a deployment is legally compliant. Its value depends on faithful instrumentation, suitable governance, review and operational adoption.

## 3. MedGemma 2: model capabilities and limits

Google announced MedGemma 2 on **3 December 2026**. Its two released variants are:

- **MedGemma 2 E4B:** a compact multimodal model intended for edge, mobile and local developer deployments.
- **MedGemma 2 26B MoE:** a larger mixture-of-experts model intended for server, private-cloud and on-premises environments.

Google describes multimodal medical input, clinical text and image understanding, native tool calling, FHIR-oriented record retrieval workflows, code generation for clinical calculations, and grounding responses in supplied clinical sources.

These are model capabilities that developers can use as a starting point. They are not a substitute for clinical validation, independent verification, secure tool execution, clinician oversight or regulatory assessment. Google's own documentation warns that MedGemma outputs are not intended to directly inform diagnosis, patient management or treatment decisions without appropriate downstream validation and meaningful adaptation.

MedGemma 2 is therefore a potential model layer for a prototype, not a clinical authority and not an audit system.

## 4. Proposed relationship between the systems

The architectural hypothesis is a separation of concerns:

| Layer | Candidate responsibility |
|---|---|
| Connected health device / authorised data source | Originates measurements and relevant metadata |
| Device-data adapter | Imports available data while preserving source, timestamps, units and transformations |
| MedGemma 2 or another model | Performs a bounded, validated model task |
| Orchestration and policy layer | Restricts tools, validates inputs/outputs, requires approvals and handles escalation |
| MedLog-compatible event record | Captures the medical AI interaction and downstream feedback/outcome |
| AgentSON record | Captures supported agent execution events, tool activity, provenance and relationships between events |
| Application (for example, Cleanbite or ClinicDx) | Presents an appropriately scoped workflow to users and professionals |

This is a proposed composition, not an existing integration. MedLog and AgentSON should not be treated as interchangeable formats. A future adapter should preserve the semantics of both rather than force a lossy one-to-one mapping.

## 5. Candidate AgentSON interoperability work

The following are research tasks, not implemented features:

1. **Schema mapping:** map MedLog's nine fields to AgentSON v1.2 entries and metadata; identify fields that require extension or an external linked record.
2. **Event lifecycle:** define correlation between model invocation, tool calls, human review, delayed feedback and later outcomes.
3. **Source provenance:** represent device/source identity, acquisition method, measurement time, units, transformations and data-quality warnings without inventing missing values.
4. **Integrity and completeness:** assess hash-chain or signed-manifest options, while documenting that tamper evidence does not prove complete capture or truthful source data.
5. **Policy evidence:** distinguish a policy decision, an enforcement action, the enforcement result and an audit record. A log entry alone must not be presented as proof that an action was blocked.
6. **Privacy:** avoid putting raw patient data, identifiers, credentials or sensitive clinical content into public examples. Evaluate minimisation, access controls, retention, encryption and separation of identifying data.
7. **Synthetic proof of concept:** use fictional blood-pressure readings and a simulated medication-escalation request. Demonstrate data lineage, bounded model invocation, human-review handoff and event linkage without offering medical advice.
8. **Conformance tests:** test round-trip fidelity, missing-field behaviour, timestamp handling, provenance preservation, delayed outcomes and redaction.

### Initial mapping questions

| MedLog concept | AgentSON investigation |
|---|---|
| Header | Session/event identifiers, timestamp, correlation and source |
| Model | Model/provider/version and invocation metadata |
| User / Target | Actor and subject references with privacy-preserving identifiers |
| Inputs / Artifacts | Input references, content hashes, source and access policy |
| Outputs | Model output and tool result as distinct events |
| Outcomes | Later linked event, not assumed to be available at invocation time |
| Feedback | Human/system review event with reviewer role and decision |

A mapping must be validated against the actual MedLog specification and AgentSON v1.2 schema before implementation. The table is a working analysis, not a conformance claim.

## 6. Regulatory context: connected-device data

The EU Data Act (Regulation (EU) 2023/2854) has applied since 12 September 2025. It establishes rights and obligations concerning data generated by connected products and related services, subject to its scope, conditions, exceptions and territorial rules. It can be relevant to connected health products such as certain connected blood-pressure monitors.

It does **not** mean that every medical device company must disclose every proprietary algorithm, diagnosis or derived insight, nor does access to device data authorise unrestricted secondary use. GDPR and other health-data, medical-device and professional rules continue to apply. The Data Act's territorial scope also means it should not be described as an automatic general access right for every UK resident.

AgentSON may help preserve technical evidence about data source, transfer, processing and subsequent use. It does not confer a legal right of access or establish compliance by itself.

## 7. Licensing and project boundaries

The upstream MedLog project is maintained at https://github.com/mims-harvard/MedLog and is released under the MIT License according to its repository. The paper, protocol specification, reference implementation, figure-reproduction code and datasets may have distinct terms and restrictions. Review each component's licence and data-use terms before copying, adapting or redistributing anything.

The personal repository https://github.com/andiekobbietks/MedLog is a separate working repository. Its README describes code for reproducing figures and summary statistics and points to the upstream MedLog specification and system repositories. It should not be represented as the original Harvard-led protocol or as evidence of an official affiliation.

AgentSON remains an independent Apache-2.0 project. Any future integration should retain attribution and notices required by the relevant upstream licences and should not imply endorsement by the MedLog authors, Harvard, Google or any healthcare institution.

## 8. Research references

- Nature paper: https://www.nature.com/articles/s41586-026-11510-7
- MedLog upstream repository: https://github.com/mims-harvard/MedLog
- MedLog protocol website: https://medlogprotocol.ai
- Harvard Medical School announcement: https://hms.harvard.edu/news/monitoring-medical-ai-real-world
- Google Research MedGemma 2 announcement: https://research.google/blog/introducing-medgemma-2-our-most-capable-open-model-for-health-ai-developers/
- MedGemma 2 model card: https://developers.google.com/health-ai-developer-foundations/medgemma/model-card
- EU Data Act, Regulation (EU) 2023/2854: https://eur-lex.europa.eu/eli/reg/2023/2854/oj

## Conclusion

MedLog's publication and MedGemma 2's release strengthen the case for investigating trustworthy, observable and interoperable healthcare-AI workflows. They do not prove that AgentSON already solves medical AI auditability. The defensible opportunity is to test whether AgentSON's portable execution-provenance model can complement MedLog's healthcare interaction records, with explicit privacy controls, validated policy enforcement and human clinical oversight.
