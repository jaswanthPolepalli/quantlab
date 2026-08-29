# Risk Register — QuantLab

---

## Metadata

| Field | Value |
|---|---|
| **Document** | Risk Register |
| **Project** | QuantLab |
| **Version** | v0.1.0 |
| **Status** | `Active` |
| **Owner** | Program Lead (TBD) |
| **Date** | 2026-08-27 |
| **Review Cadence** | Bi-weekly |
| **Last Reviewed** | 2026-08-27 |

---

## Purpose

The Risk Register is the single source of truth for all identified risks to the QuantLab program. Risks are tracked from identification through resolution. This register enables proactive risk management rather than reactive crisis response.

---

## Risk Severity Matrix

| Likelihood ↓ / Impact → | Low | Medium | High |
|---|---|---|---|
| **High** | 🟡 Medium | 🟠 High | 🔴 Critical |
| **Medium** | 🔵 Low | 🟡 Medium | 🟠 High |
| **Low** | 🔵 Low | 🔵 Low | 🟡 Medium |

**Severity Levels:**
| Level | Response |
|---|---|
| 🔴 Critical | Immediate escalation to Program Sponsor; action plan within 24 hours |
| 🟠 High | Program Lead owns; mitigation plan within 3 business days |
| 🟡 Medium | Engineering Lead owns; mitigation plan within 1 week |
| 🔵 Low | Monitor; review at next bi-weekly |

---

## Active Risks

| ID | Date Raised | Title | Description | Likelihood | Impact | Severity | Owner | Mitigation | Status |
|---|---|---|---|---|---|---|---|---|---|
| RISK-001 | 2026-08-27 | Architecture decisions delayed | Core architectural decisions may be delayed due to undefined or evolving requirements, blocking Phase 2 engineering work | Medium | High | 🟠 High | Technical Lead (TBD) | Schedule architecture workshop in first week of Phase 1; define requirements before any ADRs begin | 🟡 Open |
| RISK-002 | 2026-08-27 | Team ownership gaps | Key roles (Program Lead, Technical Lead, Product Owner) are not yet assigned. Governance cannot be fully activated until roles are filled | High | Medium | 🟠 High | Program Sponsor (TBD) | Assign all leads before M0.2 begins; block governance activation on role confirmation | 🟡 Open |
| RISK-003 | 2026-08-27 | Data vendor access delays | Financial data vendor agreements and API access may take longer than expected to procure, delaying Phase 2 data pipeline work | Medium | High | 🟠 High | Data Engineering Lead (TBD) | Identify required vendors in Phase 1; begin procurement process in parallel with architecture definition | 🔵 Monitor |
| RISK-004 | 2026-08-27 | Scope creep in Phase 1 | Stakeholders may attempt to introduce application features before architecture is defined, causing premature implementation | Medium | Medium | 🟡 Medium | Program Lead (TBD) | Enforce Phase 0 gate: no application code until architecture ADRs are accepted | 🟡 Open |

---

## Resolved Risks

| ID | Title | Resolution | Date Resolved |
|---|---|---|---|
| *(none yet)* | — | — | — |

---

## Risk Log Guidelines

### How to Raise a Risk

Any team member may raise a risk by:
1. Adding a row to the Active Risks table
2. Assigning an ID (next sequential RISK-XXX)
3. Completing all columns to the best of their knowledge
4. Notifying the Program Lead

### Risk Review Process

1. All active risks are reviewed bi-weekly in the program meeting
2. Risk owners provide a status update at each review
3. Risks with no owner are immediately assigned by the Program Lead
4. Resolved risks are moved to the Resolved table with resolution summary

### Risk Escalation

| Trigger | Action |
|---|---|
| New Critical risk identified | Immediate escalation to Program Lead and Sponsor |
| High risk without owner after 24 hours | Program Lead escalates to Sponsor |
| Mitigation plan overdue | Program Lead reviews and re-assigns |
| Risk materializes (becomes an incident) | Incident process begins; risk marked as materialized |

---

*This register is owned by the Program Lead and reviewed in every bi-weekly program meeting. Raising a risk is encouraged — unacknowledged risks are the most dangerous kind.*
