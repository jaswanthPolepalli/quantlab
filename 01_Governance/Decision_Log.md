# Decision Log — QuantLab

---

## Metadata

| Field | Value |
|---|---|
| **Document** | Decision Log |
| **Project** | QuantLab |
| **Version** | v0.1.0 |
| **Status** | `Active` |
| **Owner** | Program Lead (TBD) |
| **Date** | 2026-08-27 |
| **Update Cadence** | Continuous — updated as decisions are made |

---

## Purpose

This log is the canonical record of all significant decisions made within the QuantLab Engineering Program. It provides:

- An auditable trail of why decisions were made
- Context for future team members who inherit the system
- A reference for resolving conflicts about past decisions
- Accountability for decision owners

All decisions of consequence must be logged here within 24 hours of being made.

---

## How to Use This Log

1. When a decision is made, add a row to the Active Decisions table
2. If a full Decision Record was created, link to it in the `Record` column
3. If a decision is reversed or superseded, move it to the Historical Decisions section
4. Decisions are never deleted from this log

---

## Active Decisions

| ID | Date | Title | Category | Decision | Owner | Record |
|---|---|---|---|---|---|---|
| DEC-001 | 2026-08-27 | Engineering Workspace Format | `Process` | Use Markdown documents organized in numbered folders as the EPO workspace format | EPO | *(inline)* |
| DEC-002 | 2026-08-27 | ADR Process Adopted | `Process` | All architectural decisions require a formal ADR using the template in 08_Templates | EPO | *(inline)* |
| DEC-003 | 2026-08-27 | RFC Minimum Comment Period | `Process` | RFCs require a minimum of 5 business days open for comment before a decision is made | EPO | *(inline)* |

---

## Historical Decisions (Reversed or Superseded)

| ID | Date | Title | Superseded By | Reason |
|---|---|---|---|---|
| *(none yet)* | — | — | — | — |

---

## Decision Record Index

> *Full Decision Record documents are stored at the path indicated below.*

| ID | Title | Path |
|---|---|---|
| *(none yet — full records pending)* | — | — |

---

## Decision Log Guidelines

### What Belongs in This Log

- Technology or architecture choices
- Product or scope decisions
- Process or governance decisions
- Vendor or tool selections
- Resolutions to significant disagreements
- Escalation outcomes

### What Does Not Belong

- Tactical day-to-day engineering choices
- Style guide preferences with no lasting impact
- Decisions that were immediately reversed with no consequence

### Decision Record Template

For significant decisions, create a full Decision Record using `08_Templates/Decision_Template.md` and link it here.

---

*This log is maintained by the Program Lead. Any team member may propose a log entry. The Program Lead is responsible for ensuring completeness and accuracy.*
