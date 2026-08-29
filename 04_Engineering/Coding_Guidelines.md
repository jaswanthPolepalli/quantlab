# Coding Guidelines — QuantLab

---

## Metadata

| Field | Value |
|---|---|
| **Document** | Coding Guidelines |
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
3. [General Principles](#3-general-principles)
4. [Naming Conventions](#4-naming-conventions)
5. [Code Structure & Organization](#5-code-structure--organization)
6. [Error Handling](#6-error-handling)
7. [Logging](#7-logging)
8. [Comments & Documentation](#8-comments--documentation)
9. [Data Handling Guidelines](#9-data-handling-guidelines)
10. [Financial Computation Guidelines](#10-financial-computation-guidelines)
11. [Testing Guidelines](#11-testing-guidelines)
12. [Anti-Patterns to Avoid](#12-anti-patterns-to-avoid)

---

## 1. Purpose

This document defines the coding standards and guidelines for all code written in the QuantLab program. Consistent code is easier to read, review, debug, and maintain. These guidelines apply regardless of which language or framework is used.

Language-specific guidelines will be appended to this document once the technology stack is defined in Phase 1 (ADR-003).

---

## 2. Scope

These guidelines apply to all production code, test code, scripts, and infrastructure-as-code produced for QuantLab.

---

## 3. General Principles

### Clarity First
> *Code is read far more often than it is written. Optimize for the reader.*

- Write code as if the person reading it has no context about what you were thinking
- Prefer explicit over implicit
- Prefer readable over concise when they conflict

### Single Responsibility
> *Each function, class, and module does one thing and does it well.*

- Functions should do one thing
- If a function needs a comment to explain what it does, consider breaking it up
- A function that is hard to name is probably doing too many things

### Immutability by Default
> *Mutating shared state is the root of most concurrency bugs.*

- Prefer immutable data structures where possible
- Clearly mark mutable state as mutable
- Avoid global mutable state

---

## 4. Naming Conventions

> *(Language-specific casing rules will be added after ADR-003.)*

### Universal Naming Rules

| Entity | Convention |
|---|---|
| Variables | Descriptive nouns; no single letters except in well-established idioms (e.g., `i` in loops) |
| Functions / Methods | Verb-noun pattern (e.g., `calculate_returns`, `fetch_price_data`) |
| Boolean variables | Prefix with `is_`, `has_`, `can_`, `should_` (e.g., `is_valid`, `has_data`) |
| Constants | Uppercase with underscores (e.g., `MAX_RETRY_COUNT`) |
| Classes | Descriptive noun (e.g., `PriceDataIngester`, `BacktestEngine`) |
| Files / Modules | Lowercase with underscores; descriptive of contents |
| Test files | Prefixed or suffixed with `test_` or `_test` |

### Naming Anti-Patterns

| Anti-Pattern | Problem | Alternative |
|---|---|---|
| `data`, `result`, `temp`, `obj` | No meaning | Use a descriptive name |
| `d`, `x`, `y`, `tmp` | Single letter (outside math context) | Spell it out |
| `doThing()`, `process()` | Vague verb | `normalize_price_series()` |
| `flag`, `status` | Ambiguous boolean | `is_market_open`, `has_missing_data` |
| `Manager`, `Handler`, `Helper` | Catch-all classes | Be specific about what it manages |

---

## 5. Code Structure & Organization

### Function Length
- Target: ≤ 30 lines per function
- Hard limit: 60 lines (requires Technical Lead exception)
- If a function exceeds 30 lines, consider whether it has a single responsibility

### File Length
- Target: ≤ 300 lines per file
- Hard limit: 500 lines (requires review comment)
- Large files are a signal that modules need to be split

### Module / Package Organization
- Group by domain, not by type
- `data/ingestion/`, `data/validation/`, `research/backtesting/` — not `models/`, `utils/`, `helpers/`
- Avoid deep nesting (target: ≤ 3 levels of package nesting)

### Import Organization
1. Standard library imports
2. Third-party library imports
3. Internal project imports

---

## 6. Error Handling

### Principles

- **Fail loudly** — raise an error immediately when something is wrong
- **Never silently swallow exceptions** — catch and log at minimum; re-raise if you can't handle it
- **Fail at the boundary** — validate inputs at the entry point of every function and service

### Required Patterns

```
# ✅ Correct — explicit error with context
if price <= 0:
    raise ValueError(f"Invalid price: {price}. Price must be positive.")

# ❌ Wrong — silent failure
if price <= 0:
    price = 0  # Just fix it silently

# ✅ Correct — catch, log, re-raise
try:
    result = fetch_data(symbol)
except DataFetchError as e:
    logger.error("Failed to fetch data for %s: %s", symbol, e)
    raise

# ❌ Wrong — catch and swallow
try:
    result = fetch_data(symbol)
except Exception:
    pass
```

### Error Message Standards

Error messages must answer:
1. **What** went wrong
2. **Where** it went wrong (context: symbol, date, parameter values)
3. **Why** it is an error (the contract that was violated)

---

## 7. Logging

### Logging Levels

| Level | When to Use |
|---|---|
| `DEBUG` | Detailed diagnostic information for development; not in production by default |
| `INFO` | Normal operational events (service started, job completed) |
| `WARNING` | Something unexpected but recoverable happened |
| `ERROR` | An operation failed; requires attention |
| `CRITICAL` | System is in a dangerous state; requires immediate action |

### Logging Standards

- Use **structured logging** (JSON format) in all production services
- Log at the right level — do not use ERROR for expected failures
- Include context in every log message (symbol, date, request ID, etc.)
- Never log secrets, credentials, PII, or raw financial data at DEBUG or higher

### What to Log

| Event | Level |
|---|---|
| Service start / stop | INFO |
| Job / pipeline start / completion | INFO |
| Data quality warning | WARNING |
| Failed external call (retrying) | WARNING |
| Failed external call (giving up) | ERROR |
| Invalid input data | WARNING or ERROR |
| Unexpected exception | ERROR |
| Authentication failure | WARNING |
| Performance SLO breach | WARNING or ERROR |

---

## 8. Comments & Documentation

### When to Comment

- **Complex business logic** — explain the financial rule or algorithmic reason
- **Non-obvious implementations** — explain *why*, not *what*
- **Workarounds** — always document why a workaround was necessary and link to the issue

### When NOT to Comment

- Don't comment obvious code — `i = i + 1  # increment i`
- Don't use comments to explain badly-named variables — fix the name instead
- Don't leave commented-out code — use version control

### Docstring Standards

Every public function, class, and module must have a docstring that includes:
- One-line summary of purpose
- Arguments with types and descriptions
- Return value with type and description
- Exceptions that may be raised
- Example usage (for complex or critical functions)

---

## 9. Data Handling Guidelines

These guidelines are critical in a financial context.

| Guideline | Reason |
|---|---|
| **Validate data at ingestion** | Do not propagate bad data into the system |
| **Use decimal types for financial values** | Floating point arithmetic is unsuitable for financial calculations |
| **Always track data provenance** | Every data point must reference its source and timestamp |
| **Never modify raw data** | Raw data is read-only; transformations create new datasets |
| **Handle missing data explicitly** | Never treat NaN or None as zero; make missing data visible |
| **Document time zone assumptions** | All timestamps must have explicit time zone context |
| **Use point-in-time correct lookups** | Never use future data in historical computations |

---

## 10. Financial Computation Guidelines

Special rules apply to financial computation given the economic consequences of errors.

| Rule | Standard |
|---|---|
| **Price arithmetic** | Use decimal arithmetic; avoid floating point for monetary values |
| **Return calculations** | Document whether returns are arithmetic or logarithmic |
| **Look-ahead bias** | Any function using future data must be clearly marked and never used in backtesting |
| **Survivorship bias** | Data queries must account for delisted and historical securities |
| **Transaction costs** | Backtests must include transaction cost modeling; zero-cost backtests are not valid |
| **Benchmark comparison** | All strategy performance must be compared to an appropriate benchmark |
| **Statistical significance** | All research claims must include confidence intervals and significance tests |

---

## 11. Testing Guidelines

| Guideline | Standard |
|---|---|
| **Test names** | Describe exactly what the test verifies: `test_returns_empty_list_when_no_data_available` |
| **One assertion per test** | Each test verifies one behavior (use multiple tests for multiple behaviors) |
| **Arrange-Act-Assert** | Structure tests with setup, execution, and assertion clearly separated |
| **No test interdependency** | Tests must pass in any order and not depend on each other's side effects |
| **Use fixtures for test data** | Centralize test data; do not hardcode raw values inline |
| **Mock external dependencies** | Tests must not call external APIs, databases, or file systems without explicit intent |
| **Financial test data** | Test data must include edge cases: zero prices, negative returns, missing data, market halts |

---

## 12. Anti-Patterns to Avoid

| Anti-Pattern | Why It's Problematic | What to Do Instead |
|---|---|---|
| God classes / God functions | Unmaintainable, untestable | Single responsibility |
| Magic numbers | Unreadable, fragile | Named constants |
| Boolean parameters | Confusing at call site | Use enums or separate functions |
| Deep nesting (> 3 levels) | Hard to read and reason about | Extract to functions |
| Catch-all exception handlers | Hides real errors | Catch specific exceptions |
| Mutable default arguments | Causes unexpected shared state | Use `None` as default, initialize in body |
| Premature optimization | Complex code, wrong bottleneck | Profile first, optimize second |
| `print()` for debugging | Left in production code | Use the logging framework |
| Commented-out code | Pollutes codebase | Delete it; git has history |
| `TODO` without an issue | Forgotten forever | Link to a tracked issue |

---

*These Coding Guidelines are owned by the Technical Lead. Language-specific appendices will be added after the technology stack is defined in Phase 1. Guidelines are reviewed quarterly.*
