# Operational Playbook — QuantLab

---

## Metadata

| Field | Value |
|---|---|
| **Document** | Operational Playbook |
| **Project** | QuantLab |
| **Version** | v0.1.0 |
| **Status** | `Draft` |
| **Owner** | Operations Lead (TBD) |
| **Date** | 2026-08-27 |
| **Review Cadence** | Quarterly + after every P1/P2 incident |

---

## Table of Contents

1. [Purpose](#1-purpose)
2. [Scope](#2-scope)
3. [Operational Philosophy](#3-operational-philosophy)
4. [Service Inventory](#4-service-inventory)
5. [Incident Management](#5-incident-management)
6. [Incident Severity Levels](#6-incident-severity-levels)
7. [Incident Response Process](#7-incident-response-process)
8. [On-Call Policy](#8-on-call-policy)
9. [Alert Management](#9-alert-management)
10. [Runbook Standards](#10-runbook-standards)
11. [Postmortem Process](#11-postmortem-process)
12. [Change Management](#12-change-management)
13. [Disaster Recovery](#13-disaster-recovery)
14. [Operational Metrics & SLOs](#14-operational-metrics--slos)

---

## 1. Purpose

This Operational Playbook defines how the QuantLab platform is operated, monitored, and maintained in production. It establishes the processes for incident response, on-call management, postmortems, and change control.

Operations is an engineering discipline. Runbooks, alert ownership, and postmortems are engineering deliverables — not optional extras.

---

## 2. Scope

This playbook covers:
- All QuantLab production services and infrastructure
- Data pipelines and scheduled jobs
- Incident response across all severity levels
- On-call responsibilities and escalation
- Change management and deployment controls

> **Note:** Production operations are a Phase 4 concern. This playbook is drafted now so that operational standards are built into the platform from Phase 2 onward — not retrofitted at the end.

---

## 3. Operational Philosophy

| Principle | Description |
|---|---|
| **Observability is a feature** | Every service is monitored from day one. Dark services are defects. |
| **Design for failure** | We assume components will fail. We design for graceful degradation. |
| **Automate toil** | Repetitive, manual operational tasks are candidates for automation. |
| **Blameless operations** | Incidents are system failures, not individual failures. |
| **Own your runbooks** | The team that builds a service owns its runbook. |
| **Postmortems improve systems** | Every significant incident yields a system improvement. |

---

## 4. Service Inventory

> *(To be populated as services are built in Phase 2. Template below.)*

| Service | Owner | Criticality | Runbook | SLO |
|---|---|---|---|---|
| *(Services defined in Phase 2)* | — | — | — | — |

**Criticality Levels:**
| Level | Definition |
|---|---|
| P0 — Mission Critical | Platform cannot function without this service |
| P1 — High | Significant degradation to key workflows if unavailable |
| P2 — Medium | Partial impact; workarounds exist |
| P3 — Low | Minimal impact; non-critical functionality |

---

## 5. Incident Management

An **incident** is any unplanned interruption to a QuantLab service or a significant degradation of service quality that affects users or operations.

### What Is NOT an Incident
- Planned maintenance windows (these are change management events)
- Expected job failures with known retry logic
- Development environment issues

### Incident Lifecycle

```
Detection → Triage → Response → Resolution → Postmortem
```

---

## 6. Incident Severity Levels

| Severity | Name | Definition | Response Time | Examples |
|---|---|---|---|---|
| **SEV-1** | Critical | Complete service outage; data corruption; security breach | Immediate (< 15 min) | All data pipelines down; database corruption; unauthorized access |
| **SEV-2** | Major | Significant degradation affecting multiple users or key workflows | < 30 minutes | API latency > 10x SLO; major data feed delay; backtesting unavailable |
| **SEV-3** | Minor | Partial degradation; workarounds available | < 2 hours | Single data feed delay; one non-critical API degraded |
| **SEV-4** | Low | Minimal impact; cosmetic or low-priority | Next business day | UI bug; non-critical report delay |

---

## 7. Incident Response Process

### Step 1 — Detection

Incidents may be detected via:
- Automated monitoring alerts
- User-reported issues
- Team member observation

**All incidents are reported in the incident channel immediately.**

### Step 2 — Triage (≤ 15 minutes for SEV-1/2)

The on-call engineer:
1. Acknowledges the alert or report
2. Assigns a severity level
3. Declares the incident formally (for SEV-1/2)
4. Notifies stakeholders (for SEV-1/2)

### Step 3 — Response

For **SEV-1 and SEV-2:**
- Incident Commander (IC) is assigned — typically the on-call engineer or their lead
- Communications Lead is assigned for stakeholder updates
- Technical lead engaged if needed
- Status updates every 30 minutes until resolved

**IC Responsibilities:**
- [ ] Coordinate response effort
- [ ] Prevent uncoordinated parallel attempts
- [ ] Ensure status updates are sent
- [ ] Make rollback/escalation decisions
- [ ] Declare resolution

### Step 4 — Resolution

Incident is resolved when:
- The service is restored to normal operation OR
- A stable workaround is in place AND a fix is scheduled

**Resolution checklist:**
- [ ] Root cause identified (at least preliminary)
- [ ] Affected users/teams notified of resolution
- [ ] Monitoring confirms stability
- [ ] Incident record updated with timeline and resolution

### Step 5 — Postmortem

See Section 11.

---

## 8. On-Call Policy

> *(On-call rotation is established in Phase 4. Standards are defined here.)*

### On-Call Expectations

| Expectation | Standard |
|---|---|
| Response time | SEV-1: < 15 min; SEV-2: < 30 min during business hours; < 60 min after hours |
| Availability | On-call engineer must be reachable and able to respond for the full rotation |
| Escalation | On-call engineer escalates to lead if unresolved within 30 minutes |
| Handover | Written handover note required at each rotation change |

### On-Call Rotation

- Rotation length: 1 week
- Minimum experience required: Phase 2 engineering knowledge
- Secondary on-call: Always defined for SEV-1/2 backup
- Rotation schedule: Published at least 2 weeks in advance

### On-Call Health

- No engineer is on-call for more than 1 week in every 4
- Excessive overnight pages trigger a toil reduction sprint
- On-call burden is reviewed monthly by the Operations Lead

---

## 9. Alert Management

### Alert Standards

Every alert must have:
- **A name** that describes what is wrong (not "HighCPU" but "DataIngestionPipelineCPUSaturation")
- **A severity** (SEV-1 through SEV-4)
- **An owner** (the team responsible for response)
- **A runbook link** (the document that tells the responder what to do)
- **A threshold** that is calibrated to reduce false positives

### Alert Quality Rules

| Rule | Standard |
|---|---|
| Zero false positives in any 30-day period | Alerts that fire falsely are tuned or deleted |
| Every alert has a runbook | No alert without documented response procedure |
| Alerts are actionable | If an alert fires and nothing can be done, it shouldn't fire |
| Alert fatigue is tracked | Alert volume is monitored; high-volume periods trigger review |

---

## 10. Runbook Standards

Every production service must have a runbook before Phase 4 launch.

### Runbook Required Sections

| Section | Content |
|---|---|
| **Service Overview** | What the service does; its dependencies; its consumers |
| **Health Check** | How to verify the service is healthy |
| **Common Alerts** | For each alert: what it means and step-by-step response |
| **Restart Procedure** | How to safely restart the service |
| **Rollback Procedure** | How to roll back to the previous version |
| **Escalation** | Who to contact if the issue is not resolved in 30 minutes |
| **Known Issues** | Documented quirks, workarounds, and past incidents |

### Runbook Location

All runbooks are stored in `07_Operations/` with naming: `Runbook_[ServiceName].md`

---

## 11. Postmortem Process

A postmortem is required for all SEV-1 and SEV-2 incidents.

### Postmortem Timeline

| Activity | Deadline |
|---|---|
| Incident resolved | As soon as possible |
| Postmortem document drafted | Within 48 hours of resolution |
| Postmortem review meeting | Within 5 business days |
| Action items assigned | During or immediately after meeting |
| Action items completed | Within the next milestone |

### Postmortem Document Sections

1. **Incident Summary** — What happened, when, and what was the impact?
2. **Timeline** — Minute-by-minute account from detection to resolution
3. **Root Cause** — The underlying system condition that caused the incident
4. **Contributing Factors** — Other factors that made the incident worse
5. **What Went Well** — Practices that helped in the response
6. **What Could Be Improved** — Gaps in systems, processes, or tooling
7. **Action Items** — Specific, owner-assigned, deadline-bound improvements

### Blameless Culture

> Postmortems are about systems, not people.

- Language focuses on systems and processes, not individuals
- No blame, shame, or public criticism of individuals
- The goal is learning and improvement, not accountability theater
- Engineers who raise issues and contribute to postmortems are recognized, not penalized

All postmortems are stored in `99_Postmortems/`.

---

## 12. Change Management

### Change Types

| Type | Definition | Approval Required |
|---|---|---|
| **Standard** | Pre-approved, low-risk, well-tested changes | Automated CI/CD only |
| **Normal** | Planned changes with defined rollback; reviewed before implementation | Engineering Lead |
| **Emergency** | Unplanned changes to resolve an active incident | On-call IC + Engineering Lead; postmortem required |

### Change Freeze Periods

Change freezes may be declared:
- During critical trading periods (to be defined by business requirements)
- During major market events
- At the discretion of the Program Lead for stability windows

Freeze periods are announced at least 5 business days in advance (except emergency freezes).

---

## 13. Disaster Recovery

> *(DR plans defined in Phase 4. Principles established here.)*

| Principle | Standard |
|---|---|
| **RTO** | Recovery Time Objective — maximum acceptable downtime per service (defined per service in Phase 4) |
| **RPO** | Recovery Point Objective — maximum acceptable data loss (defined per service in Phase 4) |
| **DR Testing** | All DR procedures tested at least annually |
| **Backup Verification** | Backups verified monthly via restore test |
| **DR Runbooks** | Written and reviewed before Phase 4 launch |

---

## 14. Operational Metrics & SLOs

> *(Specific SLOs defined per service in Phase 4. Framework established here.)*

### SLO Framework

| Metric Type | Description |
|---|---|
| **Availability** | % of time service is operational and serving requests |
| **Latency** | P50, P95, P99 response time |
| **Error Rate** | % of requests resulting in errors |
| **Throughput** | Requests or records processed per unit time |
| **Data Freshness** | Lag from event to data availability |

### Error Budget

Each service has an **error budget** — the acceptable amount of downtime per quarter derived from its SLO. When the error budget is consumed:
- No new feature work; stability work only
- Root cause analysis required
- SLO review triggered

### Current Operational Metrics

| Metric | Target | Current | Status |
|---|---|---|---|
| Platform Availability | ≥ 99.9% | — | 🔵 Not Yet In Production |
| P99 API Latency | ≤ 200ms | — | 🔵 Not Yet In Production |
| Data Ingestion Accuracy | ≥ 99.95% | — | 🔵 Not Yet In Production |
| Postmortem Completion Rate | 100% | — | 🔵 Not Yet In Production |
| Alert False Positive Rate | < 5% | — | 🔵 Not Yet In Production |

---

*This Operational Playbook is owned by the Operations Lead. It is a living document — updated after every significant incident and reviewed quarterly. Operational excellence is built incrementally, not achieved at launch.*
