# Definition of Done — QuantLab

---

## Metadata

| Field | Value |
|---|---|
| **Document** | Definition of Done |
| **Project** | QuantLab |
| **Version** | v0.1.0 |
| **Status** | `Draft` |
| **Owner** | Technical Lead (TBD) |
| **Date** | 2026-08-27 |
| **Review Cadence** | Quarterly or after any significant incident |

---

## Table of Contents

1. [Purpose](#1-purpose)
2. [Scope](#2-scope)
3. [Why a Definition of Done Matters](#3-why-a-definition-of-done-matters)
4. [DoD — Story / Task Level](#4-dod--story--task-level)
5. [DoD — Feature Level](#5-dod--feature-level)
6. [DoD — Milestone Level](#6-dod--milestone-level)
7. [DoD — Production Release](#7-dod--production-release)
8. [DoD for Research Experiments](#8-dod-for-research-experiments)
9. [DoD for Architecture Decisions](#9-dod-for-architecture-decisions)
10. [Exceptions Process](#10-exceptions-process)

---

## 1. Purpose

The Definition of Done (DoD) is the shared, agreed-upon standard that all engineering work must meet before it is considered complete. It eliminates ambiguity about what "done" means and prevents the accumulation of undocumented technical debt disguised as completed work.

If it doesn't meet the DoD, it is not done.

---

## 2. Scope

This DoD applies to all engineering work in QuantLab including:
- Individual tasks and stories
- Feature development
- Milestone delivery
- Production releases
- Research experiments
- Architecture decisions

---

## 3. Why a Definition of Done Matters

Without a clear DoD:
- "Done" means different things to different people
- Technical debt accumulates invisibly
- Features ship without tests, documentation, or monitoring
- Incidents happen because runbooks were "almost done"
- Audit trails are incomplete

The DoD is a quality gate, not a bureaucratic hurdle.

---

## 4. DoD — Story / Task Level

A story or task is **Done** when:

### Code Quality
- [ ] Code is written and passes all linter checks
- [ ] Code follows the Coding Guidelines (`04_Engineering/Coding_Guidelines.md`)
- [ ] No commented-out code left in the codebase
- [ ] No hardcoded secrets, credentials, or environment-specific values

### Testing
- [ ] Unit tests written for all non-trivial logic
- [ ] All existing tests still pass
- [ ] Test coverage does not decrease from baseline
- [ ] New tests are deterministic (no flakiness)

### Code Review
- [ ] PR submitted with a clear description of what and why
- [ ] At least one approving review from a qualified reviewer
- [ ] All review comments resolved or explicitly deferred with a linked issue
- [ ] CI pipeline passes (lint, test, security scan)

### Documentation
- [ ] Inline code comments added for complex logic
- [ ] Public API changes are documented
- [ ] README updated if the change affects setup, configuration, or behavior
- [ ] Relevant ADR or Decision Record updated if applicable

---

## 5. DoD — Feature Level

A feature is **Done** when all stories/tasks in the feature are Done AND:

- [ ] Integration tests pass end-to-end
- [ ] Feature has been demonstrated to the Product Owner
- [ ] Product Owner acceptance criteria are verifiably met
- [ ] Feature documentation is complete (user-facing or internal)
- [ ] Performance has been validated against established baselines
- [ ] Security review completed if the feature touches authentication, authorization, or sensitive data
- [ ] Monitoring and alerting configured for the feature in production
- [ ] Runbook updated if the feature introduces new operational concerns

---

## 6. DoD — Milestone Level

A milestone is **Done** when all features in the milestone are Done AND:

- [ ] All deliverables listed in the Milestone document are complete
- [ ] All success criteria in the Milestone document are verifiably met
- [ ] Milestone Review conducted and signed off by Technical Lead or Program Lead
- [ ] CHANGELOG.md updated with milestone entry
- [ ] Program Status Dashboard updated
- [ ] Lessons learned captured in Milestone Retrospective
- [ ] All open risks from this milestone reviewed and updated in Risk Register
- [ ] Next milestone planned and initial document created

---

## 7. DoD — Production Release

A production release is **Done** when:

- [ ] All milestone DoD criteria met
- [ ] Release has passed staging environment validation
- [ ] Deployment runbook is written and reviewed
- [ ] Rollback procedure is documented and tested
- [ ] SLO thresholds are defined and monitoring is live
- [ ] On-call engineer is briefed and runbooks are accessible
- [ ] Release notes are written
- [ ] Stakeholders are notified of the release
- [ ] Post-deployment verification checklist executed

---

## 8. DoD for Research Experiments

A research experiment is **Done** when:

- [ ] Hypothesis was stated before analysis began
- [ ] Methodology is documented in the Experiment Record
- [ ] Data sources are documented with versions
- [ ] Code used is version-controlled and tagged
- [ ] Results are documented — whether positive, negative, or inconclusive
- [ ] Out-of-sample validation was performed (if applicable)
- [ ] Results are reproducible from documented inputs
- [ ] Experiment Record is filed in `06_Research/Experiment_Index.md`
- [ ] Peer review completed (for results considered for production)

---

## 9. DoD for Architecture Decisions

An architectural decision is **Done** when:

- [ ] ADR is written using the template at `08_Templates/ADR_Template.md`
- [ ] ADR documents context, options considered, decision, rationale, and consequences
- [ ] ADR has been reviewed by at least two engineers
- [ ] ADR has been approved by the Technical Lead
- [ ] ADR status is changed to `Accepted`
- [ ] ADR is indexed in `03_Architecture/ADR_Index.md`
- [ ] Decision is recorded in `01_Governance/Decision_Log.md`
- [ ] Any affected documentation, standards, or plans updated

---

## 10. Exceptions Process

Exceptions to the DoD may be granted in genuine emergency situations only.

**Process:**
1. Engineer requests an exception in writing to the Technical Lead
2. Technical Lead approves or rejects the exception
3. If approved, a linked issue is created to resolve the exception within the next sprint
4. Exception is noted in the PR and CHANGELOG
5. Exceptions are reviewed in the next retrospective

> **Exception grants are tracked.** Repeated exceptions from the same team or engineer trigger a root-cause analysis.

---

*The Definition of Done is owned by the Technical Lead. Changes must go through the RFC process. The DoD is reviewed quarterly or immediately after any significant incident where incomplete work contributed to the failure.*
