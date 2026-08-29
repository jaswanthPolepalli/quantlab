# Security Policy — QuantLab

## Supported Versions

| Version | Supported |
|---------|-----------|
| `main` branch | ✅ Active security fixes |
| `develop` branch | ✅ Active security fixes |
| All other branches | ❌ Not supported |

---

## Reporting a Vulnerability

**Do not open a public GitHub issue for security vulnerabilities.**

Please report security issues privately using one of the following channels:

1. **GitHub Private Security Advisory** (preferred):  
   Navigate to **Security → Advisories → Report a vulnerability** in this repository.

2. **Email** (if GitHub advisories are unavailable):  
   Send details to the repository maintainers listed in `quantlab/README.md`.

### What to include

- A clear description of the vulnerability and its potential impact.
- Steps to reproduce or a proof-of-concept (if safe to share).
- Affected component(s) (backend API, frontend, Python packages, CI pipeline).
- Suggested remediation, if known.

We will acknowledge receipt within **2 business days** and aim to provide a fix
or mitigation within **14 calendar days** for critical findings.

---

## Security Controls

QuantLab's CI/CD pipeline (RB-003) enforces the following automated controls
on every commit and pull request:

| Control | Tool | Policy |
|---------|------|--------|
| Secret detection | TruffleHog (verified mode) | **Blocks** the build immediately |
| SAST – Python | GitHub CodeQL (`security-and-quality` + `security-extended`) | SARIF uploaded to Security tab |
| SAST – TypeScript | GitHub CodeQL (`security-and-quality` + `security-extended`) | SARIF uploaded to Security tab |
| Python dependency audit | pip-audit | **Blocks** on CRITICAL CVEs |
| Node dependency audit | pnpm audit | **Blocks** on HIGH/CRITICAL CVEs |
| Dependency review | actions/dependency-review-action | **Blocks** PRs introducing HIGH/CRITICAL CVEs or denied licenses |
| License policy | pip-licenses + license-checker | **Blocks** GPL, LGPL, AGPL, EUPL, CPAL, OSL |
| SBOM generation | CycloneDX (Python + Node) | Merged `SBOM.json` artifact retained 30 days |
| Coverage gates | pytest-cov / Vitest | API ≥ 85 %, packages ≥ 95 % |

Scans run on every push and pull request to `main` / `develop`, plus a
**weekly scheduled scan** every Monday at 03:00 UTC.

---

## Denied Licenses

The following license families are prohibited in QuantLab dependencies:

- GPL-2.0, GPL-3.0
- LGPL-2.0, LGPL-2.1, LGPL-3.0
- AGPL-3.0
- EUPL-1.1, EUPL-1.2
- CPAL-1.0
- OSL-3.0

---

## Scope

This security policy covers:

- `quantlab/services/api/` — FastAPI backend
- `quantlab/apps/studio/` — QuantLab Studio (Next.js)
- `quantlab/apps/web/` — Public web app (Next.js)
- `quantlab/packages/` — Python data / ML pipeline packages
- `quantlab/.github/` — CI/CD pipeline definitions

---

_Last updated: 2026-08-28 · QuantLab RB-003 Supply Chain Hardening_
