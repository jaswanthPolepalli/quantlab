# Engineering Standards — QuantLab

---

## Metadata

| Field | Value |
|---|---|
| **Document ID** | STD-ENG-001 |
| **Document** | Engineering Standards |
| **Project** | QuantLab |
| **Version** | 1.0.0 |
| **Status** | `Approved` |
| **Owner** | CTO |
| **Date** | 2026-08-27 |
| **Review Cadence** | Quarterly |

---

## Table of Contents

1. [Purpose](#1-purpose)
2. [Engineering Philosophy](#2-engineering-philosophy)
3. [Engineering Principles](#3-engineering-principles)
4. [Repository Standards](#4-repository-standards)
5. [Folder Standards](#5-folder-standards)
6. [Coding Standards](#6-coding-standards)
7. [Documentation Standards](#7-documentation-standards)
8. [Git Standards](#8-git-standards)
9. [Pull Request Standards](#9-pull-request-standards)
10. [Testing Standards](#10-testing-standards)
11. [Review Standards](#11-review-standards)
12. [Architecture Standards](#12-architecture-standards)
13. [Dependency Standards](#13-dependency-standards)
14. [Error Handling](#14-error-handling)
15. [Logging Standards](#15-logging-standards)
16. [Configuration Standards](#16-configuration-standards)
17. [Security Standards](#17-security-standards)
18. [Performance Standards](#18-performance-standards)
19. [AI Engineering Standards](#19-ai-engineering-standards)
20. [Research Standards](#20-research-standards)
21. [Quality Gates](#21-quality-gates)
22. [Definition of Ready](#22-definition-of-ready)
23. [Definition of Done](#23-definition-of-done)
24. [Engineering KPIs](#24-engineering-kpis)
25. [Non-Negotiable Rules](#25-non-negotiable-rules)
26. [Scope & Enforcement](#26-scope--enforcement)

---

## 1. Purpose

This document defines the engineering standards for QuantLab.

Every engineer, AI coding agent, reviewer, and contributor must follow these standards.

The objective is to ensure that QuantLab remains:

- **Maintainable** — Code and systems are understandable and modifiable over time
- **Reproducible** — Every result, experiment, and build can be recreated exactly
- **Explainable** — Decisions, logic, and outputs are documented and traceable
- **Scalable** — Architecture supports growth without fundamental rework
- **Testable** — Every component can be verified in isolation and in integration
- **Institutional Grade** — Quality meets the standard of professional financial technology

---

## 2. Engineering Philosophy

We optimize for:

| Priority | Principle |
|---|---|
| 1 | Correctness over speed |
| 2 | Simplicity over cleverness |
| 3 | Evidence over opinion |
| 4 | Reproducibility over convenience |
| 5 | Long-term maintainability over short-term optimization |

---

## 3. Engineering Principles

### EP-001 — Architecture Before Implementation

Architecture must be designed and approved before implementation begins. No significant system is built without a documented architectural decision.

---

### EP-002 — Document Every Important Decision

Every important decision must be documented. Undocumented decisions are invisible technical debt.

> See: `03_Architecture/ADR_Index.md` for all architectural decisions.

---

### EP-003 — Single Responsibility

Every module must have a single, well-defined responsibility. A module that does too many things is a module that is hard to test, maintain, and reason about.

---

### EP-004 — Loose Coupling, High Cohesion

Systems must be designed for loose coupling between modules and high cohesion within them. Components communicate through well-defined interfaces, not internal state.

---

### EP-005 — Everything Important Is Versioned

The following must always be versioned:

- Data
- Features
- Strategies
- Experiments
- Prompts
- AI Models
- APIs

Version changes must be documented with rationale.

---

### EP-006 — Reproducibility Is Non-Negotiable

Every implementation must be reproducible. Given the same inputs, environment, and version, the system must produce the same output. This is especially critical in research, backtesting, and AI pipelines.

---

### EP-007 — Everything Must Be Observable

Systems must expose:

- **Logs** — Structured, searchable, contextual
- **Metrics** — Quantified system behaviour over time
- **Tracing** — End-to-end request traceability
- **Health Checks** — Machine-readable service health endpoints

An unobservable system cannot be operated in production.

---

## 4. Repository Standards

Every repository must contain the following files:

| File | Purpose |
|---|---|
| `README.md` | Project overview, setup, and usage |
| `CHANGELOG.md` | Version history with meaningful entries |
| `LICENSE` | Legal terms of use |
| `CODEOWNERS` | Ownership mapping for automated review assignments |
| `CONTRIBUTING.md` | Contribution guide for all contributors |
| `docs/architecture/` | Architecture overview and ADR references |

---

## 5. Folder Standards

Every folder must contain a `README.md` with:

| Section | Description |
|---|---|
| **Purpose** | What this folder contains and why it exists |
| **Owner** | Who is responsible for this folder |
| **Responsibilities** | What concerns belong here |
| **Dependencies** | What this folder depends on |
| **Public Interfaces** | What other parts of the system may use from here |

---

## 6. Coding Standards

### 6.1 General

- Write readable code — the next engineer is the primary audience
- Use self-documenting names — names should reveal intent
- No magic numbers — all literals must be named constants
- No duplicated logic — extract shared logic into reusable units
- No unnecessary abstractions — only abstract when there is a clear pattern to capture

### 6.2 Naming Conventions

| Construct | Convention | Example |
|---|---|---|
| Classes | `PascalCase` | `MarketDataIngester` |
| Functions | `camelCase` | `calculateSharpeRatio` |
| Variables | `camelCase` | `openPrice` |
| Constants | `UPPER_SNAKE_CASE` | `MAX_RETRY_COUNT` |
| Files | `kebab-case` | `market-data-service.ts` |
| Folders | `kebab-case` | `data-ingestion/` |

### 6.3 Code Quality Rules

| Rule | Standard |
|---|---|
| **Formatting** | Automated via language-appropriate formatter; zero manual formatting debates |
| **Linting** | All code passes linter checks; enforced as a CI gate |
| **Type Safety** | Strict typing enforced wherever the language supports it |
| **Error Handling** | Explicit; silent swallowing of exceptions is a defect (see Section 14) |
| **Logging** | Structured logging required in all services (see Section 15) |
| **Secrets** | Never in source code, ever (see Section 17) |

---

## 7. Documentation Standards

| Artifact | Requirement |
|---|---|
| **Public Classes** | Every public class must have documentation |
| **Public APIs** | Every endpoint documented with request, response, auth, and errors |
| **Events** | Every event must be documented with schema and semantics |
| **Configuration Options** | Every configuration option must be documented |
| **Architecture Decisions** | Every architecture decision must have an ADR |
| **Data Schemas** | Every field documented with type, nullable, description, and example |
| **Runbooks** | Required for every production service before Phase 4 |
| **Postmortems** | Required for all P1 and P2 incidents |

**Documentation is not optional.** A PR that changes behaviour without updating documentation is incomplete.

---

## 8. Git Standards

### 8.1 Branch Naming

All branches must follow the prefix convention:

| Prefix | Purpose |
|---|---|
| `feature/` | New capability or enhancement |
| `bugfix/` | Fix for a non-production defect |
| `hotfix/` | Emergency fix for a production defect |
| `release/` | Release preparation |
| `experiment/` | Exploratory engineering work |
| `research/` | Research and hypothesis testing |

**Examples:**
```
feature/equity-data-ingestion
bugfix/sharpe-ratio-calculation
hotfix/authentication-token-expiry
experiment/alternative-risk-model
research/regime-detection-hmm
```

### 8.2 Commit Message Format

All commit messages follow the **Conventional Commits** specification:

```
<type>(<scope>): <short summary>

[optional body]

[optional footer]
```

**Types:**

| Type | When to Use |
|---|---|
| `feat` | New feature |
| `fix` | Bug fix |
| `docs` | Documentation only |
| `test` | Adding or updating tests |
| `refactor` | Code change that neither fixes a bug nor adds a feature |
| `perf` | Performance improvement |
| `build` | Build system or dependency changes |
| `ci` | CI/CD pipeline changes |
| `chore` | Maintenance, tooling, non-functional changes |

**Examples:**
```
feat(ingestion): add equity OHLCV ingestion from Bloomberg feed
fix(backtest): correct transaction cost calculation for fractional shares
docs(api): add authentication guide to API reference
perf(portfolio): optimise covariance matrix computation for large universes
```

### 8.3 Branch Lifecycle

- `main` is always releasable
- Feature work happens on branches
- Branches are short-lived (target: ≤ 3 days)
- Long-lived feature branches require explicit approval from Technical Lead

---

## 9. Pull Request Standards

Every PR must include the following sections:

| Section | Description |
|---|---|
| **Purpose** | Why this PR exists |
| **Problem Statement** | What problem is being solved |
| **Solution** | How the problem is solved |
| **Tests** | What tests cover this change |
| **Documentation** | What documentation was updated |
| **Risks** | What could go wrong |
| **Rollback Strategy** | How to revert if this causes an issue |
| **Related ADR** | Link to any relevant Architecture Decision Record |
| **Related RFC** | Link to any relevant Request for Comment |
| **Related Milestone** | Link to the milestone this contributes to |

**Additional Requirements:**

- Every PR must reference at least one backlog item or task
- Every PR requires at least **one approving review** before merge
- PRs must not contain secrets, hardcoded credentials, or unresolved TODOs
- CI must pass before merge
- Keep PRs small and focused (target: ≤ 400 lines changed)

---

## 10. Testing Standards

### 10.1 Required Test Types

| Test Type | Requirement |
|---|---|
| **Unit Tests** | Required for every feature |
| **Integration Tests** | Required where applicable (service boundaries, external systems) |
| **Regression Tests** | Required — every bug must have a failing test before the fix |
| **Acceptance Tests** | Required — must satisfy defined acceptance criteria |
| **Performance Tests** | Required where applicable (performance-sensitive paths) |

### 10.2 Coverage Targets

| Component | Coverage Target |
|---|---|
| Core Libraries | > 90% |
| Business Logic | > 95% |
| Utilities | > 90% |

### 10.3 Testing Principles

- Tests must be deterministic — flaky tests are treated as defects
- Tests must run in CI
- Test data must not depend on production data
- Tests must document *what* they test in their name
- End-to-end tests must cover happy path and at least 2 error paths

---

## 11. Review Standards

Every code review must verify the following:

| Dimension | What to Check |
|---|---|
| **Architecture** | Does this align with the approved architecture? |
| **Correctness** | Does it do what the PR claims? |
| **Maintainability** | Will the next engineer understand and modify this easily? |
| **Performance** | Are there obvious performance concerns? |
| **Security** | Does this introduce any security risks? |
| **Documentation** | Is the change properly documented? |
| **Testing** | Are there adequate tests for the change? |
| **Naming** | Are names clear, accurate, and idiomatic? |
| **Complexity** | Is the complexity justified? Could it be simpler? |

### Reviewer Responsibilities

- Review within **24 hours** of request (business days)
- Provide actionable, specific feedback
- Distinguish between blocking issues and suggestions
- Approve only code you would be comfortable owning

### Author Responsibilities

- Respond to all review comments before merge
- Do not force-push after a review has started without notice
- Update tests when changing behaviour

> See review checklists at `04_Engineering/Review_Checklists/`

---

## 12. Architecture Standards

Architecture changes require the following before implementation:

| Requirement | Description |
|---|---|
| **ADR** | An Architecture Decision Record documenting the decision |
| **Review** | Architecture review by the Technical Lead |
| **Approval** | Explicit approval before implementation begins |
| **Architecture Version Update** | Update the Architecture Index if the change is significant |

> See: `03_Architecture/Architecture_Index.md` and `03_Architecture/ADR_Index.md`

---

## 13. Dependency Standards

- Avoid unnecessary dependencies — prefer standard libraries
- New dependencies require Technical Lead approval

Every external dependency must be documented with:

| Field | Description |
|---|---|
| **Purpose** | Why this dependency is needed |
| **Owner** | Who maintains this library |
| **License** | License type and compatibility confirmation |
| **Risk Assessment** | Maturity, maintenance status, and CVE history |

| Standard | Requirement |
|---|---|
| **Pinned Versions** | All dependencies pinned to exact versions in production |
| **License Compliance** | All dependencies must have a compatible open-source license |
| **Vulnerability Scanning** | Automated CVE scanning in CI pipeline |
| **Dependency Updates** | Scheduled monthly review of dependency versions |

---

## 14. Error Handling

Errors must:

- Be **actionable** — the error message tells the reader what to do
- Contain **context** — include relevant state, identifiers, and operation
- **Never hide root cause** — wrap errors with context, never replace them
- **Never fail silently** — every error must be logged and handled explicitly

```
# Good
raise DataIngestionError(
    f"Failed to ingest OHLCV data for symbol={symbol}, date={date}. "
    f"Upstream returned status={status_code}."
) from original_exception

# Bad
except Exception:
    pass  # Never do this
```

---

## 15. Logging Standards

Every service must log the following events:

| Event | Description |
|---|---|
| **Startup** | Service start with version, config summary, and environment |
| **Shutdown** | Graceful shutdown with reason |
| **Configuration** | Active configuration at startup (secrets redacted) |
| **Errors** | All errors with full context and stack trace |
| **Warnings** | All warnings with context |
| **Major Events** | Key business events (e.g. job started, job completed, data loaded) |
| **Performance Metrics** | Latency, throughput, and resource usage at key operations |

**Logging Requirements:**

- Structured logging (JSON) required in all services
- Every log entry must include: `timestamp`, `level`, `service`, `correlation_id`, `message`
- No sensitive data (secrets, PII, credentials) in logs
- Log levels used correctly: `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`

---

## 16. Configuration Standards

| Requirement | Description |
|---|---|
| **Nothing Hardcoded** | No hardcoded values in source code |
| **Everything Configurable** | All tuneable parameters exposed as configuration |
| **Environment Driven** | Configuration varies by environment (dev, staging, prod) |
| **Typed Configuration** | Configuration objects are typed, not raw dictionaries |
| **Validated Configuration** | Configuration is validated at startup; invalid config fails fast |

---

## 17. Security Standards

| Standard | Requirement |
|---|---|
| **Secrets Management** | Secrets never committed to source control; use environment variables or secrets manager |
| **Environment Isolation** | Development, staging, and production are fully isolated |
| **Least Privilege** | All service accounts and user roles follow least-privilege principle |
| **Authentication** | All internal APIs require authentication |
| **Authorization** | Principle of least privilege enforced on all roles |
| **Encryption** | All data encrypted in transit (TLS 1.2+) and at rest |
| **Input Validation** | All external inputs validated and sanitized |
| **Dependency Scanning** | All third-party dependencies scanned for known CVEs |
| **Security Reviews** | Security reviews conducted before production releases |
| **Audit Logging** | All authentication events and data access logged |

---

## 18. Performance Standards

| Standard | Requirement |
|---|---|
| **Measure First** | Profile before optimising — no premature optimisation |
| **Benchmark Before Changing** | Establish a baseline before making performance changes |
| **Document Trade-offs** | All performance decisions document the trade-offs made |
| **Regression Detection** | Performance regressions detected in CI before Phase 4 |
| **SLO Targets** | P99 latency targets defined per service in SLO documents |
| **Resource Limits** | Memory and CPU limits defined for all containerised services |

---

## 19. AI Engineering Standards

### Constraints — AI Must Never:

- Approve production deployments
- Override governance processes
- Bypass validation or safety checks
- Hide uncertainty or low confidence

### Requirements — Every AI Output Must Include:

| Field | Description |
|---|---|
| **Confidence** | Quantified or qualified confidence level |
| **Evidence** | The data or reasoning supporting the output |
| **Reasoning** | Explanation of how the conclusion was reached |
| **Limitations** | Known limitations, assumptions, and edge cases |

> See: `05_AI/AI_Strategy.md` and `05_AI/Prompt_Governance.md`

---

## 20. Research Standards

Every experiment must:

- Be **reproducible** — given the same code and data, produce the same result
- **Record versions** — code version, data version, library versions
- **Record assumptions** — all assumptions made during the experiment
- **Record failures** — negative results are as valuable as positive ones
- **Record limitations** — boundary conditions and known weaknesses

> See: `06_Research/Experiment_Index.md` and `06_Research/Research_Strategy.md`

---

## 21. Quality Gates

Every milestone must pass the following reviews before it is considered complete:

| Gate | Description |
|---|---|
| **Product Review** | Product requirements and acceptance criteria satisfied |
| **Architecture Review** | Architecture is sound, documented, and approved |
| **Engineering Review** | Code meets all standards in this document |
| **Testing Review** | Coverage targets met; all test types present and passing |
| **Documentation Review** | All documentation updated and accurate |

---

## 22. Definition of Ready

A task is **Ready** for development only when:

- [ ] Requirements are complete and unambiguous
- [ ] Architecture is approved (or explicitly exempted for minor tasks)
- [ ] Acceptance criteria are defined and measurable
- [ ] Dependencies are identified and available
- [ ] Risks are documented

---

## 23. Definition of Done

A milestone is **Done** only when **all** of the following are true:

- [ ] Implementation is complete
- [ ] All tests pass (unit, integration, acceptance)
- [ ] Documentation is updated
- [ ] CI pipeline passes
- [ ] Review is approved
- [ ] All acceptance criteria are satisfied
- [ ] No critical issues remain open

---

## 24. Engineering KPIs

The following KPIs are tracked to measure engineering health:

| KPI | Description |
|---|---|
| **Architecture Stability** | Rate of unplanned architecture changes |
| **Test Coverage** | Coverage percentage per component vs. targets |
| **Build Success Rate** | Percentage of CI builds passing |
| **Documentation Coverage** | Percentage of public APIs and modules with documentation |
| **Review Time** | Average time from PR open to merge |
| **Technical Debt** | Tracked items in debt register |
| **Research Reproducibility** | Percentage of experiments that can be reproduced independently |

---

## 25. Non-Negotiable Rules

The following rules have no exceptions:

1. **No undocumented architecture changes** — every architecture change requires an ADR
2. **No untested production code** — every production path must have tests
3. **No undocumented APIs** — every API endpoint must be documented
4. **No hidden assumptions** — all assumptions must be stated explicitly
5. **No irreversible data mutations** — all data operations must be reversible or append-only
6. **No duplicated business logic** — shared logic must be extracted and centralised

Violations of these rules are not style issues — they are defects.

---

## 26. Scope & Enforcement

### Scope

These standards apply to:

- All source code written for QuantLab
- All infrastructure-as-code
- All data pipelines and transformation logic
- All configuration and environment management
- All team members, AI agents, and contributors working on QuantLab

### Enforcement Mechanisms

| Mechanism | Description |
|---|---|
| **CI Gates** | Linting, tests, and security scans must pass before merge |
| **PR Review** | Mandatory approval required before merge |
| **Architecture Reviews** | All significant architectural changes reviewed by Technical Lead |
| **Quarterly Standards Review** | This document reviewed and updated quarterly |
| **Retrospectives** | Standards violations discussed in retrospectives, not blamed |

Standards violations that are systemic trigger a process review. The goal is to improve systems, not punish individuals.

---

## Engineering Motto

> **Build capabilities, not features.**

---

## CTO Statement

> Every line of code should make QuantLab more understandable, more reliable, and more reproducible than it was yesterday.
>
> If a change improves functionality but reduces engineering quality, it should be reconsidered.
>
> Engineering excellence compounds over time.

---

*Engineering Standards STD-ENG-001 is owned by the CTO. Amendments require an RFC with at least 5 business days open for comment.*
