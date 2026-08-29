# REVIEW-XXXX: [Short Title]

> **QuantLab Engineering Review Record**

---

## Metadata

| Field | Value |
|---|---|
| **Review ID** | REVIEW-XXXX |
| **Review Type** | `Architecture Review` / `Code Review` / `Milestone Review` / `Security Review` / `Design Review` |
| **Title** | [Short descriptive title] |
| **Status** | `Scheduled` / `In Progress` / `Complete` / `Action Required` |
| **Subject** | [What is being reviewed — e.g., "Data Pipeline Architecture v1.0"] |
| **Date** | YYYY-MM-DD |
| **Facilitator** | [Name] |
| **Reviewers** | [Names] |
| **Author / Presenter** | [Name] |
| **Related Milestone** | M-X.X |
| **Related ADR / RFC** | ADR-XXXX / RFC-XXXX |

---

## Table of Contents

1. [Purpose](#1-purpose)
2. [Scope](#2-scope)
3. [Review Criteria](#3-review-criteria)
4. [Pre-Review Checklist](#4-pre-review-checklist)
5. [Findings](#5-findings)
6. [Recommendations](#6-recommendations)
7. [Decision](#7-decision)
8. [Action Items](#8-action-items)
9. [Sign-off](#9-sign-off)

---

## 1. Purpose

> *Why is this review being conducted? What outcome is expected?*

Example: This architecture review evaluates the proposed event-driven ingestion pipeline design before engineering begins, to ensure it meets QuantLab's scalability, reliability, and maintainability requirements.

---

## 2. Scope

**Artifacts Under Review:**
- [Document / module / design / PR / component]
- [Document / module / design / PR / component]

**Not Under Review:**
- [Explicitly excluded scope]

---

## 3. Review Criteria

> *The standards against which the subject is being evaluated.*

| # | Criterion | Weight |
|---|---|---|
| 1 | Correctness — Does it do what it claims? | Critical |
| 2 | Completeness — Are all requirements addressed? | High |
| 3 | Clarity — Is it understandable to the target audience? | High |
| 4 | Consistency — Does it align with existing standards and patterns? | High |
| 5 | Security — Are security implications addressed? | Critical |
| 6 | Scalability — Will this hold under production load? | Medium |
| 7 | Maintainability — Can this be owned and evolved by the team? | Medium |
| 8 | Testability — Can this be verified? | High |

---

## 4. Pre-Review Checklist

> *(Author completes before the review begins)*

- [ ] Subject material distributed to reviewers at least 2 business days in advance
- [ ] All relevant ADRs and RFCs linked
- [ ] Previous review feedback addressed (if applicable)
- [ ] Definition of Done referenced
- [ ] Test plan or verification approach documented

---

## 5. Findings

> *(Completed during the review)*

### 5.1 Strengths

- [What was done well]
- [What was done well]

### 5.2 Issues

| # | Severity | Finding | Location | Reviewer |
|---|---|---|---|---|
| 1 | 🔴 Critical | [Description] | [File / Section] | [Name] |
| 2 | 🟠 Major | [Description] | [File / Section] | [Name] |
| 3 | 🟡 Minor | [Description] | [File / Section] | [Name] |
| 4 | 🔵 Suggestion | [Description] | [File / Section] | [Name] |

**Severity Legend:**
- 🔴 **Critical** — Blocks approval. Must be fixed before proceeding.
- 🟠 **Major** — Must be resolved in this milestone.
- 🟡 **Minor** — Should be fixed; can be tracked as a task.
- 🔵 **Suggestion** — Optional improvement.

---

## 6. Recommendations

> *High-level recommendations from the review panel.*

1. [Recommendation 1]
2. [Recommendation 2]
3. [Recommendation 3]

---

## 7. Decision

> **Review Outcome:**

| Outcome | Description |
|---|---|
| ✅ **Approved** | Subject is approved as-is. Proceed. |
| ✅ **Approved with Conditions** | Approved pending resolution of specific items. |
| 🔁 **Revise and Resubmit** | Significant changes required; another review needed. |
| ❌ **Rejected** | Fundamental issues; subject must be reworked. |

**Decision:** [Outcome]

**Conditions (if applicable):**
- [Condition 1]
- [Condition 2]

---

## 8. Action Items

| # | Action | Owner | Due Date | Status |
|---|---|---|---|---|
| 1 | [Action from finding #1] | [Name] | YYYY-MM-DD | 🔵 Open |
| 2 | [Action from finding #2] | [Name] | YYYY-MM-DD | 🔵 Open |

---

## 9. Sign-off

| Reviewer | Role | Decision | Date | Signature |
|---|---|---|---|---|
| [Name] | [Role] | ✅ / ❌ | YYYY-MM-DD | [Initials] |
| [Name] | [Role] | ✅ / ❌ | YYYY-MM-DD | [Initials] |
| [Name] | [Role] | ✅ / ❌ | YYYY-MM-DD | [Initials] |

---

*Review records are stored in `04_Engineering/Review_Checklists/`. All critical and major findings must be resolved and confirmed before a milestone can be marked complete.*
