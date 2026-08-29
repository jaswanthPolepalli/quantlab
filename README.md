# QuantLab Engineering Workspace

> **Engineering Program Office (EPO)** — The single source of truth for the QuantLab program lifecycle.

---

## 🧭 Project Overview

| Field | Value |
|---|---|
| **Project Name** | QuantLab |
| **Workspace Type** | Engineering Program Office (EPO) |
| **Architecture Version** | v0.1 — Pre-Definition |
| **Current Phase** | Phase 0 — Workspace Bootstrap |
| **Current Epic** | EPIC-001 — Engineering Workspace Initialization |
| **Current Milestone** | M0.1 — EPO Bootstrap |
| **Program Status** | 🟡 In Progress |
| **Last Updated** | 2026-08-27 |

---

## 🚀 Mission

> *To build a world-class quantitative research and trading technology platform that empowers analysts, researchers, and portfolio managers with reliable, high-performance infrastructure for data-driven financial decision-making.*

---

## 🌟 Vision

> *QuantLab becomes the definitive internal platform for systematic, data-driven investment research — enabling the organization to move from insight to execution with speed, precision, and full auditability.*

---

## 📌 Current Status

| Area | Status | Notes |
|---|---|---|
| Engineering Workspace | 🟡 Bootstrapping | M0.1 in progress |
| Product Roadmap | 🔵 Not Started | Pending architecture definition |
| Architecture | 🔵 Not Started | ADRs to be drafted in Phase 1 |
| Engineering | 🔵 Not Started | Epics to be defined in Phase 1 |
| Operations | 🔵 Not Started | Playbooks to be written in Phase 2 |

---

## 🎯 Repository Purpose

This repository is the **Engineering Program Office (EPO)** for QuantLab.

It is **not** the application codebase. It contains:

- Strategic and program-level documentation
- Governance policies and decision records
- Product roadmaps and backlogs
- Architecture decision records (ADRs)
- Engineering standards, guidelines, and checklists
- AI strategy and prompt governance
- Research strategy and experiment tracking
- Operational playbooks and release plans
- Program dashboards and postmortem records

All engineering teams reference this workspace as the **authoritative source** for how QuantLab is built, governed, and operated.

---

## 🗂️ Workspace Structure

```
quantlab-workspace/
│
├── 00_Project/            # Charter, Mission, Vision, Principles, Success Metrics
├── 01_Governance/         # Constitution, Decision Log, Risk Register
├── 02_Product/            # Roadmap, Product Backlog
├── 03_Architecture/       # Architecture Index, ADR Index
├── 04_Engineering/        # Standards, DoD, Coding Guidelines, Epics, Milestones
│   ├── Epics/
│   ├── Milestones/
│   ├── Tasks/
│   └── Review_Checklists/
├── 05_AI/                 # AI Strategy, Prompt Governance
├── 06_Research/           # Research Strategy, Experiment Index
├── 07_Operations/         # Operational Playbook, Release Plan
├── 08_Templates/          # ADR, RFC, Milestone, Experiment, Decision, Review templates
├── 09_Dashboard/          # Program Status Dashboard
├── 99_Postmortems/        # Incident and postmortem records
│
├── README.md              # This file
└── CHANGELOG.md           # Workspace version history
```

---

## 🏛️ Guiding Principles

1. **Documentation first** — Every decision is recorded before it is implemented.
2. **Single source of truth** — This workspace is canonical. Drift is a defect.
3. **Progressive elaboration** — Detail is added as knowledge matures.
4. **Auditability** — All changes are traceable, dated, and owned.
5. **Engineering excellence** — Standards are not optional.

---

## 📋 How to Use This Workspace

| Role | Start Here |
|---|---|
| **Program Manager** | `09_Dashboard/Program_Status.md` |
| **Architect** | `03_Architecture/Architecture_Index.md` |
| **Engineer** | `04_Engineering/Engineering_Standards.md` |
| **Product Manager** | `02_Product/Roadmap.md` |
| **AI/ML Engineer** | `05_AI/AI_Strategy.md` |
| **Researcher** | `06_Research/Research_Strategy.md` |
| **New Team Member** | `00_Project/Project_Charter.md` |

---

## 📞 Contacts & Ownership

| Role | Owner | Status |
|---|---|---|
| Program Lead | TBD | To be assigned |
| Technical Lead | TBD | To be assigned |
| Product Owner | TBD | To be assigned |

---

*This workspace is maintained by the QuantLab Engineering Program Office. All changes must follow the governance process defined in `01_Governance/Constitution.md`.*
