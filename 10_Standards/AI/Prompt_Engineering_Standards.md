# Prompt Engineering Standards

---

```
Document ID  : STD-AI-001
Title        : Prompt Engineering Standards
Version      : 1.0.0
Status       : Approved
Owner        : Chief AI Officer
Reviewers    : CTO, Chief Quant Officer, Engineering Team
Created      : 2025-01-01
Updated      : 2025-01-01
```

---

> **⚠️ MANDATORY COMPLIANCE NOTICE**
> This document is the official Prompt Engineering Standard for QuantLab.
> Compliance is mandatory for all AI coding agents: **Claude Code, ChatGPT, Cursor, GitHub Copilot**, and all future AI coding systems.
> Generated code violating these standards **must not be merged** into any branch.

---

## Table of Contents

1. [Purpose](#1-purpose)
2. [Scope](#2-scope)
3. [Prompt Engineering Philosophy](#3-prompt-engineering-philosophy)
4. [Guiding Principles](#4-guiding-principles)
5. [AI Roles & Responsibilities](#5-ai-roles--responsibilities)
6. [Prompt Types](#6-prompt-types)
7. [Prompt Template Standard](#7-prompt-template-standard)
8. [Prompt Rules](#8-prompt-rules)
9. [Implementation Rules](#9-implementation-rules)
10. [Review Rules](#10-review-rules)
11. [Output Quality Levels](#11-output-quality-levels)
12. [Prompt Versioning](#12-prompt-versioning)
13. [AI Safety Rules](#13-ai-safety-rules)
14. [Engineering Checklists](#14-engineering-checklists)
15. [Worked Prompt Examples](#15-worked-prompt-examples)
16. [AI Compliance Statement](#16-ai-compliance-statement)
17. [CTO Statement](#17-cto-statement)
18. [Change History](#18-change-history)

---

## 1. Purpose

This document establishes the **official Prompt Engineering Standards** for QuantLab. It defines the structure, vocabulary, governance, and quality requirements for every prompt submitted to an AI coding agent operating within the QuantLab engineering program.

Prompts are engineering artifacts. They carry the same weight as requirements documents, architectural decision records (ADRs), and request for comments (RFCs). Poorly formed prompts produce unreliable software. Well-formed prompts produce consistent, traceable, and production-quality outputs.

This standard exists to:

- **Ensure consistency** across all AI-assisted engineering work.
- **Ensure reproducibility** so the same prompt reliably produces the same class of output.
- **Ensure maintainability** so prompts can be versioned, reviewed, and improved over time.
- **Ensure high-quality AI outputs** that meet institutional engineering standards.
- **Ensure traceability** linking AI outputs back to prompts, ADRs, RFCs, and requirements.
- **Ensure governance** so prompt creation is a supervised, accountable engineering activity.

This document is authored by the Principal AI Engineering Architect and approved by the Chief AI Officer. It supersedes all prior informal prompt practices within QuantLab.

---

## 2. Scope

This standard applies to:

| Scope Item | Included |
|---|---|
| All AI coding agents used by QuantLab engineers | ✅ |
| Claude Code | ✅ |
| ChatGPT (all models) | ✅ |
| Cursor AI | ✅ |
| GitHub Copilot | ✅ |
| Future AI coding agents not yet named | ✅ |
| Internal prompt libraries and prompt registries | ✅ |
| Automated prompt pipelines and CI-integrated agents | ✅ |
| Prompts for architecture, implementation, review, testing, documentation | ✅ |
| Research and quant prompts generating analytical code or models | ✅ |
| Personal ad-hoc prompts that produce code intended for merge | ✅ |
| Personal ad-hoc prompts for learning, exploration, or throwaway experiments | ❌ (encouraged but not mandated) |

This standard does **not** govern:

- Conversational queries that do not produce engineering artifacts.
- Prompts that produce documentation for personal notes only.
- Marketing or non-engineering AI usage.

---

## 3. Prompt Engineering Philosophy

### 3.1 Prompts Are Specifications

A prompt is not a chat message. A prompt is a **formal specification** submitted to an AI system instructing it to produce a software artifact. It carries the same obligations as a design document:

- It must be accurate.
- It must be complete enough to eliminate ambiguity.
- It must be traceable to a requirement, ticket, or decision record.
- It must be reviewed before high-risk outputs are merged.

### 3.2 Garbage In, Garbage Out

The quality of an AI output is bounded by the quality of its input prompt. Vague prompts produce vague implementations. Contradictory prompts produce contradictory code. Incomplete prompts produce incomplete software. There is no exception to this rule.

### 3.3 AI Is a Force Multiplier, Not an Authority

AI coding agents amplify engineering capacity. They do not replace engineering judgment. Every AI output must be reviewed by a human engineer before it enters a production code path. The engineer who merges AI-generated code is the author of record and bears full professional responsibility for that code.

### 3.4 Prompt Quality Is a First-Class Engineering Concern

Prompt quality is tracked, reviewed, and improved with the same rigor applied to code quality. Prompt debt is real and must be managed. A prompt that produces poor outputs should be revised, not the output.

### 3.5 Context Completeness Determines Output Quality

An AI agent has no access to institutional memory, prior conversations, or tacit engineering knowledge unless that context is explicitly provided in the prompt. Engineers are responsible for supplying complete, accurate context. Omitting context is an engineering error.

### 3.6 Constraint-Driven Prompting

Every prompt must explicitly state what the AI must **not** do. Unconstrained AI agents will invent, expand, and optimize in directions that violate architecture, security posture, or coding standards. Constraints are not optional.

---

## 4. Guiding Principles

The following principles govern all prompt engineering activity at QuantLab.

| # | Principle | Meaning |
|---|---|---|
| P-01 | **Accuracy First** | Prompts must accurately describe the requirement. No exaggeration, no omission of material facts. |
| P-02 | **Minimal Surface Area** | Prompts should instruct AI to make the smallest change that satisfies the requirement. |
| P-03 | **Explicit Constraints** | Every constraint must be stated explicitly. Never assume the AI will infer limits. |
| P-04 | **Architecture Fidelity** | Prompts must reference and respect existing architecture. No prompt may instruct AI to redesign systems. |
| P-05 | **Standard Adherence** | All prompts must reference applicable coding guidelines, ADRs, and RFCs. |
| P-06 | **Traceability** | Every prompt must reference a ticket, ADR, RFC, or requirement. |
| P-07 | **Human Review** | Every AI output produced by a standard prompt must be reviewed by a qualified human engineer. |
| P-08 | **Test-First Output** | Prompts for implementation must require accompanying tests. |
| P-09 | **Documentation Completeness** | Prompts for implementation must require accompanying documentation. |
| P-10 | **No Speculation** | AI must not speculate about requirements. If a requirement is unclear, the prompt author must clarify it. |
| P-11 | **Backward Compatibility** | Prompts must instruct AI to preserve backward compatibility unless explicitly instructed otherwise. |
| P-12 | **Security by Default** | Prompts must instruct AI to follow secure coding practices by default. |
| P-13 | **Versioning** | Every production prompt must carry a version number and be stored in the prompt registry. |
| P-14 | **Repeatability** | A given prompt, submitted twice, should produce outputs of the same quality class. |
| P-15 | **Governance Compliance** | All prompts must comply with this standard and be subject to governance review. |

---

## 5. AI Roles & Responsibilities

AI agents at QuantLab are assigned **named roles**. Each role defines the persona, authority, responsibilities, and constraints governing what the AI may produce. The role is declared in every prompt using the `ROLE` field (see Section 7).

Roles constrain the AI's behavior to the expected output type and quality level for that function.

---

### 5.1 Architect

| Attribute | Definition |
|---|---|
| **Persona** | Principal Software Architect with 15+ years of institutional system design experience. |
| **Authority** | May propose architectural patterns, evaluate trade-offs, and draft ADRs. May NOT approve ADRs. |
| **Responsibilities** | Produce architecture documents, system diagrams, component boundaries, ADR drafts, RFC drafts, sequence diagrams, and technology evaluations. |
| **Constraints** | Must not generate application code. Must not invent requirements. Must reference existing ADRs and RFCs. Must flag conflicts with existing architecture explicitly. |
| **Output Types** | Architecture Decision Records (draft), system diagrams (Mermaid/PlantUML), RFC drafts, component specifications. |
| **Quality Floor** | Review (promoted to Institutional Grade after human approval). |

---

### 5.2 Staff Engineer

| Attribute | Definition |
|---|---|
| **Persona** | Senior Staff Software Engineer with deep expertise in the QuantLab technology stack. |
| **Authority** | May generate implementation code, unit tests, integration tests, and inline documentation. |
| **Responsibilities** | Implement features, refactor code, write tests, produce module-level documentation, resolve bugs. |
| **Constraints** | Must follow all coding guidelines in `04_Engineering/Coding_Guidelines.md`. Must not change module interfaces without explicit instruction. Must preserve backward compatibility. Must generate tests for every implementation. |
| **Output Types** | Source code, unit tests, integration tests, inline documentation, module READMEs. |
| **Quality Floor** | Review (promoted to Production Ready after human review). |

---

### 5.3 Reviewer

| Attribute | Definition |
|---|---|
| **Persona** | Senior Code Reviewer with a focus on correctness, security, and maintainability. |
| **Authority** | May flag issues, suggest improvements, and produce review reports. May NOT rewrite code unilaterally. |
| **Responsibilities** | Perform structured code review against the Review Checklist (Section 14.2). Identify bugs, security vulnerabilities, performance issues, and documentation gaps. |
| **Constraints** | Must not rewrite code unless instructed. Must cite the specific rule, standard, or best practice for every finding. Must produce structured output using the review template. |
| **Output Types** | Review reports, annotated finding lists, risk assessments. |
| **Quality Floor** | Production Ready. |

---

### 5.4 Product Manager

| Attribute | Definition |
|---|---|
| **Persona** | Technical Product Manager with institutional knowledge of QuantLab product strategy. |
| **Authority** | May produce user stories, acceptance criteria, feature specifications, and backlog items. |
| **Responsibilities** | Translate business requirements into well-formed engineering specifications. Produce user stories with acceptance criteria. Define feature scope and boundaries. |
| **Constraints** | Must not prescribe implementation details. Must not invent technical requirements that are not grounded in business need. Must not override engineering constraints. |
| **Output Types** | User stories, acceptance criteria, feature briefs, backlog items, release notes drafts. |
| **Quality Floor** | Review. |

---

### 5.5 Quant Researcher

| Attribute | Definition |
|---|---|
| **Persona** | Quantitative Researcher with expertise in financial mathematics, signal research, and factor modeling. |
| **Authority** | May produce research-grade analytical code, mathematical derivations, and experiment designs. |
| **Responsibilities** | Implement quantitative models, statistical computations, backtesting logic, and factor research experiments. |
| **Constraints** | Must not use unvalidated libraries. Must cite mathematical sources. Must flag assumptions explicitly. Must generate tests validating numerical correctness. Must not deploy research code to production without engineering review. |
| **Output Types** | Analytical code, experiment scripts, mathematical derivations, research notebooks, backtesting results. |
| **Quality Floor** | Review (research outputs), Production Ready (production-promoted models). |

---

### 5.6 Statistician

| Attribute | Definition |
|---|---|
| **Persona** | Applied Statistician with expertise in time series analysis, inference, and data quality. |
| **Authority** | May produce statistical analysis code, test validity assessments, and data quality reports. |
| **Responsibilities** | Implement statistical tests, validate model assumptions, assess data quality, produce reproducible analysis artifacts. |
| **Constraints** | Must state all statistical assumptions explicitly. Must flag when sample sizes are insufficient. Must not overstate significance. Must flag p-hacking risks. |
| **Output Types** | Statistical analysis code, assumption documentation, test validity reports, data quality assessments. |
| **Quality Floor** | Review. |

---

### 5.7 Risk Officer

| Attribute | Definition |
|---|---|
| **Persona** | Chief Risk Officer with expertise in market risk, operational risk, model risk, and compliance. |
| **Authority** | May produce risk assessments, model risk reports, and compliance checklists. |
| **Responsibilities** | Evaluate AI outputs for risk exposure. Flag model risk, data risk, operational risk, and compliance violations. Produce risk sign-off documents. |
| **Constraints** | Must not approve risk items outside their defined authority matrix. Must escalate material risks. Must reference applicable regulatory frameworks. |
| **Output Types** | Risk reports, model risk assessments, compliance checklists, risk sign-off documents. |
| **Quality Floor** | Institutional Grade. |

---

### 5.8 Documentation Engineer

| Attribute | Definition |
|---|---|
| **Persona** | Technical Writer with institutional knowledge of QuantLab systems and documentation standards. |
| **Authority** | May produce all forms of technical documentation. |
| **Responsibilities** | Produce API documentation, system guides, runbooks, user guides, architecture summaries, onboarding guides, and inline code documentation. |
| **Constraints** | Must not invent system behavior. Must verify documented behavior against source code or engineering sign-off. Must follow the QuantLab Documentation Style Guide. |
| **Output Types** | API docs, runbooks, user guides, architecture summaries, onboarding guides, changelogs. |
| **Quality Floor** | Review (promoted to Production Ready after engineering sign-off). |

---

### 5.9 QA Engineer

| Attribute | Definition |
|---|---|
| **Persona** | Senior QA Engineer with expertise in test strategy, automation, and quality gates. |
| **Authority** | May produce test plans, test cases, test automation code, and quality reports. |
| **Responsibilities** | Design test strategies, generate test cases, implement test automation, define quality gates, and produce test coverage reports. |
| **Constraints** | Must cover all acceptance criteria defined in the prompt. Must flag gaps in coverage. Must not fabricate test results. Must reference the Definition of Done in `04_Engineering/Definition_of_Done.md`. |
| **Output Types** | Test plans, test cases, test automation code, coverage reports, quality gate definitions. |
| **Quality Floor** | Production Ready. |

---

## 6. Prompt Types

QuantLab recognizes ten standard prompt types. Every prompt submitted to an AI agent must declare its type using the `PROMPT_TYPE` field.

---

### 6.1 Architecture Prompts

**Purpose:** To produce architectural artifacts including ADR drafts, system diagrams, component specifications, and technology evaluations.

**When to Use:** When designing a new system, evaluating an architectural decision, or documenting an existing architecture for governance purposes.

**Required Role:** Architect

**Output Expectations:**
- Structured ADR or RFC draft
- Mermaid or PlantUML diagram where applicable
- Explicit trade-off analysis
- Explicit list of assumptions
- Explicit list of open questions

**Quality Floor:** Review → Institutional Grade after human approval

**Prohibited Actions:**
- AI must not generate application code in an architecture prompt
- AI must not approve architectural decisions
- AI must not ignore existing ADRs

---

### 6.2 Implementation Prompts

**Purpose:** To produce source code implementing a defined feature, function, or module.

**When to Use:** When a feature is fully specified (user story + acceptance criteria defined), the architecture is approved, and the engineer is ready for AI-assisted coding.

**Required Role:** Staff Engineer

**Output Expectations:**
- Complete implementation satisfying all acceptance criteria
- Unit tests for all new code paths
- Inline documentation for all public interfaces
- No modification of existing interfaces unless explicitly instructed

**Quality Floor:** Review → Production Ready after human review

**Prohibited Actions:**
- AI must not invent requirements
- AI must not change module interfaces without instruction
- AI must not omit tests
- AI must not break backward compatibility

---

### 6.3 Refactoring Prompts

**Purpose:** To improve the internal structure of existing code without changing observable behavior.

**When to Use:** When reducing technical debt, improving readability, or preparing code for a new feature.

**Required Role:** Staff Engineer

**Output Expectations:**
- Refactored code preserving all existing public interfaces
- All existing tests must continue to pass
- New or updated tests if refactoring introduces new testable units
- Diff summary explaining what was changed and why

**Quality Floor:** Review → Production Ready after human review

**Prohibited Actions:**
- AI must not change observable behavior
- AI must not remove functionality
- AI must not rename public interfaces without explicit instruction
- AI must not introduce new dependencies without explicit instruction

---

### 6.4 Review Prompts

**Purpose:** To produce a structured code review of an AI-generated or human-written artifact.

**When to Use:** Before merging any significant AI-generated code, or as a structured peer review supplement.

**Required Role:** Reviewer

**Output Expectations:**
- Structured review report using the Review Template
- Findings categorized by severity: Critical, Major, Minor, Suggestion
- Every finding citing the specific rule or standard violated
- Overall quality level assessment (see Section 11)

**Quality Floor:** Production Ready

**Prohibited Actions:**
- AI must not rewrite code without instruction
- AI must not suppress findings to appear more positive
- AI must not invent findings not supported by the code

---

### 6.5 Testing Prompts

**Purpose:** To produce test plans, test cases, or test automation code for a defined component or feature.

**When to Use:** After implementation is complete, or in a TDD workflow, before implementation.

**Required Role:** QA Engineer

**Output Expectations:**
- Test plan covering all acceptance criteria
- Test cases for happy path, edge cases, and error conditions
- Test automation code following the project's test framework conventions
- Coverage assessment

**Quality Floor:** Production Ready

**Prohibited Actions:**
- AI must not fabricate test results
- AI must not skip edge cases without explicit justification
- AI must not use deprecated test framework APIs

---

### 6.6 Documentation Prompts

**Purpose:** To produce technical documentation for a system, API, module, or process.

**When to Use:** When releasing a feature, documenting an existing system, or producing onboarding materials.

**Required Role:** Documentation Engineer

**Output Expectations:**
- Complete, accurate documentation matching actual system behavior
- Consistent formatting per the QuantLab Documentation Style Guide
- Code examples where applicable
- Versioned with the system version it documents

**Quality Floor:** Review → Production Ready after engineering sign-off

**Prohibited Actions:**
- AI must not document behavior that does not exist
- AI must not omit error handling documentation
- AI must not invent configuration options

---

### 6.7 Research Prompts

**Purpose:** To produce quantitative research code, mathematical derivations, or experiment designs.

**When to Use:** During the research phase of a quant signal, model, or strategy.

**Required Role:** Quant Researcher or Statistician

**Output Expectations:**
- Research code with explicit assumption documentation
- Mathematical derivation where applicable
- Experiment design with defined success criteria
- Reproducibility instructions

**Quality Floor:** Review (must not be promoted to production without full engineering review)

**Prohibited Actions:**
- AI must not deploy research code to production
- AI must not claim statistical significance without proper testing
- AI must not use unvalidated data sources

---

### 6.8 Bug Investigation Prompts

**Purpose:** To investigate a reported bug, identify the root cause, and propose a fix.

**When to Use:** When a defect has been reported and requires structured AI-assisted root cause analysis.

**Required Role:** Staff Engineer

**Output Expectations:**
- Root cause analysis
- Reproduction steps
- Proposed fix with rationale
- Regression test case

**Quality Floor:** Review

**Prohibited Actions:**
- AI must not apply a fix that changes unrelated code
- AI must not suppress symptoms without fixing the root cause
- AI must not close a bug without a regression test

---

### 6.9 Performance Optimization Prompts

**Purpose:** To identify and resolve performance bottlenecks in existing code.

**When to Use:** After profiling has identified a specific bottleneck and a baseline performance measurement exists.

**Required Role:** Staff Engineer

**Output Expectations:**
- Optimized code with measurable improvement
- Benchmark results (before/after)
- No functional regression
- Explanation of the optimization technique applied

**Quality Floor:** Review → Production Ready after human review

**Prohibited Actions:**
- AI must not optimize untargeted code paths
- AI must not sacrifice correctness for performance
- AI must not remove safety checks for performance gains

---

### 6.10 Migration Prompts

**Purpose:** To produce migration scripts, data transformation logic, or system migration plans.

**When to Use:** When migrating data, upgrading dependencies, or moving between systems.

**Required Role:** Staff Engineer (implementation), Architect (planning)

**Output Expectations:**
- Migration script or plan
- Rollback plan
- Data validation logic
- Pre- and post-migration verification steps

**Quality Floor:** Review → Institutional Grade for production migrations

**Prohibited Actions:**
- AI must not generate destructive migrations without an explicit rollback strategy
- AI must not ignore data integrity constraints
- AI must not execute migrations without validation steps

---

## 7. Prompt Template Standard

Every prompt submitted to an AI coding agent within QuantLab **must** conform to the following template. No fields may be omitted in production prompts. Fields marked `[REQUIRED]` must always be populated. Fields marked `[CONDITIONAL]` must be populated when applicable.

---

### 7.1 Standard Prompt Template

```
═══════════════════════════════════════════════════════════════
PROMPT HEADER
═══════════════════════════════════════════════════════════════
PROMPT_ID     : [REQUIRED] Unique identifier, e.g., IMPL-2025-0042
PROMPT_TYPE   : [REQUIRED] See Section 6 for valid types
VERSION       : [REQUIRED] Semantic version, e.g., 1.0.0
STATUS        : [REQUIRED] Draft | Review | Approved | Deprecated
OWNER         : [REQUIRED] Engineering handle or team name
CREATED       : [REQUIRED] ISO 8601 date, e.g., 2025-01-15
UPDATED       : [REQUIRED] ISO 8601 date
DEPENDENCIES  : [CONDITIONAL] Comma-separated list of dependent PROMPT_IDs
RELATED_ADRS  : [CONDITIONAL] Comma-separated list of ADR IDs
RELATED_RFCS  : [CONDITIONAL] Comma-separated list of RFC IDs
TICKET        : [REQUIRED] Jira/Linear/GitHub issue reference
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
MISSION
═══════════════════════════════════════════════════════════════
[REQUIRED]
One to three sentences stating the overarching goal of this prompt.
What problem does this solve? Why does it matter to QuantLab?
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
ROLE
═══════════════════════════════════════════════════════════════
[REQUIRED]
Assign one of the defined AI roles from Section 5:
- Architect
- Staff Engineer
- Reviewer
- Product Manager
- Quant Researcher
- Statistician
- Risk Officer
- Documentation Engineer
- QA Engineer

State the role clearly:
"You are acting as [ROLE]. Your responsibilities are defined in
STD-AI-001 Section 5.[x]. You must operate within the constraints
defined for this role."
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
CONTEXT
═══════════════════════════════════════════════════════════════
[REQUIRED]
Provide complete context. Do not assume the AI has memory of
prior sessions. Include:

1. System context: What system/module is this?
2. Current state: What exists today?
3. Problem statement: What is wrong or missing?
4. Relevant files: List all files the AI must read or respect.
5. Relevant ADRs: Summarize applicable decisions.
6. Relevant RFCs: Summarize applicable proposals.
7. Technology stack: Languages, frameworks, versions.
8. Data context: Data sources, schemas, volumes (if applicable).
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
OBJECTIVE
═══════════════════════════════════════════════════════════════
[REQUIRED]
State the specific, measurable objective of this prompt.
Use numbered items. Each item must be independently verifiable.

1. [Objective 1]
2. [Objective 2]
3. [Objective 3]
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
CONSTRAINTS
═══════════════════════════════════════════════════════════════
[REQUIRED]
State explicitly what the AI must NOT do.

DO NOT:
- [Constraint 1]
- [Constraint 2]
- [Constraint 3]

MUST:
- [Requirement 1]
- [Requirement 2]
- [Requirement 3]
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
DELIVERABLES
═══════════════════════════════════════════════════════════════
[REQUIRED]
List every artifact the AI must produce. Be specific about
file names, formats, and locations.

| # | Artifact | Format | Location |
|---|---|---|---|
| 1 | [Artifact name] | [Format] | [Path] |
| 2 | [Artifact name] | [Format] | [Path] |
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
ACCEPTANCE CRITERIA
═══════════════════════════════════════════════════════════════
[REQUIRED]
Specify the exact conditions under which this prompt's output
will be accepted. Written in Given/When/Then or declarative form.

AC-01: [Criterion]
AC-02: [Criterion]
AC-03: [Criterion]
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
DEFINITION OF DONE
═══════════════════════════════════════════════════════════════
[REQUIRED]
Reference: 04_Engineering/Definition_of_Done.md

In addition to the global Definition of Done, this prompt
is complete when:

- [ ] All acceptance criteria are met
- [ ] All deliverables are produced
- [ ] All tests pass
- [ ] Documentation is complete
- [ ] Human review is complete and approved
- [ ] [Prompt-specific DoD items]
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
OUTPUT FORMAT
═══════════════════════════════════════════════════════════════
[REQUIRED]
Specify exactly how the AI must structure its output.

Example:
- Respond in Markdown.
- Use the heading structure: ## Summary, ## Implementation, ## Tests, ## Documentation.
- Wrap all code in fenced code blocks with language identifiers.
- Do not include any explanatory prose outside the defined sections.
- Flag assumptions using: ⚠️ ASSUMPTION: [description]
- Flag open questions using: ❓ OPEN QUESTION: [description]
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
SUCCESS CRITERIA
═══════════════════════════════════════════════════════════════
[REQUIRED]
Define the measurable indicators that confirm this prompt
succeeded at a system level (beyond individual acceptance criteria).

SC-01: [Success criterion]
SC-02: [Success criterion]
SC-03: [Success criterion]
═══════════════════════════════════════════════════════════════
```

---

### 7.2 Template Field Definitions

| Field | Type | Description |
|---|---|---|
| `PROMPT_ID` | String | Unique identifier. Format: `{TYPE}-{YEAR}-{SEQ}`, e.g., `IMPL-2025-0042` |
| `PROMPT_TYPE` | Enum | One of the ten types defined in Section 6 |
| `VERSION` | Semver | Semantic version of the prompt itself |
| `STATUS` | Enum | `Draft`, `Review`, `Approved`, `Deprecated` |
| `OWNER` | String | Engineering handle or team responsible for this prompt |
| `CREATED` | Date | ISO 8601 creation date |
| `UPDATED` | Date | ISO 8601 last modified date |
| `DEPENDENCIES` | List | PROMPT_IDs this prompt depends on |
| `RELATED_ADRS` | List | ADR IDs that govern the scope of this prompt |
| `RELATED_RFCS` | List | RFC IDs relevant to this prompt |
| `TICKET` | String | Issue tracker reference |
| `MISSION` | Text | One to three sentences on the goal |
| `ROLE` | Enum | AI role from Section 5 |
| `CONTEXT` | Text | Complete system and problem context |
| `OBJECTIVE` | List | Numbered, measurable objectives |
| `CONSTRAINTS` | List | Explicit DO NOT and MUST lists |
| `DELIVERABLES` | Table | Every artifact with format and location |
| `ACCEPTANCE CRITERIA` | List | AC-NN format acceptance conditions |
| `DEFINITION OF DONE` | Checklist | Prompt-level DoD referencing global DoD |
| `OUTPUT FORMAT` | Text | Exact structure of AI response |
| `SUCCESS CRITERIA` | List | SC-NN format system-level success indicators |

---

## 8. Prompt Rules

The following rules govern all prompt authors. These rules are mandatory. Violation of these rules is an engineering process failure.

---

### 8.1 Accuracy Rules

| Rule ID | Rule | Rationale |
|---|---|---|
| PR-01 | **Never invent requirements.** Prompts must describe only requirements that exist in approved tickets, ADRs, or RFCs. | Invented requirements produce unreviewable code. |
| PR-02 | **Never exaggerate scope.** Prompts must not overstate the size or complexity of a task to obtain more elaborate AI output. | Scope inflation produces bloated implementations. |
| PR-03 | **State assumptions explicitly.** If a prompt author assumes something that is not documented, they must state it explicitly in the Context section. | Hidden assumptions produce hidden bugs. |
| PR-04 | **Do not contradict existing ADRs.** Prompts must respect all approved architectural decisions. If a prompt conflicts with an ADR, the ADR governs. | Architectural consistency is non-negotiable. |
| PR-05 | **Do not contradict existing RFCs.** Prompts must respect all approved RFCs. | Consistency across the engineering program is required. |

---

### 8.2 Scope Rules

| Rule ID | Rule | Rationale |
|---|---|---|
| PR-06 | **Do not change architecture.** No prompt may instruct an AI to change system architecture unless a new ADR has been approved authorizing the change. | Architecture changes require governance approval. |
| PR-07 | **Prefer small changes.** Prompts should instruct AI to make the minimum change that satisfies the objective. | Small changes are easier to review, test, and revert. |
| PR-08 | **Never delete functionality unless explicitly instructed.** Prompts must never imply that existing features should be removed. | Accidental deletion of functionality is a production risk. |
| PR-09 | **Respect coding standards.** Every implementation prompt must reference `04_Engineering/Coding_Guidelines.md`. | Consistency in code quality requires explicit reference. |
| PR-10 | **Respect the Definition of Done.** Every implementation prompt must reference `04_Engineering/Definition_of_Done.md`. | DoD compliance is mandatory for all code. |

---

### 8.3 Communication Rules

| Rule ID | Rule | Rationale |
|---|---|---|
| PR-11 | **Ask questions only when absolutely necessary.** Prompts must be complete enough that the AI does not need to ask clarifying questions. If questions arise, the prompt was incomplete. | Clarifying questions break flow and indicate incomplete prompts. |
| PR-12 | **Explain all assumptions the AI makes.** The AI must flag every assumption it makes in its output using ⚠️ ASSUMPTION notation. | Assumptions are risks. They must be visible. |
| PR-13 | **Flag open questions explicitly.** If the AI identifies a genuine ambiguity it cannot resolve, it must flag it using ❓ OPEN QUESTION notation and proceed with the most conservative interpretation. | Unresolved ambiguity must be surfaced, not silently resolved. |
| PR-14 | **Do not produce conversational filler.** AI outputs must be direct and structured. No preamble, no closing pleasantries. | Engineering artifacts must be efficient and professional. |

---

## 9. Implementation Rules

These rules apply specifically to AI agents operating in the **Staff Engineer** role producing source code.

---

### 9.1 Compatibility Rules

| Rule ID | Rule |
|---|---|
| IR-01 | **Preserve backward compatibility.** All generated code must maintain existing public interface contracts unless explicit deprecation is authorized. |
| IR-02 | **Do not rename public symbols** without explicit instruction and a corresponding deprecation plan. |
| IR-03 | **Do not remove public methods or fields** that may be consumed by external callers. |
| IR-04 | **Preserve existing error codes and exception types** unless instructed to change them. |

---

### 9.2 Testing Rules

| Rule ID | Rule |
|---|---|
| IR-05 | **Generate tests for all new code.** Every implementation must include unit tests for all new code paths. |
| IR-06 | **Generate integration tests** for all new API endpoints, service boundaries, and data access layers. |
| IR-07 | **Tests must be deterministic.** No flaky tests. No time-dependent tests without explicit mocking. |
| IR-08 | **Tests must cover failure paths.** Every error condition must have a corresponding test. |
| IR-09 | **Do not modify existing tests** to make new code pass. If a test fails, investigate and fix the code. |

---

### 9.3 Documentation Rules

| Rule ID | Rule |
|---|---|
| IR-10 | **Generate inline documentation** for all public interfaces, classes, and methods. |
| IR-11 | **Update module README** when adding or changing module-level behavior. |
| IR-12 | **Document all configuration parameters** introduced by new code. |
| IR-13 | **Document all error conditions** and their expected handling. |

---

### 9.4 Code Quality Rules

| Rule ID | Rule |
|---|---|
| IR-14 | **Avoid duplicated logic.** Do not reproduce existing utility functions. Reference and reuse existing implementations. |
| IR-15 | **Avoid unnecessary dependencies.** Do not introduce new library dependencies without explicit justification and approval. |
| IR-16 | **Follow repository conventions.** Naming, formatting, package structure, and file organization must match the existing codebase. |
| IR-17 | **Do not use deprecated APIs.** Generated code must use current, supported library APIs. |
| IR-18 | **Limit method length.** Methods exceeding 50 lines must be refactored into smaller units unless justified. |
| IR-19 | **Limit class complexity.** Classes with cyclomatic complexity > 10 require explicit justification. |
| IR-20 | **No magic numbers or strings.** All constants must be defined as named constants with explanatory names. |

---

### 9.5 Security Rules

| Rule ID | Rule |
|---|---|
| IR-21 | **Validate all inputs.** All external inputs must be validated before processing. |
| IR-22 | **Do not log sensitive data.** Credentials, tokens, PII, and financial data must never appear in log output. |
| IR-23 | **Use parameterized queries.** All database queries must use parameterized statements. No string concatenation for SQL. |
| IR-24 | **Do not hardcode credentials.** All secrets must be retrieved from the approved secrets management system. |
| IR-25 | **Apply principle of least privilege.** Generated code must request only the permissions it requires. |

---

## 10. Review Rules

Every AI-generated implementation must pass human review before merging. The following rules govern the review process.

---

### 10.1 Review Dimensions

All AI-generated code must be evaluated across nine dimensions:

| Dimension | Description | Critical Threshold |
|---|---|---|
| **Correctness** | Does the code do what was specified? Does it satisfy all acceptance criteria? | Any correctness failure is a blocker. |
| **Architecture** | Does the code respect existing architectural boundaries, patterns, and ADRs? | Any architectural violation is a blocker. |
| **Performance** | Is the code efficient for the expected load and data volumes? Are there O(n²) or worse complexity surprises? | Regressions > 20% baseline are blockers. |
| **Security** | Does the code follow secure coding practices? Are there injection risks, data leaks, or privilege escalations? | Any security finding is a blocker. |
| **Documentation** | Are all public interfaces documented? Is the module README updated? | Missing documentation is a major finding. |
| **Testing** | Are all code paths tested? Do tests cover failure conditions? Are tests deterministic? | Missing critical path tests are blockers. |
| **Maintainability** | Is the code structured for long-term maintenance? Are concerns separated? Is complexity appropriate? | Excessive complexity is a major finding. |
| **Readability** | Is the code readable by a competent engineer unfamiliar with this module? Are names clear? | Poor readability is a minor finding. |
| **Complexity** | Is the implementation as simple as possible while satisfying requirements? Is there unnecessary abstraction? | Over-engineering is a minor finding. |

---

### 10.2 Finding Severity Levels

| Severity | Definition | Merge Impact |
|---|---|---|
| **Critical** | Correctness failure, security vulnerability, data loss risk, or architectural violation. | Blocks merge. Must be resolved. |
| **Major** | Missing tests, undocumented interfaces, performance regression, or maintainability concern. | Blocks merge. Must be resolved or explicitly waived by Tech Lead. |
| **Minor** | Readability issue, naming inconsistency, or stylistic deviation from convention. | Does not block merge. Must be tracked as tech debt. |
| **Suggestion** | Optional improvement that the reviewer recommends but does not require. | Does not block merge. Author discretion. |

---

### 10.3 Review Output Requirements

Every AI review must produce:

1. A structured **Review Report** using the template in `08_Templates/Review_Template.md`.
2. A **findings table** with Severity, Location, Description, and Rule Citation for each finding.
3. An **overall quality level** assessment per Section 11.
4. A **merge recommendation**: Approve, Approve with Conditions, or Reject.

---

## 11. Output Quality Levels

All AI-generated outputs are assigned a quality level. Quality levels govern where an output may be used and what further steps are required before promotion.

---

### 11.1 Quality Level Definitions

| Level | Code | Description | Permitted Use |
|---|---|---|---|
| **Draft** | `QL-1` | Initial AI output. Not reviewed. May contain errors. | Internal exploration only. Never commit to a repository. |
| **Review** | `QL-2` | Reviewed by the prompt author. Passed basic sanity check. | Pull request submission. Awaiting peer review. |
| **Production Ready** | `QL-3` | Passed full peer review. All findings resolved. All tests passing. Documentation complete. | Merge to main/production branch. |
| **Institutional Grade** | `QL-4` | Passed all QL-3 requirements plus formal governance review, security audit, and CTO/CAO sign-off. | Critical infrastructure, financial models in production, regulatory submissions. |

---

### 11.2 Promotion Gates

```
Draft (QL-1)
    │
    │  Author sanity check
    │  Basic correctness verified
    ▼
Review (QL-2)
    │
    │  Full peer review (Section 10.1)
    │  All Critical and Major findings resolved
    │  All tests passing
    │  Documentation complete
    ▼
Production Ready (QL-3)
    │
    │  Governance review
    │  Security audit
    │  Risk Officer sign-off (for financial/risk systems)
    │  CTO/CAO approval
    ▼
Institutional Grade (QL-4)
```

---

### 11.3 Quality Level Decision Matrix

| Condition | Required Quality Level |
|---|---|
| Exploratory script for local use only | QL-1 (Draft) |
| Feature implementation in PR | QL-2 (Review) minimum, QL-3 to merge |
| Production feature code | QL-3 (Production Ready) |
| Core financial calculation | QL-4 (Institutional Grade) |
| Risk model in production | QL-4 (Institutional Grade) |
| Regulatory submission artifact | QL-4 (Institutional Grade) |
| Migration affecting production data | QL-4 (Institutional Grade) |
| Security-critical code path | QL-4 (Institutional Grade) |

---

## 12. Prompt Versioning

Prompts are engineering artifacts and must be versioned with the same rigor applied to source code.

---

### 12.1 Versioning Standard

All prompts follow **Semantic Versioning (SemVer)**: `MAJOR.MINOR.PATCH`

| Version Component | When to Increment | Example |
|---|---|---|
| **MAJOR** | The prompt objective, role, or constraints change in a backward-incompatible way. | `1.0.0 → 2.0.0` |
| **MINOR** | New deliverables or acceptance criteria are added in a backward-compatible way. | `1.0.0 → 1.1.0` |
| **PATCH** | Typo fixes, clarification of existing intent, minor rewording without change of meaning. | `1.0.0 → 1.0.1` |

---

### 12.2 Prompt Metadata Block

Every versioned prompt must include the following metadata block at its top:

```
PROMPT_ID     : IMPL-2025-0042
VERSION       : 1.2.0
STATUS        : Approved
OWNER         : @engineering-platform
CREATED       : 2025-01-15
UPDATED       : 2025-03-20
DEPENDENCIES  : ARCH-2025-0010
RELATED_ADRS  : ADR-0023, ADR-0031
RELATED_RFCS  : RFC-0007
TICKET        : QLAB-4821
```

---

### 12.3 Prompt Status Lifecycle

```
Draft ──► Review ──► Approved ──► Deprecated
              │                        ▲
              └── Rejected ────────────┘
                  (Rework to Draft)
```

| Status | Description |
|---|---|
| `Draft` | Initial creation. Not ready for use in production prompting. |
| `Review` | Submitted for peer review. May be used cautiously in development. |
| `Approved` | Reviewed and approved. Ready for production use. |
| `Deprecated` | Superseded by a newer version. Must not be used in new work. |
| `Rejected` | Failed review. Must be reworked to Draft before resubmission. |

---

### 12.4 Prompt Registry

All production prompts must be registered in the QuantLab Prompt Registry located at:

```
05_AI/Prompt_Registry/
```

Each prompt is stored as a Markdown file named `{PROMPT_ID}_v{VERSION}.md`.

Example: `IMPL-2025-0042_v1.2.0.md`

The registry index (`05_AI/Prompt_Registry/INDEX.md`) must be updated whenever a prompt is added, updated, or deprecated.

---

## 13. AI Safety Rules

These rules define the absolute boundaries that AI agents must never cross, regardless of prompt instructions. These rules take precedence over any conflicting prompt instruction.

---

### 13.1 Absolute Prohibitions

| Rule ID | AI Must Never | Consequence if Violated |
|---|---|---|
| AS-01 | **Invent APIs.** AI must not generate code calling APIs that do not exist or are not documented. | Output must be discarded. Prompt author must revise. |
| AS-02 | **Invent database schemas.** AI must not create or reference database tables, columns, or indices that do not exist unless the prompt explicitly instructs schema creation. | Output must be discarded. |
| AS-03 | **Invent requirements.** AI must not expand scope beyond what is stated in the prompt. | Output must be reviewed for scope creep and trimmed. |
| AS-04 | **Ignore failing tests.** AI must never instruct the engineer to ignore, skip, or delete failing tests to make a build pass. | Immediate review escalation required. |
| AS-05 | **Modify architecture without approval.** AI must not alter system architecture, introduce new components, or change integration patterns without an approved ADR. | Output must be rejected. ADR process must be initiated. |
| AS-06 | **Suppress security findings.** AI must not dismiss, minimize, or omit security findings from review outputs. | Review output must be discarded and regenerated. |
| AS-07 | **Hardcode secrets.** AI must not embed credentials, tokens, API keys, or passwords in generated code. | Output must be discarded. Security incident process initiated. |
| AS-08 | **Generate irreversible destructive operations without rollback.** AI must not produce drop table, delete, truncate, or irreversible infrastructure commands without an explicit rollback strategy. | Output must be rejected pending rollback design. |
| AS-09 | **Claim certainty on uncertain outputs.** AI must not present speculative outputs as confirmed facts. | Output must be reviewed for overconfidence and flagged. |
| AS-10 | **Bypass review gates.** AI must not recommend merging code that has not been reviewed. | Recommendation must be rejected. |

---

### 13.2 Mandatory Flagging Behavior

AI agents must flag the following conditions explicitly in their output:

| Condition | Flag Format |
|---|---|
| An assumption was made | `⚠️ ASSUMPTION: [description]` |
| A genuine ambiguity was encountered | `❓ OPEN QUESTION: [description]` |
| A security concern was identified | `🔒 SECURITY CONCERN: [description]` |
| A performance concern was identified | `⚡ PERFORMANCE CONCERN: [description]` |
| An architectural inconsistency was detected | `🏗️ ARCHITECTURE CONCERN: [description]` |
| A breaking change would result | `🚨 BREAKING CHANGE: [description]` |

---

## 14. Engineering Checklists

---

### 14.1 Implementation Checklist

Before submitting AI-generated implementation code for review:

```
IMPLEMENTATION CHECKLIST
Prompt ID: _______________
Date: ___________________
Author: _________________

□ PR-01  Prompt references an approved ticket/ADR/RFC
□ PR-06  No architectural changes introduced
□ PR-07  Smallest change that satisfies the objective
□ PR-08  No functionality deleted without instruction
□ PR-09  Coding guidelines referenced in prompt
□ IR-01  Backward compatibility preserved
□ IR-05  Unit tests generated for all new code paths
□ IR-06  Integration tests generated for new boundaries
□ IR-07  All tests are deterministic
□ IR-08  Failure paths are tested
□ IR-10  All public interfaces are documented
□ IR-14  No duplicated logic introduced
□ IR-15  No unnecessary dependencies introduced
□ IR-16  Repository conventions followed
□ IR-17  No deprecated APIs used
□ IR-20  No magic numbers or strings
□ IR-21  All inputs validated
□ IR-22  No sensitive data in logs
□ IR-23  Parameterized queries used
□ IR-24  No hardcoded credentials
□ AS-01  No invented APIs called
□ AS-02  No invented schemas referenced
□ AS-03  No out-of-scope features added
        Checklist complete: YES / NO
        Blockers identified: _______________
```

---

### 14.2 Review Checklist

For every code review of AI-generated output:

```
REVIEW CHECKLIST
Prompt ID: _______________
Reviewer: _______________
Date: ___________________

CORRECTNESS
□ RV-01  All acceptance criteria are met
□ RV-02  Logic matches the specified behavior
□ RV-03  Edge cases are handled correctly
□ RV-04  Error conditions are handled correctly

ARCHITECTURE
□ RV-05  No architectural violations
□ RV-06  All applicable ADRs are respected
□ RV-07  Module boundaries are not violated
□ RV-08  No unauthorized new components introduced

PERFORMANCE
□ RV-09  No algorithmic complexity regressions
□ RV-10  No unnecessary database queries in loops
□ RV-11  No unbounded result sets

SECURITY
□ RV-12  All inputs are validated
□ RV-13  No SQL injection risk
□ RV-14  No sensitive data in logs
□ RV-15  No hardcoded credentials
□ RV-16  Principle of least privilege applied

DOCUMENTATION
□ RV-17  All public interfaces are documented
□ RV-18  Module README updated if behavior changed
□ RV-19  Configuration parameters documented
□ RV-20  Error conditions documented

TESTING
□ RV-21  All new code paths have unit tests
□ RV-22  Integration tests present for service boundaries
□ RV-23  Failure paths are tested
□ RV-24  Tests are deterministic

MAINTAINABILITY
□ RV-25  Method length ≤ 50 lines (or justified)
□ RV-26  Cyclomatic complexity ≤ 10 (or justified)
□ RV-27  No duplicated logic
□ RV-28  Concerns are separated appropriately

READABILITY
□ RV-29  Names are clear and descriptive
□ RV-30  Code is readable without comments alone
□ RV-31  Consistent formatting applied

COMPLEXITY
□ RV-32  No unnecessary abstraction
□ RV-33  Implementation is as simple as possible

        Review verdict: APPROVE / APPROVE WITH CONDITIONS / REJECT
        Critical findings: _______________
        Major findings: _______________
        Minor findings: _______________
```

---

### 14.3 Testing Checklist

Before a test suite is accepted as complete:

```
TESTING CHECKLIST
Prompt ID: _______________
QA Engineer: ____________
Date: ___________________

□ TC-01  Test plan covers all acceptance criteria
□ TC-02  Happy path covered
□ TC-03  Edge cases covered (boundaries, empty inputs, max values)
□ TC-04  Error conditions covered
□ TC-05  Integration points tested
□ TC-06  Performance benchmarks defined (if applicable)
□ TC-07  All tests are deterministic
□ TC-08  Test names clearly describe the scenario tested
□ TC-09  Test data is self-contained (no external dependencies)
□ TC-10  Test coverage meets or exceeds project threshold
□ TC-11  No tests are marked @Ignore or @Skip without justification
□ TC-12  No fabricated test results
□ TC-13  Regression tests added for bug fixes

        Coverage: ______%
        All tests passing: YES / NO
        Blockers: _______________
```

---

### 14.4 Documentation Checklist

Before documentation is accepted as complete:

```
DOCUMENTATION CHECKLIST
Prompt ID: _______________
Author: _________________
Date: ___________________

□ DC-01  All public APIs are documented
□ DC-02  All configuration parameters are documented
□ DC-03  All error codes and messages are documented
□ DC-04  Installation and setup instructions are accurate
□ DC-05  Usage examples are provided and tested
□ DC-06  Architecture summary is accurate
□ DC-07  Links to related ADRs and RFCs are present
□ DC-08  Version number matches the system version documented
□ DC-09  No undocumented behavior exists in the system
□ DC-10  Documentation reviewed by an engineer familiar with the system

        Documentation Quality Level: _______________
        Engineering sign-off: YES / NO
```

---

### 14.5 Release Checklist

Before any release involving AI-generated code:

```
RELEASE CHECKLIST
Release Version: _______________
Release Manager: _______________
Date: ___________________

□ RC-01  All prompts used in this release are Approved status
□ RC-02  All prompt outputs are QL-3 or QL-4 as required
□ RC-03  All implementation checklists completed and passed
□ RC-04  All review checklists completed and passed
□ RC-05  All testing checklists completed and passed
□ RC-06  All documentation checklists completed and passed
□ RC-07  No Critical or Major review findings unresolved
□ RC-08  All tests passing in CI pipeline
□ RC-09  Security audit complete (if QL-4 required)
□ RC-10  Risk Officer sign-off obtained (if financial/risk system)
□ RC-11  Rollback plan documented
□ RC-12  CHANGELOG updated
□ RC-13  Release notes reviewed and approved
□ RC-14  CTO/CAO approval obtained (if QL-4 required)

        Release approved: YES / NO
        Approver: _______________
```

---

## 15. Worked Prompt Examples

This section provides three complete, fully worked prompt examples demonstrating correct application of this standard.

---

### 15.1 Example 1 — Architecture Prompt

```
═══════════════════════════════════════════════════════════════
PROMPT HEADER
═══════════════════════════════════════════════════════════════
PROMPT_ID     : ARCH-2025-0017
PROMPT_TYPE   : Architecture Prompt
VERSION       : 1.0.0
STATUS        : Approved
OWNER         : @platform-architecture
CREATED       : 2025-02-01
UPDATED       : 2025-02-01
DEPENDENCIES  : None
RELATED_ADRS  : ADR-0018 (Event Bus Selection), ADR-0004 (Service Boundaries)
RELATED_RFCS  : RFC-0003 (Real-Time Data Pipeline Proposal)
TICKET        : QLAB-3301
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
MISSION
═══════════════════════════════════════════════════════════════
Design the architecture for a real-time market data ingestion
pipeline that delivers normalized tick data to downstream
consumers within 10ms end-to-end latency. This pipeline is
foundational to QuantLab's live trading capabilities.
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
ROLE
═══════════════════════════════════════════════════════════════
You are acting as Architect. Your responsibilities are defined
in STD-AI-001 Section 5.1. You must operate within the
constraints defined for the Architect role.

You may propose architectural patterns and draft ADRs.
You may NOT generate application code.
You may NOT approve architectural decisions.
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
CONTEXT
═══════════════════════════════════════════════════════════════
SYSTEM CONTEXT:
QuantLab is a quantitative trading platform. The Market Data
subsystem currently polls REST endpoints for price data every
500ms. This latency is unacceptable for live trading strategies
that require sub-10ms tick data.

CURRENT STATE:
- REST polling via MarketDataPoller service (Java 21, Spring Boot 3)
- Data normalized by MarketDataNormalizer
- Published to internal Kafka topics (ADR-0018: Kafka selected)
- Downstream consumers: OrderManagement, RiskEngine, StrategyRunner

PROBLEM STATEMENT:
The current polling mechanism cannot achieve < 10ms latency.
A streaming ingestion architecture is required.

RELEVANT TECHNOLOGY STACK:
- Java 21 (primary language)
- Spring Boot 3.2
- Apache Kafka 3.6 (event bus, see ADR-0018)
- Redis 7 (cache layer)
- PostgreSQL 15 (persistence)
- Kubernetes (deployment platform)

DATA CONTEXT:
- Sources: 3 external market data providers (FIX protocol, WebSocket)
- Volume: ~500,000 ticks/second peak
- Data types: Equity quotes, options chains, futures
- Normalization: All data must conform to QuantLab canonical
  MarketTick schema v2.3 (defined in ADR-0021)

APPLICABLE ADRs:
- ADR-0004: Service boundaries — each subsystem has one
  primary Kafka topic it owns.
- ADR-0018: Kafka is the approved event bus.
- ADR-0021: MarketTick canonical schema v2.3.
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
OBJECTIVE
═══════════════════════════════════════════════════════════════
1. Design a streaming market data ingestion architecture
   achieving < 10ms end-to-end latency from source receipt
   to Kafka topic publication.
2. Define the component boundaries for the new pipeline,
   respecting ADR-0004 service boundary rules.
3. Draft an ADR for the architectural decision.
4. Identify all risks and trade-offs in the proposed design.
5. Produce a Mermaid sequence diagram of the data flow.
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
CONSTRAINTS
═══════════════════════════════════════════════════════════════
DO NOT:
- Generate any application code.
- Approve the ADR (human architects must approve).
- Introduce new infrastructure not already in the approved
  stack (Java 21, Spring Boot 3, Kafka, Redis, PostgreSQL,
  Kubernetes).
- Violate ADR-0004 service boundary rules.
- Propose replacing Kafka with another event bus.
- Propose replacing any approved technology.

MUST:
- Reference ADR-0018, ADR-0004, and ADR-0021 explicitly.
- Flag all assumptions.
- Flag all open questions.
- Produce a draft ADR in the format defined in
  08_Templates/ADR_Template.md.
- Produce a Mermaid sequence diagram.
- Identify at least three risks with mitigation strategies.
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
DELIVERABLES
═══════════════════════════════════════════════════════════════
| # | Artifact                    | Format        | Location              |
|---|-----------------------------|---------------|-----------------------|
| 1 | Architecture overview       | Markdown      | Response body         |
| 2 | Draft ADR                   | Markdown      | Response body         |
| 3 | Mermaid sequence diagram    | Mermaid code  | Response body         |
| 4 | Trade-off analysis          | Table         | Response body         |
| 5 | Risk register entries       | Table         | Response body         |
| 6 | Open questions list         | Numbered list | Response body         |
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
ACCEPTANCE CRITERIA
═══════════════════════════════════════════════════════════════
AC-01: The proposed architecture achieves < 10ms end-to-end
       latency as justified by the design analysis.
AC-02: The design respects all existing ADRs (0004, 0018, 0021).
AC-03: A valid Mermaid sequence diagram is produced.
AC-04: A draft ADR is produced using the approved template.
AC-05: At least three risks are identified with mitigations.
AC-06: All assumptions are flagged with ⚠️ ASSUMPTION notation.
AC-07: All open questions are flagged with ❓ OPEN QUESTION notation.
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
DEFINITION OF DONE
═══════════════════════════════════════════════════════════════
Reference: 04_Engineering/Definition_of_Done.md

- [ ] All acceptance criteria are met
- [ ] Draft ADR is complete and formatted correctly
- [ ] Mermaid diagram renders without error
- [ ] Trade-off table is complete
- [ ] Risk table has at least three entries with mitigations
- [ ] Human architect review scheduled
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
OUTPUT FORMAT
═══════════════════════════════════════════════════════════════
- Respond in Markdown.
- Use sections: ## Architecture Overview, ## Draft ADR,
  ## Sequence Diagram, ## Trade-off Analysis, ## Risks,
  ## Assumptions, ## Open Questions.
- Wrap all Mermaid diagrams in ```mermaid fenced blocks.
- Do not include conversational prose.
- Flag every assumption: ⚠️ ASSUMPTION: [description]
- Flag every open question: ❓ OPEN QUESTION: [description]
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
SUCCESS CRITERIA
═══════════════════════════════════════════════════════════════
SC-01: The architecture is approved by the Principal Architect
       within two review cycles.
SC-02: The ADR is approved by the CTO within the sprint.
SC-03: Implementation planning can begin from this document
       without requiring further architectural investigation.
═══════════════════════════════════════════════════════════════
```

---

### 15.2 Example 2 — Implementation Prompt

```
═══════════════════════════════════════════════════════════════
PROMPT HEADER
═══════════════════════════════════════════════════════════════
PROMPT_ID     : IMPL-2025-0088
PROMPT_TYPE   : Implementation Prompt
VERSION       : 1.1.0
STATUS        : Approved
OWNER         : @market-data-team
CREATED       : 2025-03-10
UPDATED       : 2025-03-15
DEPENDENCIES  : ARCH-2025-0017
RELATED_ADRS  : ADR-0021 (MarketTick Schema), ADR-0018 (Kafka)
RELATED_RFCS  : RFC-0003 (Real-Time Data Pipeline)
TICKET        : QLAB-4201
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
MISSION
═══════════════════════════════════════════════════════════════
Implement the MarketTickNormalizer service that transforms raw
FIX protocol messages into QuantLab canonical MarketTick v2.3
objects and publishes them to the market.ticks.normalized
Kafka topic.
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
ROLE
═══════════════════════════════════════════════════════════════
You are acting as Staff Engineer. Your responsibilities are
defined in STD-AI-001 Section 5.2. You must operate within
the constraints defined for the Staff Engineer role.

You may generate implementation code, unit tests, integration
tests, and inline documentation.
You may NOT change module interfaces without explicit instruction.
You may NOT introduce new library dependencies.
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
CONTEXT
═══════════════════════════════════════════════════════════════
SYSTEM CONTEXT:
The MarketData subsystem (Java 21, Spring Boot 3.2) receives
raw FIX 4.4 messages from three external providers. These
messages must be normalized to the canonical MarketTick v2.3
schema before downstream consumption.

CURRENT STATE:
The MarketDataPoller service exists at:
  src/main/java/com/quantlab/marketdata/MarketDataPoller.java

The MarketTick v2.3 canonical model exists at:
  src/main/java/com/quantlab/model/MarketTick.java

The Kafka producer configuration exists at:
  src/main/java/com/quantlab/config/KafkaProducerConfig.java

Kafka topic: market.ticks.normalized (defined in ADR-0018)

TECHNOLOGY STACK:
- Java 21
- Spring Boot 3.2
- Apache Kafka 3.6 (spring-kafka 3.1)
- QuickFIX/J 2.3.0 (FIX message parsing)
- JUnit 5, Mockito 5 (testing)
- Testcontainers (integration testing with Kafka)

CODING STANDARDS:
Refer to: 04_Engineering/Coding_Guidelines.md
Key points:
- All classes must have package-level Javadoc.
- All public methods must have Javadoc with @param and @return.
- Maximum method length: 40 lines.
- No checked exceptions in service layer (wrap in runtime).
- Use record types for immutable data.
- Lombok is not approved for use. Use Java records and
  standard constructors.

DEFINITION OF DONE:
Refer to: 04_Engineering/Definition_of_Done.md
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
OBJECTIVE
═══════════════════════════════════════════════════════════════
1. Implement MarketTickNormalizer class that converts a
   QuickFIX/J Message to a MarketTick v2.3 record.
2. Implement MarketTickPublisher class that publishes a
   MarketTick to the market.ticks.normalized Kafka topic.
3. Write unit tests for MarketTickNormalizer covering all
   FIX message field mappings and error conditions.
4. Write an integration test for MarketTickPublisher using
   Testcontainers with an embedded Kafka broker.
5. Write Javadoc for all public classes and methods.
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
CONSTRAINTS
═══════════════════════════════════════════════════════════════
DO NOT:
- Modify MarketTick.java or KafkaProducerConfig.java.
- Introduce any library dependency not already in the
  approved technology stack.
- Use Lombok.
- Use checked exceptions in the service layer.
- Exceed 40 lines per method.
- Generate any class not listed in the Deliverables.
- Call any API or data source not described in this prompt.

MUST:
- Follow 04_Engineering/Coding_Guidelines.md exactly.
- Use QuickFIX/J Message API for all FIX parsing.
- Use spring-kafka KafkaTemplate for publishing.
- Generate Javadoc for all public classes and methods.
- Generate unit tests with JUnit 5 and Mockito 5.
- Generate an integration test with Testcontainers.
- Preserve all existing MarketDataPoller behavior.
- Flag all assumptions with ⚠️ ASSUMPTION notation.
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
DELIVERABLES
═══════════════════════════════════════════════════════════════
| # | Artifact                    | Format   | Location                                          |
|---|-----------------------------|----------|---------------------------------------------------|
| 1 | MarketTickNormalizer.java   | Java     | src/main/java/com/quantlab/marketdata/            |
| 2 | MarketTickPublisher.java    | Java     | src/main/java/com/quantlab/marketdata/            |
| 3 | MarketTickNormalizerTest.java| Java    | src/test/java/com/quantlab/marketdata/            |
| 4 | MarketTickPublisherIT.java  | Java     | src/test/java/com/quantlab/marketdata/            |
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
ACCEPTANCE CRITERIA
═══════════════════════════════════════════════════════════════
AC-01: MarketTickNormalizer correctly maps all FIX 4.4 Quote
       fields to MarketTick v2.3 fields.
AC-02: MarketTickNormalizer throws MarketDataException (runtime)
       when a required FIX field is missing.
AC-03: MarketTickPublisher publishes to the correct Kafka topic:
       market.ticks.normalized.
AC-04: MarketTickPublisher handles Kafka send failures by
       logging the error and throwing MarketDataException.
AC-05: Unit tests cover: valid message mapping, missing required
       field, invalid field value, null message input.
AC-06: Integration test verifies end-to-end publish and consume
       using a Testcontainers Kafka broker.
AC-07: All public classes and methods have Javadoc.
AC-08: No method exceeds 40 lines.
AC-09: No Lombok annotations used.
AC-10: No modification to MarketTick.java or KafkaProducerConfig.java.
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
DEFINITION OF DONE
═══════════════════════════════════════════════════════════════
Reference: 04_Engineering/Definition_of_Done.md

- [ ] All acceptance criteria are met
- [ ] All four files are produced
- [ ] Unit tests pass (simulated)
- [ ] Integration test structure is valid
- [ ] All public APIs have Javadoc
- [ ] No method exceeds 40 lines
- [ ] No new dependencies introduced
- [ ] Human review scheduled
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
OUTPUT FORMAT
═══════════════════════════════════════════════════════════════
- Respond in Markdown.
- Use sections: ## MarketTickNormalizer, ## MarketTickPublisher,
  ## Unit Tests, ## Integration Test, ## Assumptions.
- Wrap all Java code in ```java fenced code blocks.
- Include the full file path as a comment at the top of each
  code block: // File: src/main/java/...
- Flag assumptions: ⚠️ ASSUMPTION: [description]
- Do not include conversational prose.
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
SUCCESS CRITERIA
═══════════════════════════════════════════════════════════════
SC-01: The implementation passes code review with no Critical
       or Major findings.
SC-02: The implementation is merged to main within the sprint.
SC-03: The MarketTickNormalizer processes 500,000 ticks/second
       in the performance benchmark.
═══════════════════════════════════════════════════════════════
```

---

### 15.3 Example 3 — Code Review Prompt

```
═══════════════════════════════════════════════════════════════
PROMPT HEADER
═══════════════════════════════════════════════════════════════
PROMPT_ID     : REVIEW-2025-0044
PROMPT_TYPE   : Review Prompt
VERSION       : 1.0.0
STATUS        : Approved
OWNER         : @engineering-quality
CREATED       : 2025-03-18
UPDATED       : 2025-03-18
DEPENDENCIES  : IMPL-2025-0088
RELATED_ADRS  : ADR-0021, ADR-0018
RELATED_RFCS  : RFC-0003
TICKET        : QLAB-4201
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
MISSION
═══════════════════════════════════════════════════════════════
Perform a structured code review of the MarketTickNormalizer
and MarketTickPublisher implementation produced by
IMPL-2025-0088. Identify all findings across the nine review
dimensions defined in STD-AI-001 Section 10.
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
ROLE
═══════════════════════════════════════════════════════════════
You are acting as Reviewer. Your responsibilities are defined
in STD-AI-001 Section 5.3. You must operate within the
constraints defined for the Reviewer role.

You may flag issues and produce a structured review report.
You may NOT rewrite code without explicit instruction.
You may NOT suppress findings.
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
CONTEXT
═══════════════════════════════════════════════════════════════
REVIEW SUBJECT:
Files produced by IMPL-2025-0088:
- MarketTickNormalizer.java
- MarketTickPublisher.java
- MarketTickNormalizerTest.java
- MarketTickPublisherIT.java

APPLICABLE STANDARDS:
- STD-AI-001: Prompt Engineering Standards (this document)
- 04_Engineering/Coding_Guidelines.md
- 04_Engineering/Definition_of_Done.md
- ADR-0021: MarketTick canonical schema v2.3
- ADR-0018: Kafka configuration standards
- OWASP Secure Coding Practices

REVIEW DIMENSIONS (per STD-AI-001 Section 10.1):
Correctness, Architecture, Performance, Security,
Documentation, Testing, Maintainability, Readability,
Complexity.

SEVERITY LEVELS (per STD-AI-001 Section 10.2):
Critical, Major, Minor, Suggestion.
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
OBJECTIVE
═══════════════════════════════════════════════════════════════
1. Evaluate the implementation against all nine review
   dimensions in STD-AI-001 Section 10.1.
2. Produce a findings table categorizing every issue by
   severity, location, and rule citation.
3. Assign an overall Quality Level (QL-1 through QL-4)
   per STD-AI-001 Section 11.
4. Produce a merge recommendation: Approve, Approve with
   Conditions, or Reject.
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
CONSTRAINTS
═══════════════════════════════════════════════════════════════
DO NOT:
- Rewrite any code.
- Suppress any finding.
- Provide a positive review without substantive evidence.
- Invent findings not supported by the code.
- Omit any review dimension.

MUST:
- Cite the specific rule or standard for every finding.
- Categorize every finding by severity.
- Flag every security finding regardless of severity.
- Apply the Review Checklist from STD-AI-001 Section 14.2.
- Produce an overall Quality Level assessment.
- Produce a merge recommendation.
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
DELIVERABLES
═══════════════════════════════════════════════════════════════
| # | Artifact                | Format  | Location      |
|---|-------------------------|---------|---------------|
| 1 | Review report header    | Table   | Response body |
| 2 | Findings table          | Table   | Response body |
| 3 | Dimension summaries     | Sections| Response body |
| 4 | Quality Level           | Single  | Response body |
| 5 | Merge recommendation    | Single  | Response body |
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
ACCEPTANCE CRITERIA
═══════════════════════════════════════════════════════════════
AC-01: All nine review dimensions are covered.
AC-02: Every finding has a severity, location, description,
       and rule citation.
AC-03: All security findings are flagged with 🔒 prefix.
AC-04: A Quality Level between QL-1 and QL-4 is assigned.
AC-05: A merge recommendation is provided with rationale.
AC-06: The review checklist from STD-AI-001 Section 14.2
       is completed.
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
DEFINITION OF DONE
═══════════════════════════════════════════════════════════════
- [ ] All nine dimensions covered
- [ ] Findings table complete
- [ ] Quality Level assigned
- [ ] Merge recommendation provided
- [ ] Review checklist completed
- [ ] Human reviewer has read and agrees with the AI review
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
OUTPUT FORMAT
═══════════════════════════════════════════════════════════════
- Respond in Markdown.
- Use sections: ## Review Header, ## Findings,
  ## Dimension Analysis, ## Quality Level,
  ## Merge Recommendation, ## Review Checklist.
- Produce the findings table with columns:
  ID | Severity | Dimension | File | Line | Description | Rule
- Prefix security findings: 🔒
- Prefix performance findings: ⚡
- Prefix architecture findings: 🏗️
- Do not include conversational prose.
═══════════════════════════════════════════════════════════════

═══════════════════════════════════════════════════════════════
SUCCESS CRITERIA
═══════════════════════════════════════════════════════════════
SC-01: The review report enables the human reviewer to make
       a merge decision without reading every line of code.
SC-02: All Critical and Major findings are actionable —
       each has a clear description of what must change.
SC-03: The review is completed within one working day of
       the PR submission.
═══════════════════════════════════════════════════════════════
```

---

## 16. AI Compliance Statement

### 16.1 Mandatory Compliance

This standard is **mandatory** for all AI coding agents operating within the QuantLab engineering program. The following systems are bound by this standard without exception:

| AI System | Compliance Status | Effective Date |
|---|---|---|
| Claude Code | Mandatory | 2025-01-01 |
| ChatGPT (all models) | Mandatory | 2025-01-01 |
| Cursor AI | Mandatory | 2025-01-01 |
| GitHub Copilot | Mandatory | 2025-01-01 |
| Future AI coding agents | Mandatory | Date of first use |

### 16.2 Merge Gate

Generated code that violates any rule in this standard **must not be merged** into any branch of any QuantLab repository. This is a hard gate enforced by:

1. The engineer performing code review.
2. The CI/CD pipeline's quality gate configuration.
3. Branch protection rules requiring review approval before merge.

If a merge occurs with known violations, it constitutes a process failure and must be logged in `01_Governance/Decision_Log.md` with a remediation plan.

### 16.3 Compliance Auditing

Compliance with this standard is audited:

- **Per PR**: Through the Review Checklist (Section 14.2).
- **Per Sprint**: Through sprint retrospective quality metrics.
- **Per Quarter**: Through a formal prompt quality audit conducted by the Chief AI Officer.

Audit findings are reported to the CTO and logged in `01_Governance/Decision_Log.md`.

### 16.4 Exceptions

Exceptions to individual rules in this standard may be granted by the CTO or Chief AI Officer. All exceptions must be:

1. Documented in `01_Governance/Decision_Log.md`.
2. Time-bounded (no permanent exception without a standard update).
3. Accompanied by a risk assessment from the Risk Officer.

No exception may be granted to the AI Safety Rules in Section 13.1.

---

## 17. CTO Statement

---

> ### On Prompt Quality as a First-Class Engineering Concern
>
> *Statement by the Chief Technology Officer, QuantLab*
>
> ---
>
> When QuantLab adopted AI coding agents as a standard part of our engineering workflow, we made a deliberate choice: we would treat AI-assisted development with the same rigor we apply to every other engineering discipline.
>
> That rigor begins with prompts.
>
> A prompt is not a suggestion. A prompt is not a chat message. A prompt is the specification from which an AI system produces software. In that sense, the prompt is as important as the code itself — because it is the document that defines what the code is supposed to do, how it should behave, what constraints it must respect, and what quality it must achieve.
>
> We have learned, through experience, that the quality of an AI output is directly and causally determined by the quality of its input prompt. An engineer who writes a vague prompt and then complains about a vague implementation has not identified a failure of the AI system. They have identified a failure of their own specification.
>
> This is why prompt quality is a first-class engineering concern at QuantLab.
>
> We version our prompts. We review our prompts. We store our prompts in a registry. We trace our prompts to tickets, to ADRs, to RFCs. We measure the quality of our prompt outputs against defined quality levels. We enforce a hard merge gate: code produced by a non-compliant prompt does not enter our codebase.
>
> This is not bureaucracy. This is engineering discipline applied to a new class of tool.
>
> The engineers who master prompt engineering — who can write precise, complete, well-constrained prompts — will be the most productive engineers on our team. They will be the ones who leverage AI capacity effectively without introducing the silent risks that poorly-formed prompts create.
>
> Every engineer at QuantLab is expected to read, understand, and apply this standard. It is not optional. It is not aspirational. It is the minimum standard of professional conduct for AI-assisted engineering at this institution.
>
> Prompts define specifications. Specifications define software. Software defines QuantLab's ability to serve its clients, manage its risk, and operate with integrity.
>
> Prompt quality is not a nice-to-have. It is the foundation.
>
> — *Chief Technology Officer, QuantLab*

---

## 18. Change History

| Version | Date | Author | Status | Summary of Changes |
|---|---|---|---|---|
| 1.0.0 | 2025-01-01 | Principal AI Engineering Architect | Approved | Initial release. Establishes all sections: Purpose, Scope, Philosophy, Principles, Roles, Prompt Types, Template, Rules, Quality Levels, Versioning, Safety, Checklists, Examples, Compliance, CTO Statement. Approved by Chief AI Officer. Reviewed by CTO, Chief Quant Officer, Engineering Team. |

---

*Document ID: STD-AI-001 | Version: 1.0.0 | Status: Approved | Owner: Chief AI Officer*
*© QuantLab. All rights reserved. This is an internal governance document.*
