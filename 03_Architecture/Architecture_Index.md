# Architecture Index — QuantLab

---

## Metadata

| Field | Value |
|---|---|
| **Document** | Architecture Index |
| **Project** | QuantLab |
| **Version** | v0.1.0 |
| **Status** | `Draft` |
| **Owner** | Technical Lead (TBD) |
| **Date** | 2026-08-27 |
| **Architecture Version** | v0.1 — Pre-Definition |

---

## Table of Contents

1. [Purpose](#1-purpose)
2. [Scope](#2-scope)
3. [Architecture Status](#3-architecture-status)
4. [System Overview](#4-system-overview)
5. [Architecture Layers](#5-architecture-layers)
6. [Key Architectural Domains](#6-key-architectural-domains)
7. [Architecture Decision Records](#7-architecture-decision-records)
8. [Open Architecture Questions](#8-open-architecture-questions)
9. [Architecture Review Schedule](#9-architecture-review-schedule)
10. [Architecture Principles](#10-architecture-principles)

---

## 1. Purpose

This document is the top-level index and overview of the QuantLab system architecture. It provides:

- A high-level description of the system's architecture
- Links to all Architecture Decision Records (ADRs)
- The current state of architectural definition
- Open questions that must be resolved in Phase 1

This document evolves as the architecture matures. In Phase 0, it establishes the framework. In Phase 1, it is populated with content from the architecture definition process.

---

## 2. Scope

This index covers the complete QuantLab system architecture including:
- Data infrastructure
- Application and API layers
- Research and analytics platform
- Observability and operations infrastructure
- Security architecture

---

## 3. Architecture Status

| Layer | Status | Version | Notes |
|---|---|---|---|
| Overall Architecture | 🔵 Not Defined | — | Phase 1 deliverable |
| Data Layer | 🔵 Not Defined | — | Technology selection pending ADR |
| Application Layer | 🔵 Not Defined | — | Framework selection pending ADR |
| API Layer | 🔵 Not Defined | — | Design approach pending ADR |
| Research Platform | 🔵 Not Defined | — | Phase 1 deliverable |
| Infrastructure | 🔵 Not Defined | — | Cloud strategy pending ADR |
| Security Model | 🔵 Not Defined | — | Pending architecture definition |
| Observability | 🔵 Not Defined | — | Phase 1 deliverable |

> **Next architecture review:** To be scheduled at the start of Phase 1.

---

## 4. System Overview

> *(To be completed in Phase 1 — Architecture Definition)*

QuantLab is designed as a **layered platform** with the following conceptual tiers:

```
┌─────────────────────────────────────────────┐
│           Research & Analytics Layer        │  ← Researchers, PMs
│   (Backtesting, Signal Research, Reporting) │
├─────────────────────────────────────────────┤
│              Application Layer              │  ← Internal APIs
│       (Core Services, Business Logic)       │
├─────────────────────────────────────────────┤
│                 Data Layer                  │  ← Data Engineers
│  (Ingestion, Normalization, Storage, QA)    │
├─────────────────────────────────────────────┤
│            Infrastructure Layer             │  ← Platform/DevOps
│   (Cloud, Compute, Networking, Security)    │
└─────────────────────────────────────────────┘
         ↑ Observability spans all layers ↑
```

**Technology decisions for each layer will be captured in ADRs during Phase 1.**

---

## 5. Architecture Layers

### 5.1 Data Layer
Responsible for the ingestion, validation, normalization, storage, and versioning of all market data and reference data.

**Key questions to resolve in Phase 1:**
- What database technology supports our time-series and cross-sectional query patterns?
- How do we handle data versioning and point-in-time correctness?
- What is the data quality validation framework?

### 5.2 Application Layer
Responsible for business logic, workflow orchestration, and exposure of capabilities as internal services.

**Key questions to resolve in Phase 1:**
- What application framework best fits our team skills and performance requirements?
- How are services decomposed (monolith vs. microservices)?
- How is state managed?

### 5.3 API Layer
Responsible for exposing QuantLab capabilities to internal consumers in a consistent, versioned interface.

**Key questions to resolve in Phase 1:**
- REST, GraphQL, or gRPC?
- API versioning strategy
- Authentication and authorization model

### 5.4 Research Platform Layer
Responsible for enabling quantitative researchers to run reproducible experiments.

**Key questions to resolve in Phase 1:**
- Backtesting engine design (vectorized vs. event-driven)
- Signal and feature management
- Experiment tracking and reproducibility guarantees

### 5.5 Infrastructure Layer
Responsible for compute, networking, storage, security, and deployment.

**Key questions to resolve in Phase 1:**
- Cloud provider(s)
- Container orchestration strategy
- Networking topology and security boundaries

### 5.6 Observability
Spans all layers. Responsible for logging, metrics, distributed tracing, and alerting.

**Key questions to resolve in Phase 1:**
- Logging framework and centralized log management
- Metrics and dashboarding technology
- Distributed tracing approach
- Alerting and on-call tooling

---

## 6. Key Architectural Domains

| Domain | Description | ADR | Status |
|---|---|---|---|
| Data Storage | Time-series and analytical data storage technology | ADR-001 | 🔵 Pending |
| Data Ingestion | Market data feed ingestion approach | ADR-002 | 🔵 Pending |
| Application Framework | Core application server technology | ADR-003 | 🔵 Pending |
| API Design | API protocol and design approach | ADR-004 | 🔵 Pending |
| Authentication | Identity and access management | ADR-005 | 🔵 Pending |
| Infrastructure | Cloud strategy and compute model | ADR-006 | 🔵 Pending |
| Observability | Logging, metrics, tracing toolchain | ADR-007 | 🔵 Pending |
| Data Pipeline | Orchestration and workflow tooling | ADR-008 | 🔵 Pending |
| Backtesting | Backtesting engine design approach | ADR-009 | 🔵 Pending |
| Security Model | Network, data, and application security | ADR-010 | 🔵 Pending |

---

## 7. Architecture Decision Records

All ADRs are indexed at: [`ADR_Index.md`](./ADR_Index.md)

| ADR ID | Title | Status | Date |
|---|---|---|---|
| *(No ADRs yet — Phase 1 will produce the first ADRs)* | — | — | — |

---

## 8. Open Architecture Questions

> *These questions must be answered in Phase 1. Each will result in one or more ADRs.*

| # | Question | Priority | Owner |
|---|---|---|---|
| AQ-001 | What time-series database best fits our latency, scale, and operational requirements? | 🔴 Critical | Technical Lead |
| AQ-002 | Should QuantLab use a monolithic application or a service-oriented architecture? | 🔴 Critical | Technical Lead |
| AQ-003 | Which cloud provider and region strategy best fits our cost, compliance, and latency needs? | 🔴 Critical | Technical Lead |
| AQ-004 | What API protocol (REST / gRPC / GraphQL) should the internal API layer use? | 🟠 High | Technical Lead |
| AQ-005 | How do we guarantee point-in-time correctness in financial data queries? | 🔴 Critical | Data Engineering Lead |
| AQ-006 | Should the backtesting engine be vectorized (NumPy-style) or event-driven? | 🟠 High | Research Lead |
| AQ-007 | How will authentication and authorization be handled across services? | 🔴 Critical | Technical Lead |
| AQ-008 | What is the data pipeline orchestration tool? | 🟠 High | Data Engineering Lead |

---

## 9. Architecture Review Schedule

| Review | Trigger | Participants |
|---|---|---|
| Initial Architecture Review | After first 4 ADRs drafted | Technical Lead, Program Lead, Engineering Leads |
| Full Stack Review | Before Phase 2 begins | All technical stakeholders |
| Quarterly Architecture Review | Every quarter post-Phase 2 | Technical Lead + leads |

---

## 10. Architecture Principles

These principles guide all architectural decisions in QuantLab:

1. **Correctness over performance** — A fast wrong answer is catastrophic in finance.
2. **Explicit data contracts** — All service boundaries have versioned, documented contracts.
3. **Fail loudly** — Systems surface errors immediately; silent failures are unacceptable.
4. **Auditability built in** — Every computation is traceable to its inputs, parameters, and code version.
5. **Operational simplicity** — The simplest architecture that meets requirements is preferred.
6. **Decouple by data, not by function** — Services own their data; they do not share databases.
7. **Design for testability** — Untestable architecture is incomplete architecture.

---

*This index is updated by the Technical Lead as ADRs are drafted and accepted. It is the entry point for all architectural documentation in QuantLab.*
