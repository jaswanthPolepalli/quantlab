# ADR Index — QuantLab

---

## Metadata

| Field | Value |
|---|---|
| **Document** | Architecture Decision Record Index |
| **Project** | QuantLab |
| **Version** | v0.1.0 |
| **Status** | `Active` |
| **Owner** | Technical Lead (TBD) |
| **Date** | 2026-08-27 |
| **Update Cadence** | Updated with each new ADR |

---

## Purpose

This document is the canonical index of all Architecture Decision Records (ADRs) for the QuantLab platform. Every significant architectural decision must be captured in an ADR and listed here.

ADRs provide:
- A permanent record of *what* was decided and *why*
- Context for future engineers who inherit the system
- A basis for evaluating whether to revisit past decisions
- Accountability for architectural choices

---

## How to Use This Index

1. To find a decision, search this table by keyword or domain
2. To create a new ADR, use `08_Templates/ADR_Template.md`
3. New ADRs are numbered sequentially (ADR-001, ADR-002, …)
4. Update this index within 24 hours of an ADR status change
5. Accepted ADRs are immutable — to change a decision, write a new ADR that supersedes the old one

---

## ADR Lifecycle

```
Draft → Proposed → Accepted
                 → Rejected
                 → Withdrawn

Accepted → Deprecated → Superseded by ADR-XXX
```

---

## Status Legend

| Status | Meaning |
|---|---|
| 🖊️ Draft | Being written; not yet ready for review |
| 📋 Proposed | Submitted for review; open for comment |
| ✅ Accepted | Approved and in effect |
| ❌ Rejected | Reviewed and rejected; provides context only |
| 🚫 Withdrawn | Withdrawn before decision; provides context only |
| ⚠️ Deprecated | Still in effect but no longer recommended |
| 🔄 Superseded | Replaced by a newer ADR |

---

## ADR Registry

| ADR ID | Title | Domain | Status | Date | Supersedes | Superseded By |
|---|---|---|---|---|---|---|
| *(No ADRs yet — Phase 1 will produce the first ADRs)* | — | — | — | — | — | — |

---

## Planned ADRs (Phase 1)

> *These ADRs must be drafted and accepted before Phase 2 engineering begins.*

| Planned ID | Topic | Domain | Priority | Owner |
|---|---|---|---|---|
| ADR-001 | Data storage technology selection | Data Layer | 🔴 Critical | Technical Lead |
| ADR-002 | Market data ingestion approach | Data Layer | 🔴 Critical | Data Engineering Lead |
| ADR-003 | Application framework selection | Application Layer | 🔴 Critical | Technical Lead |
| ADR-004 | API design approach (REST / gRPC / GraphQL) | API Layer | 🟠 High | Technical Lead |
| ADR-005 | Authentication and authorization model | Security | 🔴 Critical | Technical Lead |
| ADR-006 | Cloud infrastructure strategy | Infrastructure | 🔴 Critical | Technical Lead |
| ADR-007 | Observability toolchain selection | Observability | 🟠 High | Technical Lead |
| ADR-008 | Data pipeline orchestration tool | Data Layer | 🟠 High | Data Engineering Lead |
| ADR-009 | Backtesting engine design approach | Research Platform | 🟠 High | Research Lead |
| ADR-010 | Security model and network topology | Security | 🔴 Critical | Technical Lead |

---

## ADR Authoring Guidelines

### Structure
Every ADR must use the template at `08_Templates/ADR_Template.md` and include:
- Metadata (ID, title, status, date, author, reviewers)
- Context — what drove the decision
- Decision drivers — key forces
- Options considered — with pros/cons for each
- Decision — the chosen option
- Rationale — why this option over the others
- Consequences — positive and negative outcomes

### Naming Convention
ADR files are named: `ADR-XXXX_Short-Title.md`

Example: `ADR-0001_Data-Storage-Technology.md`

### Storage Location
All ADR files are stored in: `03_Architecture/`

### Review Process
1. Author creates ADR in `Draft` status
2. Author moves to `Proposed` and notifies Technical Lead
3. Technical Lead schedules review (minimum 3 business days for review)
4. Reviewers submit written comments on the ADR document
5. Author addresses comments
6. Technical Lead approves → status changes to `Accepted`
7. ADR Index is updated immediately

---

## Domain Reference

| Domain | Description | Typical ADR Topics |
|---|---|---|
| **Data Layer** | Storage, ingestion, schemas, quality | Database, pipeline orchestration, schema design |
| **Application Layer** | Services, business logic, frameworks | Framework choice, service decomposition |
| **API Layer** | Interface contracts and protocols | REST vs gRPC, versioning, auth |
| **Research Platform** | Backtesting, signals, experiments | Engine design, experiment tracking |
| **Infrastructure** | Cloud, compute, networking | Cloud provider, containers, networking |
| **Security** | Auth, encryption, access control | IAM, encryption at rest/transit, network policy |
| **Observability** | Logging, metrics, tracing, alerting | Toolchain selection, SLO framework |
| **Process** | Engineering process decisions | Branching, release, deployment patterns |

---

*The ADR Index is the definitive registry of architectural decisions in QuantLab. It is maintained by the Technical Lead and reviewed in every architecture review session.*
