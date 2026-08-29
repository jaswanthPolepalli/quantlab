# Prompt Governance — QuantLab

---

## Metadata

| Field | Value |
|---|---|
| **Document** | Prompt Governance |
| **Project** | QuantLab |
| **Version** | v0.1.0 |
| **Status** | `Draft` |
| **Owner** | Technical Lead (TBD) |
| **Date** | 2026-08-27 |
| **Review Cadence** | Quarterly |

---

## Table of Contents

1. [Purpose](#1-purpose)
2. [Scope](#2-scope)
3. [Why Prompt Governance Matters](#3-why-prompt-governance-matters)
4. [Data Classification for AI Tools](#4-data-classification-for-ai-tools)
5. [Approved AI Tools](#5-approved-ai-tools)
6. [Prompt Standards](#6-prompt-standards)
7. [Prompt Library](#7-prompt-library)
8. [Prohibited Prompt Patterns](#8-prohibited-prompt-patterns)
9. [Prompt Review Process](#9-prompt-review-process)
10. [Incident Response for AI Misuse](#10-incident-response-for-ai-misuse)

---

## 1. Purpose

This document governs the use of AI language models (LLMs) and prompt-based AI tools within the QuantLab Engineering Program. It defines what data can be shared with AI tools, how prompts should be structured for quality and safety, and how AI-generated outputs are reviewed and validated.

Prompt governance is a subset of the broader AI Strategy (`05_AI/AI_Strategy.md`).

---

## 2. Scope

This policy covers:
- All uses of LLM-based AI tools (cloud or local) by QuantLab team members
- Prompts used in engineering workflows (code generation, review, documentation)
- Prompts used in research workflows (hypothesis generation, data analysis)
- Prompts used in program management (document drafting, planning)

---

## 3. Why Prompt Governance Matters

Without prompt governance:
- Confidential trading strategies may be inadvertently shared with cloud AI providers
- AI-generated content may be used without validation, introducing errors
- Inconsistent prompt quality produces inconsistent, unreliable results
- There is no audit trail of how AI was used to produce engineering artifacts

Prompt governance creates accountability, safety, and reproducibility in AI-assisted workflows.

---

## 4. Data Classification for AI Tools

All data shared with AI tools must be classified before use.

| Classification | Definition | AI Tool Permitted? |
|---|---|---|
| 🟢 **Public** | Information already publicly available | ✅ Yes — any approved tool |
| 🟡 **Internal** | Non-sensitive internal processes, standards, templates | ✅ Yes — approved tools only |
| 🟠 **Confidential** | Proprietary strategies, signals, financial data, client data | ⚠️ Local models only |
| 🔴 **Restricted** | Credentials, secrets, PII, regulated data | ❌ Never share with any AI tool |

### Decision Flowchart

```
Is the data Restricted (secrets, credentials, PII)?
  → YES → Do NOT use AI tools. Stop.
  → NO  → Is the data Confidential (strategies, signals, financial data)?
              → YES → Use only approved local models or on-premise LLMs
              → NO  → Is the tool on the Approved Tools list?
                          → YES → Proceed
                          → NO  → Get approval first
```

---

## 5. Approved AI Tools

| Tool | Category | Data Permitted | Notes |
|---|---|---|---|
| GitHub Copilot | Code assistant | Internal, Public | Do not include proprietary algorithms in context |
| Claude (Anthropic) | General assistant | Internal, Public | Review all output before use |
| ChatGPT / GPT-4 (OpenAI) | General assistant | Internal, Public | Review all output before use |
| Local LLMs (Ollama, etc.) | Code / Research | Confidential (with care) | Approved for on-device use |
| Cursor AI | Code editor | Internal, Public | Standard code review applies |

> *New AI tools require approval from the Technical Lead before use. Raise a request in the Decision Log.*

---

## 6. Prompt Standards

### 6.1 Prompt Quality Principles

**Be specific.** Vague prompts produce vague outputs.

```
# ❌ Vague
"Write a function to process data."

# ✅ Specific
"Write a Python function that takes a pandas DataFrame of OHLCV daily price data
(columns: date, open, high, low, close, volume) and returns a new DataFrame with
a 20-day rolling average of the close price. Handle missing values by skipping them.
Include type hints and a docstring."
```

**Provide context.** Tell the AI what role it is playing and what constraints apply.

```
# ✅ Contextualized
"You are a senior Python engineer working on a financial data platform.
The codebase uses strict type hints and docstrings.
Generate a function that..."
```

**Request a specific format.** Don't leave the output format to chance.

```
# ✅ Format-specified
"Return only the Python function. No explanation. Include a docstring."
```

### 6.2 Prompt Structure Template

For engineering prompts, use this structure:

```
ROLE: [Who the AI should act as]
CONTEXT: [Background the AI needs to answer well]
TASK: [Exactly what you want]
CONSTRAINTS: [What the output must or must not include]
FORMAT: [How the output should be structured]
EXAMPLE: [Optional — show what good looks like]
```

---

## 7. Prompt Library

> *High-quality, reusable prompts for common QuantLab workflows.*

### PL-001 — ADR Drafting

```
ROLE: You are a senior software architect helping to document architecture decisions.
CONTEXT: We are building a quantitative trading research platform called QuantLab.
TASK: Draft an Architecture Decision Record (ADR) for the following decision:
  [INSERT DECISION TOPIC]
CONSTRAINTS:
  - Follow the ADR template structure: Context, Options, Decision, Rationale, Consequences
  - Do not invent specific technology versions or benchmarks
  - Use placeholder text [TBD] where specific data is needed
FORMAT: Markdown document with proper headings
```

### PL-002 — Code Review Assistance

```
ROLE: You are a senior Python engineer performing a code review.
CONTEXT: This code is part of a financial data platform. Correctness is critical.
TASK: Review the following code for:
  1. Correctness and logical errors
  2. Error handling completeness
  3. Type safety issues
  4. Performance concerns
  5. Security concerns
CONSTRAINTS:
  - Flag every issue with severity: Critical / Major / Minor / Suggestion
  - Do not rewrite the code; provide specific feedback
FORMAT: Numbered list of findings with severity labels
CODE:
[PASTE CODE HERE]
```

### PL-003 — Test Case Generation

```
ROLE: You are a test engineer for a financial data platform.
CONTEXT: [Brief description of the function being tested]
TASK: Generate unit test cases for the following function.
CONSTRAINTS:
  - Include: happy path, edge cases, error cases, boundary values
  - Use pytest style
  - For financial data: include zero prices, negative values, missing data, and extreme values
  - Tests must be deterministic
FORMAT: Python code only. No explanation.
FUNCTION:
[PASTE FUNCTION HERE]
```

### PL-004 — Documentation Generation

```
ROLE: You are a technical writer for a financial engineering platform.
CONTEXT: The audience is senior engineers familiar with quantitative finance.
TASK: Write a docstring for the following function.
CONSTRAINTS:
  - Include: one-line summary, Args section, Returns section, Raises section
  - Use Google-style docstring format
  - Do not invent behavior — describe only what the code does
FORMAT: Python docstring only. No explanation.
FUNCTION:
[PASTE FUNCTION HERE]
```

---

## 8. Prohibited Prompt Patterns

The following are explicitly prohibited:

| Prohibited Pattern | Risk | Alternative |
|---|---|---|
| Including API keys, passwords, or tokens in prompts | Credential exposure | Use placeholder text |
| Pasting proprietary trading strategy logic into cloud LLMs | IP exposure | Use local models or abstract the logic |
| Sharing raw financial data (prices, positions, P&L) with cloud LLMs | Data leakage | Use synthetic or anonymized data |
| Accepting AI output without review in production code | Quality/correctness | Always review before committing |
| Using AI to generate security-critical code without expert review | Security vulnerability | Expert review required |
| Sharing customer or investor data with AI tools | Regulatory / privacy risk | Never — this is restricted data |

---

## 9. Prompt Review Process

For significant AI-assisted engineering tasks (new service design, critical algorithm, security-sensitive code):

1. **Document the prompt** used in the PR description or relevant document
2. **Review the output** with the same rigor as human-written code
3. **Note AI assistance** in commit message or PR (e.g., `[AI-assisted] feat(ingestion): ...`)
4. **Flag for extra scrutiny** — AI-assisted PRs for critical paths receive an additional reviewer

> *The goal is transparency, not restriction. Noting AI use is encouraged.*

---

## 10. Incident Response for AI Misuse

If a team member suspects that confidential or restricted data was shared with an AI tool:

1. **Immediately notify** the Technical Lead and Program Lead
2. **Document** what data was shared, with which tool, and when
3. **Assess exposure** — what data was in scope, what could the AI provider have retained?
4. **Follow the incident response process** in `07_Operations/Operational_Playbook.md`
5. **Conduct a postmortem** — how did the data sharing occur and how is it prevented in future?

> **Incidents of this type are treated as data security incidents regardless of intent.**

---

*Prompt Governance is owned by the Technical Lead. It is reviewed quarterly or following any AI-related security incident. Questions about specific tool approvals should be directed to the Technical Lead.*
