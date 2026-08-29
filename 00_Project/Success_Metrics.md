# Success Metrics — QuantLab

---

## Metadata

| Field | Value |
|---|---|
| **Document** | Success Metrics |
| **Project** | QuantLab |
| **Version** | v0.1.0 |
| **Status** | `Draft` |
| **Owner** | Program Lead (TBD) |
| **Date** | 2026-08-27 |
| **Review Cadence** | Quarterly |

---

## Table of Contents

1. [Purpose](#1-purpose)
2. [Scope](#2-scope)
3. [Measurement Philosophy](#3-measurement-philosophy)
4. [Program-Level Metrics](#4-program-level-metrics)
5. [Engineering Metrics](#5-engineering-metrics)
6. [Data Quality Metrics](#6-data-quality-metrics)
7. [Research Metrics](#7-research-metrics)
8. [Operational Metrics](#8-operational-metrics)
9. [Phase-by-Phase Success Criteria](#9-phase-by-phase-success-criteria)
10. [Metric Review Process](#10-metric-review-process)

---

## 1. Purpose

This document defines the success metrics for the QuantLab program. Metrics provide objective evidence that the program is on track, identify areas requiring attention, and provide a basis for program-level reporting to stakeholders.

Without defined metrics, success is subjective. With them, progress is measurable and improvement is deliberate.

---

## 2. Scope

These metrics cover the entire QuantLab program lifecycle from Phase 0 through Phase 4 and beyond into steady-state operations.

---

## 3. Measurement Philosophy

QuantLab follows four principles for metric design:

1. **Meaningful, not easy** — We measure what matters, not what is easy to count.
2. **Outcome over output** — Lines of code, commits, and tickets are output. Working, reliable, research-grade software is outcome.
3. **Leading and lagging** — We track both leading indicators (predicting future success) and lagging indicators (confirming past performance).
4. **Actionable** — If a metric cannot trigger a specific action when it degrades, it is not worth tracking.

---

## 4. Program-Level Metrics

| Metric | Description | Target | Current | Status |
|---|---|---|---|---|
| **Milestone On-Time Rate** | % of milestones delivered on or before target date | ≥ 85% | — | 🔵 Not Tracking |
| **Open Critical Risks** | Count of unmitigated critical-severity risks | 0 | 2 | 🟡 Monitoring |
| **Open Blocking Decisions** | Count of decisions unresolved past deadline | 0 | 0 | 🟢 On Track |
| **Documentation Coverage** | % of milestone deliverables with complete documentation | 100% | — | 🔵 Not Tracking |
| **RFC Cycle Time** | Average days from RFC opened to decision | ≤ 10 business days | — | 🔵 Not Tracking |

---

## 5. Engineering Metrics

| Metric | Description | Target | Phase Available |
|---|---|---|---|
| **Test Coverage** | % of production code covered by automated tests | ≥ 80% | Phase 2+ |
| **Code Review Cycle Time** | Median hours from PR opened to first review | ≤ 24 hours | Phase 2+ |
| **Defect Escape Rate** | % of defects found in production vs pre-production | < 5% | Phase 4+ |
| **Build Success Rate** | % of CI/CD pipeline runs that succeed | ≥ 95% | Phase 2+ |
| **Time to Onboard** | Days for a new engineer to make first production contribution | ≤ 5 days | Phase 2+ |
| **Technical Debt Ratio** | Estimated remediation time / total development time | ≤ 20% | Phase 3+ |

---

## 6. Data Quality Metrics

| Metric | Description | Target | Phase Available |
|---|---|---|---|
| **Ingestion Accuracy** | % of records ingested without data quality errors | ≥ 99.95% | Phase 2+ |
| **Data Freshness** | Max lag from market event to data availability | ≤ 5 minutes (EOD) | Phase 2+ |
| **Schema Compliance Rate** | % of ingested records conforming to canonical schema | 100% | Phase 2+ |
| **Data Source Coverage** | % of required data sources live and validated | 100% at Phase 2 | Phase 2+ |
| **Reconciliation Pass Rate** | % of daily reconciliation checks passing | ≥ 99.9% | Phase 2+ |

---

## 7. Research Metrics

| Metric | Description | Target | Phase Available |
|---|---|---|---|
| **Experiments per Quarter** | Count of experiments completed with documented results | ≥ 10/quarter | Phase 3+ |
| **Hypothesis-to-Result Cycle** | Median days from experiment start to documented result | ≤ 14 days | Phase 3+ |
| **Experiment Reproducibility Rate** | % of experiments reproducible by a second researcher | ≥ 95% | Phase 3+ |
| **Negative Result Documentation Rate** | % of failed experiments with complete documentation | 100% | Phase 3+ |
| **Out-of-Sample Validation Rate** | % of reported results with out-of-sample validation | 100% | Phase 3+ |

---

## 8. Operational Metrics

| Metric | Description | Target | Phase Available |
|---|---|---|---|
| **Platform Availability** | % uptime across all production services | ≥ 99.9% | Phase 4+ |
| **P99 API Latency** | 99th percentile response time for production APIs | ≤ 200ms | Phase 4+ |
| **MTTR** | Mean time to restore after an incident | ≤ 30 minutes | Phase 4+ |
| **MTBF** | Mean time between failures | ≥ 720 hours | Phase 4+ |
| **Postmortem Completion Rate** | % of P1/P2 incidents with completed postmortem | 100% | Phase 4+ |
| **Runbook Coverage** | % of production services with a runbook | 100% | Phase 4+ |

---

## 9. Phase-by-Phase Success Criteria

### Phase 0 — Foundation

| Criterion | Verification |
|---|---|
| EPO workspace fully created | All documents present and populated |
| Governance framework documented | Constitution, Decision Log, Risk Register complete |
| All team leads assigned | Roles filled in Project Charter |
| First ADRs drafted | ≥ 3 ADRs in Accepted state |

### Phase 1 — Architecture

| Criterion | Verification |
|---|---|
| Core architecture defined | ≥ 8 ADRs accepted |
| Technology stack chosen | ADRs for data, application, API layers |
| Engineering standards approved | DoD, coding guidelines, review checklists |
| All Phase 2 dependencies identified | Risk Register updated |

### Phase 2 — Core Infrastructure

| Criterion | Verification |
|---|---|
| Market data pipeline live | Ingestion accuracy ≥ 99.95% for 30 days |
| Schema validation operational | 100% compliance |
| Core API layer serving internal consumers | P99 ≤ 500ms |
| CI/CD pipeline established | Build success rate ≥ 95% |

### Phase 3 — Research Platform

| Criterion | Verification |
|---|---|
| Backtesting engine operational | ≥ 5 experiments completed end-to-end |
| Experiment tracking live | All experiments in Experiment Index |
| Research workflow validated | ≥ 2 researchers using platform independently |

### Phase 4 — Production

| Criterion | Verification |
|---|---|
| 99.9% availability for 90 days | SLO dashboard |
| Runbooks for all services | 100% coverage |
| Postmortem process adopted | ≥ 1 postmortem conducted |
| On-call rotation established | Schedule published |

---

## 10. Metric Review Process

| Activity | Cadence | Owner |
|---|---|---|
| Metric dashboard update | Weekly | Program Lead |
| Metric review in program meeting | Bi-weekly | Program Lead |
| Metric target revision | Quarterly | Technical Lead + Program Lead |
| Annual metric strategy review | Annually | Program Sponsor |

---

*Metrics are the heartbeat of the program. If a metric cannot be measured, the capability it represents does not yet exist.*
