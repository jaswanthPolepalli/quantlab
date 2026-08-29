# Guiding Principles — QuantLab

---

## Metadata

| Field | Value |
|---|---|
| **Document** | Guiding Principles |
| **Project** | QuantLab |
| **Version** | v0.1.0 |
| **Status** | `Draft` |
| **Owner** | Technical Lead (TBD) |
| **Date** | 2026-08-27 |

---

## Table of Contents

1. [Purpose](#1-purpose)
2. [Scope](#2-scope)
3. [How to Use These Principles](#3-how-to-use-these-principles)
4. [Engineering Principles](#4-engineering-principles)
5. [Research Principles](#5-research-principles)
6. [Data Principles](#6-data-principles)
7. [Operational Principles](#7-operational-principles)
8. [Governance Principles](#8-governance-principles)
9. [Anti-Patterns We Reject](#9-anti-patterns-we-reject)

---

## 1. Purpose

This document defines the guiding principles of the QuantLab program — the foundational beliefs that shape how decisions are made, code is written, research is conducted, and the platform is operated.

Principles are not rules. Rules tell you what to do in a specific situation. Principles tell you *how to think* when rules don't exist. When two options are equally feasible, the guiding principles provide the tiebreaker.

---

## 2. Scope

These principles apply to every person, team, and process operating within the QuantLab Engineering Program Office.

---

## 3. How to Use These Principles

1. When making a decision, ask: *"Which option best reflects these principles?"*
2. When reviewing code or design, use these principles as evaluation criteria.
3. When onboarding new team members, share these principles on day one.
4. When a principle is violated, name it explicitly in code review or retrospectives.

---

## 4. Engineering Principles

### P-E1: Correctness Over Speed

> *A fast wrong answer is worse than a slow correct one.*

In financial systems, incorrect computations can cause real economic harm. We validate before we optimize. We never ship known-incorrect logic under time pressure.

### P-E2: Simplicity Over Cleverness

> *The simplest solution that correctly solves the problem is the right solution.*

Clever code is expensive to maintain, hard to debug, and difficult to hand off. We write code that a new team member can understand on their first week.

### P-E3: Explicit Over Implicit

> *Implicit behavior is a future bug.*

Configuration, contracts, and behavior must be explicit and documented. Magic defaults, hidden state, and undocumented side effects are defects.

### P-E4: Tests Are Not Optional

> *Untested code is broken code we haven't found yet.*

Every non-trivial function, pipeline, and service has tests. Test coverage is a first-class deliverable in every milestone.

### P-E5: Documentation Is Engineering Work

> *Undocumented code will be misunderstood, misused, or lost.*

Writing documentation is a core engineering responsibility, not an afterthought. Pull requests without documentation are incomplete.

---

## 5. Research Principles

### P-R1: Hypotheses Before Analysis

> *If you don't know what you're looking for, you'll find whatever you want.*

All research begins with a clearly stated, falsifiable hypothesis. Post-hoc rationalization is not research.

### P-R2: Out-of-Sample Validation Is Mandatory

> *In-sample performance is a story. Out-of-sample performance is evidence.*

No research result is considered validated until it has been tested on data not used during the development of the signal or model.

### P-R3: Negative Results Have Equal Value

> *Knowing that something doesn't work is valuable knowledge.*

Failed experiments are recorded with the same rigor as successful ones. Negative results prevent others from repeating the same work.

### P-R4: Reproducibility Is Non-Negotiable

> *If it cannot be reproduced, it did not happen.*

All research results must be reproducible given the same data, code, and parameters. We version control data, code, and environment.

---

## 6. Data Principles

### P-D1: Data Quality Is Upstream of Everything

> *Garbage in, garbage out — no exceptions in finance.*

Data quality validation runs before any computation. We fail loudly on data quality issues rather than silently accepting corrupted inputs.

### P-D2: Lineage Must Be Traceable

> *Every number must have a provenance.*

Every data point must be traceable to its source, transformation logic, and version. Data without lineage is not trusted.

### P-D3: Normalize Once, Use Everywhere

> *Every team should consume the same clean data.*

Raw data is normalized into a canonical, validated schema before it is used by any research or application layer. Teams do not normalize raw data independently.

---

## 7. Operational Principles

### P-O1: Observability Is a Feature

> *You cannot manage what you cannot measure.*

Every production service has logging, metrics, and alerting from day one. Dark production systems are unacceptable.

### P-O2: Failure Is Expected; Surprise Is the Enemy

> *Design for failure, not against it.*

Systems are designed to fail gracefully. We run chaos engineering, maintain runbooks, and conduct postmortems for all significant incidents.

### P-O3: Automate Toil, Not Judgment

> *Automate what is repetitive and safe. Keep humans in the loop for decisions.*

Routine operations are automated. Judgment calls, approvals, and anomaly responses remain human-led.

---

## 8. Governance Principles

### P-G1: Documentation First

> *The decision is not made until it is written down.*

Decisions made verbally do not exist. All architectural decisions, product decisions, and significant trade-offs are recorded before they are implemented.

### P-G2: Single Source of Truth

> *Drift from the authoritative document is a defect.*

The Engineering Program Office maintains the canonical record. Divergence between documentation and reality is an open defect.

### P-G3: Openness in Decision-Making

> *Those affected by a decision should have a voice in making it.*

Significant decisions go through the RFC process. Stakeholders are notified and given time to comment before decisions are finalized.

---

## 9. Anti-Patterns We Reject

| Anti-Pattern | Why We Reject It |
|---|---|
| "We'll document it later" | Later never comes. Documentation is now or never. |
| "It works on my machine" | Reproducibility is non-negotiable. |
| "We can test that in production" | Financial systems require pre-production validation. |
| "We'll refactor it in the next sprint" | Technical debt compounds. Address it when you create it. |
| "The data looks fine" | Data quality must be formally validated, not eyeballed. |
| "We don't need a postmortem for small incidents" | Every incident is a learning opportunity. |
| "That decision was made in a meeting" | Verbal decisions are not decisions. Write it down. |

---

*These principles are living documents. They may be proposed for amendment through an RFC. Amendments require approval from the Technical Lead and Program Lead.*
