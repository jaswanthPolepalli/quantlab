# Constitution — QuantLab Engineering Program Office

---

## Metadata

| Field | Value |
|---|---|
| **Document** | EPO Constitution |
| **Project** | QuantLab |
| **Version** | v0.1.0 |
| **Status** | `Draft` |
| **Owner** | Program Lead (TBD) |
| **Date** | 2026-08-27 |
| **Ratified By** | TBD |

---

## Table of Contents

1. [Purpose](#1-purpose)
2. [Scope](#2-scope)
3. [Governance Structure](#3-governance-structure)
4. [Decision-Making Framework](#4-decision-making-framework)
5. [The RFC Process](#5-the-rfc-process)
6. [The ADR Process](#6-the-adr-process)
7. [The Decision Record Process](#7-the-decision-record-process)
8. [Milestone Governance](#8-milestone-governance)
9. [Risk Management](#9-risk-management)
10. [Amendment Process](#10-amendment-process)

---

## 1. Purpose

This Constitution is the highest-level governance document of the QuantLab Engineering Program Office. It defines:

- How the program is governed
- Who has authority over what
- How decisions are made, recorded, and amended
- How change is managed

All other governance documents, standards, and processes derive their authority from this Constitution. In any conflict between documents, this Constitution takes precedence.

---

## 2. Scope

This Constitution applies to:
- All engineering activities within the QuantLab program
- All personnel contributing to QuantLab in any capacity
- All systems, infrastructure, and research artifacts produced under the QuantLab program

---

## 3. Governance Structure

### 3.1 Roles and Authorities

| Role | Authority | Responsibilities |
|---|---|---|
| **Program Sponsor** | Final authority on scope, budget, and strategic direction | Approves charter amendments, resolves escalated conflicts |
| **Program Lead** | Operational authority over the EPO | Milestone management, stakeholder coordination, risk oversight |
| **Technical Lead** | Technical authority over all engineering decisions | Architecture approval, ADR final sign-off, engineering standards |
| **Product Owner** | Authority over product backlog and requirements | Roadmap ownership, backlog prioritization, acceptance criteria |
| **Engineering Leads** | Authority over their domain's implementation | Delivery of milestones, team standards, technical review |

### 3.2 Escalation Path

When a decision cannot be resolved at a given level, it escalates as follows:

```
Engineering Lead → Technical Lead → Program Lead → Program Sponsor
```

Escalations must be documented in the Decision Log with the reason for escalation.

---

## 4. Decision-Making Framework

### 4.1 Decision Categories

| Category | Who Decides | Process Required |
|---|---|---|
| **Strategic** | Program Sponsor | Decision Record + Sponsor approval |
| **Architectural** | Technical Lead | ADR (mandatory) |
| **Product** | Product Owner + Program Lead | RFC or Decision Record |
| **Operational** | Program Lead | Decision Record |
| **Engineering Process** | Technical Lead | RFC or Engineering Lead consensus |
| **Tactical / Daily** | Engineering Leads | No formal record required |

### 4.2 Decision Velocity

Not all decisions require the same process. The goal is to match process weight to decision weight:

| Decision Impact | Process |
|---|---|
| Reversible, low-impact | Decide and document briefly |
| Reversible, high-impact | RFC for comment, then decide |
| Irreversible, low-impact | Decision Record |
| Irreversible, high-impact | ADR + RFC + appropriate approval |

---

## 5. The RFC Process

RFCs (Requests for Comments) are used for significant proposals that benefit from team input before a decision is made.

### 5.1 When to Use an RFC

Use an RFC when:
- A change affects more than one team or system
- A change is significant enough to warrant structured review
- A decision is reversible but the cost of reversal is high
- The proposer wants structured feedback before committing

### 5.2 RFC Lifecycle

```
Draft → Open for Comment → Decision Made → Accepted / Rejected / Withdrawn
```

| Stage | Duration | Action |
|---|---|---|
| **Draft** | Author's discretion | Author prepares the RFC document |
| **Open for Comment** | Minimum 5 business days | Stakeholders submit written comments |
| **Decision** | Within 3 business days of close | Decision owner makes final call |
| **Outcome** | Immediate | RFC marked Accepted / Rejected / Withdrawn |

### 5.3 RFC Document

Use the template at `08_Templates/RFC_Template.md`. All RFCs are filed in the relevant section of the workspace.

---

## 6. The ADR Process

ADRs (Architecture Decision Records) are mandatory for all architectural decisions.

### 6.1 When an ADR Is Required

- Technology selection (language, framework, database, message queue, etc.)
- System topology changes (new services, removed services, new integrations)
- Data model changes affecting more than one consumer
- Security model changes
- API contract changes affecting consumers
- Any decision that would require significant rework to reverse

### 6.2 ADR Lifecycle

```
Draft → Proposed → Accepted → [Deprecated → Superseded]
```

| Status | Meaning |
|---|---|
| **Draft** | Being written; not yet submitted for review |
| **Proposed** | Submitted for review; open for comment |
| **Accepted** | Approved by Technical Lead; in effect |
| **Deprecated** | No longer recommended but not yet replaced |
| **Superseded** | Replaced by a newer ADR |

### 6.3 ADR Immutability

Accepted ADRs are immutable. To change an architectural decision:
1. Write a new ADR
2. Reference the ADR it supersedes
3. The new ADR must go through full review

### 6.4 ADR Document

Use the template at `08_Templates/ADR_Template.md`. All ADRs are indexed at `03_Architecture/ADR_Index.md`.

---

## 7. The Decision Record Process

Decision Records capture significant decisions that do not require an ADR or RFC but must be preserved.

### 7.1 When to Use a Decision Record

- Product or program-level decisions
- Decisions made under time pressure that need documentation
- Choices between vendors, tools, or approaches
- Escalation outcomes

### 7.2 Decision Record Requirements

Every Decision Record must contain:
- The question being decided
- The options considered
- The decision made
- The rationale
- The owner and date

Use the template at `08_Templates/Decision_Template.md`. All decisions are logged in `01_Governance/Decision_Log.md`.

---

## 8. Milestone Governance

### 8.1 Milestone Requirements

Every milestone must have:
- A Milestone document (using `08_Templates/Milestone_Template.md`)
- A defined owner
- A defined start and target date
- A set of deliverables with acceptance criteria
- A Definition of Done checklist

### 8.2 Milestone Approval

A milestone is only complete when:
1. All deliverables are present and meet acceptance criteria
2. The milestone owner signs off
3. The Technical Lead or Program Lead conducts a review
4. The CHANGELOG is updated

### 8.3 Milestone Failure

If a milestone cannot be completed on time or in scope:
1. A risk entry is created immediately
2. The Program Lead is notified
3. A revised plan is documented and approved before proceeding

---

## 9. Risk Management

### 9.1 Risk Identification

Any team member may raise a risk at any time by adding an entry to `01_Governance/Risk_Register.md`.

### 9.2 Risk Severity Levels

| Level | Definition | Response Time |
|---|---|---|
| 🔴 **Critical** | Threatens program viability or major milestone | Within 24 hours |
| 🟠 **High** | Likely to cause milestone delay > 1 week | Within 3 business days |
| 🟡 **Medium** | May impact delivery; manageable with attention | Within 1 week |
| 🔵 **Low** | Unlikely or low impact; monitor only | Next planning cycle |

### 9.3 Risk Review Cadence

- Risk Register reviewed in every bi-weekly program meeting
- Critical risks trigger an immediate out-of-band review

---

## 10. Amendment Process

This Constitution may only be amended through the following process:

1. A written amendment proposal is submitted to the Program Lead
2. An RFC is opened with a minimum 10 business day comment period
3. The amendment requires approval from both the Technical Lead and Program Sponsor
4. The Constitution version is incremented
5. The CHANGELOG is updated

---

*This Constitution is the foundational governance document of the QuantLab Engineering Program Office. It takes effect upon ratification by the Program Sponsor.*
