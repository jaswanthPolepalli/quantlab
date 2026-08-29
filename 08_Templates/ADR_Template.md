# ADR-XXXX: [Short Title of Decision]

> **Architecture Decision Record (ADR)**

---

## Metadata

| Field | Value |
|---|---|
| **ADR ID** | ADR-XXXX |
| **Title** | [Short descriptive title] |
| **Status** | `Draft` / `Proposed` / `Accepted` / `Deprecated` / `Superseded` |
| **Date** | YYYY-MM-DD |
| **Author(s)** | [Name(s)] |
| **Reviewers** | [Name(s)] |
| **Supersedes** | ADR-XXXX (if applicable) |
| **Superseded By** | ADR-XXXX (if applicable) |
| **Tags** | [architecture, backend, frontend, data, security, infra, ...] |

---

## Table of Contents

1. [Purpose](#1-purpose)
2. [Context](#2-context)
3. [Decision Drivers](#3-decision-drivers)
4. [Options Considered](#4-options-considered)
5. [Decision](#5-decision)
6. [Rationale](#6-rationale)
7. [Consequences](#7-consequences)
8. [Implementation Notes](#8-implementation-notes)
9. [References](#9-references)

---

## 1. Purpose

> *Briefly state why this ADR exists and what problem it is solving.*

Example: This ADR documents the decision on which database technology to use for QuantLab's time-series financial data storage layer.

---

## 2. Context

> *Describe the situation, background, and constraints that led to this decision. Include technical, organizational, and business context.*

- What is the current state?
- What changed or what new requirement emerged?
- What constraints exist (budget, team skill, timeline, compliance)?

---

## 3. Decision Drivers

> *List the key forces that influenced this decision.*

- **Driver 1** — e.g., High read throughput for time-series queries
- **Driver 2** — e.g., Minimal operational overhead
- **Driver 3** — e.g., Team familiarity with the technology
- **Driver 4** — e.g., Open-source license compatibility
- **Driver 5** — e.g., Horizontal scalability requirements

---

## 4. Options Considered

> *Document each option evaluated, with pros and cons.*

### Option A: [Name]

**Description:** [Brief description]

| Pros | Cons |
|---|---|
| [Pro 1] | [Con 1] |
| [Pro 2] | [Con 2] |

---

### Option B: [Name]

**Description:** [Brief description]

| Pros | Cons |
|---|---|
| [Pro 1] | [Con 1] |
| [Pro 2] | [Con 2] |

---

### Option C: [Name]

**Description:** [Brief description]

| Pros | Cons |
|---|---|
| [Pro 1] | [Con 1] |
| [Pro 2] | [Con 2] |

---

## 5. Decision

> **We will use [Option X] because [one-sentence rationale].**

---

## 6. Rationale

> *Explain the reasoning in detail. Reference the decision drivers and how the chosen option satisfies them better than the alternatives.*

---

## 7. Consequences

### Positive

- [Expected benefit 1]
- [Expected benefit 2]

### Negative / Trade-offs

- [Trade-off 1]
- [Trade-off 2]

### Risks

- [Risk 1 and mitigation]
- [Risk 2 and mitigation]

---

## 8. Implementation Notes

> *Capture any notes relevant to implementing or acting on this decision.*

- [ ] Task 1
- [ ] Task 2
- [ ] Task 3

---

## 9. References

- [Link to relevant RFC, document, or resource]
- [Link to prior decision or postmortem]
- [External documentation or research paper]

---

*This ADR is maintained by the QuantLab Engineering Program Office. Changes to an accepted ADR require a new ADR that supersedes it.*
