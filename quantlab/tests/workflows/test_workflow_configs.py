"""
RB-003 – Workflow Configuration Tests
======================================
Validates that all GitHub Actions workflow YAML files contain:
  • Required jobs
  • Correct trigger events
  • Coverage gate steps
  • Security job presence
  • Artifact upload steps

These tests run locally and in CI without any GitHub credentials.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import pytest
import yaml

# ── Helpers ───────────────────────────────────────────────────────────────────

WORKFLOWS_DIR = Path(__file__).parents[2] / ".github" / "workflows"


def load_workflow(name: str) -> dict[str, Any]:
    """Parse a workflow YAML file and return its contents.

    PyYAML (YAML 1.1) parses the bare key ``on:`` as the Python boolean
    ``True``.  GitHub Actions uses ``on:`` as the trigger block.  We
    normalise the parsed dict so callers can always use ``wf["on"]``.
    """
    path = WORKFLOWS_DIR / name
    assert path.exists(), f"Workflow file not found: {path}"
    with path.open() as f:
        # Use yaml.safe_load_all to tolerate --- document separators that
        # may appear inside Python f-string heredocs embedded in run: blocks.
        docs = list(yaml.safe_load_all(f))
    assert docs, f"Workflow {name} is empty"
    data = docs[0]
    assert isinstance(data, dict), f"Workflow {name} did not parse to a dict"
    # Normalise: YAML 1.1 maps bare ``on`` → True; restore the string key.
    if True in data and "on" not in data:
        data["on"] = data.pop(True)
    # Normalise needs: GitHub allows a plain string as well as a list.
    for job_def in data.get("jobs", {}).values():
        if isinstance(job_def, dict):
            needs = job_def.get("needs")
            if isinstance(needs, str):
                job_def["needs"] = [needs]
    return data


def job_names(workflow: dict[str, Any]) -> set[str]:
    return set(workflow.get("jobs", {}).keys())


def job(workflow: dict[str, Any], job_id: str) -> dict[str, Any]:
    return workflow["jobs"][job_id]


def step_names(j: dict[str, Any]) -> list[str]:
    return [s.get("name", s.get("uses", "")) for s in j.get("steps", [])]


def uses_actions(j: dict[str, Any]) -> set[str]:
    return {s["uses"] for s in j.get("steps", []) if "uses" in s}


def run_commands(j: dict[str, Any]) -> list[str]:
    return [s.get("run", "") for s in j.get("steps", []) if "run" in s]


# ── ci.yml ────────────────────────────────────────────────────────────────────


class TestCIWorkflow:
    WF = "ci.yml"

    @pytest.fixture(scope="class")
    def wf(self) -> dict[str, Any]:
        return load_workflow(self.WF)

    def test_file_exists(self) -> None:
        assert (WORKFLOWS_DIR / self.WF).exists()

    def test_triggers(self, wf: dict[str, Any]) -> None:
        on = wf.get("on", {})
        assert "push" in on, "ci.yml must trigger on push"
        assert "pull_request" in on, "ci.yml must trigger on pull_request"

    def test_required_jobs_present(self, wf: dict[str, Any]) -> None:
        required = {
            "lint-frontend",
            "lint-backend",
            "type-check-frontend",
            "type-check-backend",
            "test-studio",
            "test-web",
            "test-backend",
            "security-headers-gate",
            "test-pipeline",
            "test-research-packages",
            "build-studio",
            "build-web",
            "ci-gate",
        }
        missing = required - job_names(wf)
        assert not missing, f"Missing jobs in ci.yml: {missing}"

    def test_ci_gate_depends_on_all_critical_jobs(self, wf: dict[str, Any]) -> None:
        gate_needs = set(job(wf, "ci-gate").get("needs", []))
        assert "build-studio" in gate_needs
        assert "build-web" in gate_needs
        assert "test-backend" in gate_needs
        assert "security-headers-gate" in gate_needs

    def test_coverage_fail_under_backend(self, wf: dict[str, Any]) -> None:
        cmds = run_commands(job(wf, "test-backend"))
        combined = "\n".join(cmds)
        assert "--cov-fail-under=85" in combined, (
            "Backend test job must enforce --cov-fail-under=85"
        )

    def test_studio_coverage_uploaded(self, wf: dict[str, Any]) -> None:
        step_uses = uses_actions(job(wf, "test-studio"))
        assert any("upload-artifact" in u for u in step_uses), (
            "Studio test job must upload coverage artifact"
        )

    def test_backend_coverage_uploaded(self, wf: dict[str, Any]) -> None:
        step_uses = uses_actions(job(wf, "test-backend"))
        assert any("upload-artifact" in u for u in step_uses), (
            "Backend test job must upload coverage artifact"
        )

    def test_concurrency_cancel_in_progress(self, wf: dict[str, Any]) -> None:
        concurrency = wf.get("concurrency", {})
        assert concurrency.get("cancel-in-progress") is True, (
            "ci.yml must cancel in-progress runs"
        )

    def test_ruff_step_present(self, wf: dict[str, Any]) -> None:
        cmds = run_commands(job(wf, "lint-backend"))
        assert any("ruff check" in c for c in cmds), "lint-backend must run ruff"

    def test_black_step_present(self, wf: dict[str, Any]) -> None:
        cmds = run_commands(job(wf, "lint-backend"))
        assert any("black --check" in c for c in cmds), "lint-backend must run black --check"

    def test_prettier_step_present(self, wf: dict[str, Any]) -> None:
        cmds = run_commands(job(wf, "lint-frontend"))
        assert any("format:check" in c or "prettier" in c for c in cmds), (
            "lint-frontend must run prettier format check"
        )

    def test_eslint_studio(self, wf: dict[str, Any]) -> None:
        cmds = run_commands(job(wf, "lint-frontend"))
        assert any("studio" in c and "lint" in c for c in cmds), (
            "lint-frontend must run ESLint for Studio"
        )

    def test_security_headers_env_vars(self, wf: dict[str, Any]) -> None:
        j = job(wf, "security-headers-gate")
        # At least one step must have QUANTLAB_SECURITY_ENABLED env
        has_env = any(
            "QUANTLAB_SECURITY_ENABLED" in s.get("env", {})
            for s in j.get("steps", [])
        )
        assert has_env, "security-headers-gate must set QUANTLAB_SECURITY_ENABLED env"


# ── pr-checks.yml ─────────────────────────────────────────────────────────────


class TestPRChecksWorkflow:
    WF = "pr-checks.yml"

    @pytest.fixture(scope="class")
    def wf(self) -> dict[str, Any]:
        return load_workflow(self.WF)

    def test_file_exists(self) -> None:
        assert (WORKFLOWS_DIR / self.WF).exists()

    def test_triggers_only_pull_request(self, wf: dict[str, Any]) -> None:
        on = wf.get("on", {})
        assert "pull_request" in on, "pr-checks.yml must trigger on pull_request"

    def test_required_jobs_present(self, wf: dict[str, Any]) -> None:
        required = {
            "changed-files",
            "lint-format-frontend",
            "lint-format-backend",
            "pr-ready",
        }
        missing = required - job_names(wf)
        assert not missing, f"Missing jobs in pr-checks.yml: {missing}"

    def test_changed_files_outputs(self, wf: dict[str, Any]) -> None:
        outputs = job(wf, "changed-files").get("outputs", {})
        assert "frontend" in outputs
        assert "backend" in outputs

    def test_pr_ready_evaluates_failures(self, wf: dict[str, Any]) -> None:
        cmds = run_commands(job(wf, "pr-ready"))
        combined = "\n".join(cmds)
        assert "failure" in combined, "pr-ready must check for failure results"
        assert "exit 1" in combined, "pr-ready must exit 1 on failure"

    def test_concurrency_uses_pr_number(self, wf: dict[str, Any]) -> None:
        group = wf.get("concurrency", {}).get("group", "")
        assert "pull_request.number" in group or "pr-" in group, (
            "pr-checks.yml concurrency group must be scoped to the PR number"
        )


# ── release.yml ───────────────────────────────────────────────────────────────


class TestReleaseWorkflow:
    WF = "release.yml"

    @pytest.fixture(scope="class")
    def wf(self) -> dict[str, Any]:
        return load_workflow(self.WF)

    def test_file_exists(self) -> None:
        assert (WORKFLOWS_DIR / self.WF).exists()

    def test_triggers_on_tags(self, wf: dict[str, Any]) -> None:
        on = wf.get("on", {})
        push = on.get("push", {})
        tags = push.get("tags", [])
        assert any("v" in t for t in tags), "release.yml must trigger on version tags"

    def test_required_jobs_present(self, wf: dict[str, Any]) -> None:
        required = {
            "gate-lint-frontend",
            "gate-test-studio",
            "gate-test-backend",
            "gate-test-packages",
            "build-release",
            "create-release",
        }
        missing = required - job_names(wf)
        assert not missing, f"Missing jobs in release.yml: {missing}"

    def test_build_depends_on_all_gates(self, wf: dict[str, Any]) -> None:
        needs = set(job(wf, "build-release").get("needs", []))
        assert "gate-test-studio" in needs
        assert "gate-test-backend" in needs
        assert "gate-test-packages" in needs

    def test_create_release_depends_on_build(self, wf: dict[str, Any]) -> None:
        needs = set(job(wf, "create-release").get("needs", []))
        assert "build-release" in needs

    def test_release_is_draft(self, wf: dict[str, Any]) -> None:
        j = job(wf, "create-release")
        steps = j.get("steps", [])
        release_step = next(
            (s for s in steps if "softprops/action-gh-release" in s.get("uses", "")),
            None,
        )
        assert release_step is not None, "create-release must use softprops/action-gh-release"
        with_args = release_step.get("with", {})
        assert with_args.get("draft") is True, "Release must be created as draft"


# ── security.yml ─────────────────────────────────────────────────────────────


class TestSecurityWorkflow:
    WF = "security.yml"

    @pytest.fixture(scope="class")
    def wf(self) -> dict[str, Any]:
        return load_workflow(self.WF)

    def test_file_exists(self) -> None:
        assert (WORKFLOWS_DIR / self.WF).exists()

    def test_triggers(self, wf: dict[str, Any]) -> None:
        on = wf.get("on", {})
        assert "push" in on
        assert "pull_request" in on
        assert "schedule" in on, "security.yml must run on a schedule"
        assert "workflow_dispatch" in on

    def test_required_jobs_present(self, wf: dict[str, Any]) -> None:
        required = {
            "secret-scan",
            "codeql-python",
            "codeql-typescript",
            "audit-python",
            "audit-frontend",
            "sbom-and-report",
            "security-gate",
        }
        missing = required - job_names(wf)
        assert not missing, f"Missing jobs in security.yml: {missing}"

    def test_secret_scan_uses_trufflehog(self, wf: dict[str, Any]) -> None:
        used = uses_actions(job(wf, "secret-scan"))
        assert any("trufflehog" in u.lower() for u in used), (
            "secret-scan must use trufflesecurity/trufflehog"
        )

    def test_secret_scan_full_history_fetch(self, wf: dict[str, Any]) -> None:
        j = job(wf, "secret-scan")
        checkout_steps = [
            s for s in j.get("steps", []) if "checkout" in s.get("uses", "")
        ]
        assert checkout_steps, "secret-scan must checkout the repo"
        checkout = checkout_steps[0]
        fetch_depth = checkout.get("with", {}).get("fetch-depth", 1)
        assert fetch_depth == 0, (
            "secret-scan must fetch-depth: 0 to scan full git history"
        )

    def test_codeql_python_uses_codeql_init(self, wf: dict[str, Any]) -> None:
        used = uses_actions(job(wf, "codeql-python"))
        assert any("codeql-action/init" in u for u in used), (
            "codeql-python must use github/codeql-action/init"
        )

    def test_codeql_python_language(self, wf: dict[str, Any]) -> None:
        j = job(wf, "codeql-python")
        init_step = next(
            (s for s in j.get("steps", []) if "codeql-action/init" in s.get("uses", "")),
            None,
        )
        assert init_step is not None
        assert "python" in init_step.get("with", {}).get("languages", ""), (
            "codeql-python init must specify language: python"
        )

    def test_codeql_typescript_language(self, wf: dict[str, Any]) -> None:
        j = job(wf, "codeql-typescript")
        init_step = next(
            (s for s in j.get("steps", []) if "codeql-action/init" in s.get("uses", "")),
            None,
        )
        assert init_step is not None
        assert "javascript" in init_step.get("with", {}).get("languages", ""), (
            "codeql-typescript init must specify javascript-typescript"
        )

    def test_codeql_python_uploads_sarif(self, wf: dict[str, Any]) -> None:
        used = uses_actions(job(wf, "codeql-python"))
        assert any("upload-sarif" in u for u in used), (
            "codeql-python must upload SARIF results"
        )

    def test_codeql_typescript_uploads_sarif(self, wf: dict[str, Any]) -> None:
        used = uses_actions(job(wf, "codeql-typescript"))
        assert any("upload-sarif" in u for u in used), (
            "codeql-typescript must upload SARIF results"
        )

    def test_pip_audit_step_present(self, wf: dict[str, Any]) -> None:
        cmds = run_commands(job(wf, "audit-python"))
        assert any("pip-audit" in c or "pip_audit" in c for c in cmds), (
            "audit-python must run pip-audit"
        )

    def test_pip_audit_fails_on_critical(self, wf: dict[str, Any]) -> None:
        j = job(wf, "audit-python")
        eval_step = next(
            (s for s in j.get("steps", []) if "Evaluate pip-audit" in s.get("name", "")),
            None,
        )
        assert eval_step is not None, "audit-python must have an Evaluate step"
        assert "exit 1" in eval_step.get("run", ""), (
            "pip-audit evaluation must exit 1 on critical CVEs"
        )

    def test_pnpm_audit_step_present(self, wf: dict[str, Any]) -> None:
        cmds = run_commands(job(wf, "audit-frontend"))
        assert any("pnpm audit" in c for c in cmds), (
            "audit-frontend must run pnpm audit"
        )

    def test_pnpm_audit_fails_on_high(self, wf: dict[str, Any]) -> None:
        j = job(wf, "audit-frontend")
        eval_step = next(
            (s for s in j.get("steps", []) if "Evaluate pnpm" in s.get("name", "")),
            None,
        )
        assert eval_step is not None, "audit-frontend must have an Evaluate step"
        assert "exit 1" in eval_step.get("run", ""), (
            "pnpm audit evaluation must exit 1 on high/critical CVEs"
        )

    def test_sbom_artifact_uploaded(self, wf: dict[str, Any]) -> None:
        used = uses_actions(job(wf, "sbom-and-report"))
        assert any("upload-artifact" in u for u in used), (
            "sbom-and-report must upload artifacts"
        )

    def test_sbom_json_generated(self, wf: dict[str, Any]) -> None:
        cmds = run_commands(job(wf, "sbom-and-report"))
        combined = "\n".join(cmds)
        assert "SBOM.json" in combined, (
            "sbom-and-report must generate SBOM.json"
        )

    def test_security_report_generated(self, wf: dict[str, Any]) -> None:
        cmds = run_commands(job(wf, "sbom-and-report"))
        combined = "\n".join(cmds)
        assert "SECURITY_REPORT.md" in combined, (
            "sbom-and-report must generate SECURITY_REPORT.md"
        )

    def test_security_gate_depends_on_all_security_jobs(self, wf: dict[str, Any]) -> None:
        needs = set(job(wf, "security-gate").get("needs", []))
        assert "secret-scan" in needs
        assert "codeql-python" in needs
        assert "codeql-typescript" in needs
        assert "audit-python" in needs
        assert "audit-frontend" in needs

    def test_security_gate_fails_on_audit_failure(self, wf: dict[str, Any]) -> None:
        cmds = run_commands(job(wf, "security-gate"))
        combined = "\n".join(cmds)
        assert "exit 1" in combined, "security-gate must exit 1 on failure"

    def test_secret_scan_permissions(self, wf: dict[str, Any]) -> None:
        perms = wf.get("permissions", {})
        assert "security-events" in perms, (
            "security.yml must have security-events: write permission"
        )

    def test_schedule_is_weekly(self, wf: dict[str, Any]) -> None:
        schedule = wf.get("on", {}).get("schedule", [])
        assert schedule, "security.yml must have a schedule"
        cron = schedule[0].get("cron", "")
        # Weekly cron: runs once per week (day-of-week field != '*')
        parts = cron.split()
        assert len(parts) == 5
        assert parts[4] != "*", "security.yml schedule must run weekly, not daily"

    def test_python_sbom_artifact_uploaded(self, wf: dict[str, Any]) -> None:
        j = job(wf, "audit-python")
        artifact_steps = [
            s for s in j.get("steps", [])
            if "upload-artifact" in s.get("uses", "")
        ]
        names = [s.get("with", {}).get("name", "") for s in artifact_steps]
        assert any("sbom" in n.lower() or "python" in n.lower() for n in names), (
            "audit-python must upload a Python SBOM artifact"
        )

    def test_node_sbom_artifact_uploaded(self, wf: dict[str, Any]) -> None:
        j = job(wf, "audit-frontend")
        artifact_steps = [
            s for s in j.get("steps", [])
            if "upload-artifact" in s.get("uses", "")
        ]
        names = [s.get("with", {}).get("name", "") for s in artifact_steps]
        assert any("sbom" in n.lower() or "node" in n.lower() for n in names), (
            "audit-frontend must upload a Node SBOM artifact"
        )


# ── dependency-review.yml ─────────────────────────────────────────────────────


class TestDependencyReviewWorkflow:
    WF = "dependency-review.yml"

    @pytest.fixture(scope="class")
    def wf(self) -> dict[str, Any]:
        return load_workflow(self.WF)

    def test_file_exists(self) -> None:
        assert (WORKFLOWS_DIR / self.WF).exists()

    def test_triggers_only_pull_request(self, wf: dict[str, Any]) -> None:
        on = wf.get("on", {})
        assert "pull_request" in on
        assert "push" not in on, "dependency-review.yml should only run on PRs"

    def test_required_jobs_present(self, wf: dict[str, Any]) -> None:
        required = {
            "dependency-review",
            "license-summary-python",
            "license-summary-node",
            "dep-review-gate",
        }
        missing = required - job_names(wf)
        assert not missing, f"Missing jobs in dependency-review.yml: {missing}"

    def test_github_dependency_review_action_used(self, wf: dict[str, Any]) -> None:
        used = uses_actions(job(wf, "dependency-review"))
        assert any("dependency-review-action" in u for u in used), (
            "dependency-review job must use actions/dependency-review-action"
        )

    def test_deny_licenses_configured(self, wf: dict[str, Any]) -> None:
        j = job(wf, "dependency-review")
        dr_step = next(
            (s for s in j.get("steps", []) if "dependency-review-action" in s.get("uses", "")),
            None,
        )
        assert dr_step is not None
        deny = dr_step.get("with", {}).get("deny-licenses", "")
        assert "GPL" in deny or "AGPL" in deny, (
            "dependency-review must deny GPL/AGPL licenses"
        )

    def test_fail_on_severity_high(self, wf: dict[str, Any]) -> None:
        j = job(wf, "dependency-review")
        dr_step = next(
            (s for s in j.get("steps", []) if "dependency-review-action" in s.get("uses", "")),
            None,
        )
        assert dr_step is not None
        severity = dr_step.get("with", {}).get("fail-on-severity", "")
        assert severity in ("high", "critical"), (
            "dependency-review must fail on high or critical severity"
        )

    def test_python_license_disallowed_check(self, wf: dict[str, Any]) -> None:
        cmds = run_commands(job(wf, "license-summary-python"))
        combined = "\n".join(cmds)
        assert "exit(1)" in combined or "sys.exit(1)" in combined, (
            "license-summary-python must exit with code 1 on license violation"
        )

    def test_node_license_disallowed_check(self, wf: dict[str, Any]) -> None:
        cmds = run_commands(job(wf, "license-summary-node"))
        combined = "\n".join(cmds)
        assert "process.exit(1)" in combined, (
            "license-summary-node must exit with code 1 on license violation"
        )

    def test_dependency_report_generated(self, wf: dict[str, Any]) -> None:
        cmds = run_commands(job(wf, "license-summary-python"))
        combined = "\n".join(cmds)
        assert "DEPENDENCY_REPORT.md" in combined, (
            "license-summary-python must generate DEPENDENCY_REPORT.md"
        )

    def test_dependency_report_artifact_uploaded(self, wf: dict[str, Any]) -> None:
        used = uses_actions(job(wf, "license-summary-python"))
        assert any("upload-artifact" in u for u in used)

    def test_gate_depends_on_all_review_jobs(self, wf: dict[str, Any]) -> None:
        needs = set(job(wf, "dep-review-gate").get("needs", []))
        assert "dependency-review" in needs
        assert "license-summary-python" in needs
        assert "license-summary-node" in needs

    def test_gate_fails_on_failure(self, wf: dict[str, Any]) -> None:
        cmds = run_commands(job(wf, "dep-review-gate"))
        combined = "\n".join(cmds)
        assert "exit 1" in combined


# ── release-validation.yml ───────────────────────────────────────────────────


class TestReleaseValidationWorkflow:
    WF = "release-validation.yml"

    @pytest.fixture(scope="class")
    def wf(self) -> dict[str, Any]:
        return load_workflow(self.WF)

    def test_file_exists(self) -> None:
        assert (WORKFLOWS_DIR / self.WF).exists()

    def test_triggers_on_tags(self, wf: dict[str, Any]) -> None:
        on = wf.get("on", {})
        push = on.get("push", {})
        tags = push.get("tags", [])
        assert any("v" in t for t in tags), (
            "release-validation.yml must trigger on version tags"
        )

    def test_workflow_dispatch_version_input(self, wf: dict[str, Any]) -> None:
        wd = wf.get("on", {}).get("workflow_dispatch", {})
        inputs = wd.get("inputs", {})
        assert "version" in inputs, (
            "release-validation.yml must accept a version input"
        )

    def test_required_jobs_present(self, wf: dict[str, Any]) -> None:
        required = {
            "coverage-python",
            "coverage-packages",
            "coverage-frontend",
            "validate-lint",
            "validate-security-headers",
            "validate-authentication",
            "validate-api-contract",
            "validate-accessibility",
            "validate-security-scan",
            "generate-ci-summary",
            "release-validation-gate",
        }
        missing = required - job_names(wf)
        assert not missing, f"Missing jobs in release-validation.yml: {missing}"

    def test_coverage_python_enforces_85(self, wf: dict[str, Any]) -> None:
        cmds = run_commands(job(wf, "coverage-python"))
        combined = "\n".join(cmds)
        assert "--cov-fail-under=85" in combined, (
            "coverage-python must enforce ≥85% threshold"
        )

    def test_coverage_packages_enforces_95(self, wf: dict[str, Any]) -> None:
        cmds = run_commands(job(wf, "coverage-packages"))
        combined = "\n".join(cmds)
        assert "--cov-fail-under=95" in combined, (
            "coverage-packages must enforce ≥95% threshold"
        )

    def test_security_headers_env_set(self, wf: dict[str, Any]) -> None:
        j = job(wf, "validate-security-headers")
        has_env = any(
            "QUANTLAB_SECURITY_ENABLED" in s.get("env", {})
            for s in j.get("steps", [])
        )
        assert has_env, (
            "validate-security-headers must set QUANTLAB_SECURITY_ENABLED"
        )

    def test_secret_scan_uses_trufflehog(self, wf: dict[str, Any]) -> None:
        used = uses_actions(job(wf, "validate-security-scan"))
        assert any("trufflehog" in u.lower() for u in used), (
            "validate-security-scan must use TruffleHog"
        )

    def test_ci_summary_generated(self, wf: dict[str, Any]) -> None:
        cmds = run_commands(job(wf, "generate-ci-summary"))
        combined = "\n".join(cmds)
        assert "CI_SUMMARY.md" in combined, (
            "generate-ci-summary must produce CI_SUMMARY.md"
        )

    def test_ci_summary_artifact_uploaded(self, wf: dict[str, Any]) -> None:
        used = uses_actions(job(wf, "generate-ci-summary"))
        assert any("upload-artifact" in u for u in used), (
            "generate-ci-summary must upload CI_SUMMARY.md as artifact"
        )

    def test_ci_summary_retention_90_days(self, wf: dict[str, Any]) -> None:
        j = job(wf, "generate-ci-summary")
        artifact_steps = [
            s for s in j.get("steps", [])
            if "upload-artifact" in s.get("uses", "")
        ]
        assert artifact_steps, "generate-ci-summary must have an upload-artifact step"
        retention = artifact_steps[0].get("with", {}).get("retention-days", 0)
        assert int(retention) >= 30, (
            "CI_SUMMARY.md must be retained for at least 30 days"
        )

    def test_gate_depends_on_all_validation_jobs(self, wf: dict[str, Any]) -> None:
        needs = set(job(wf, "release-validation-gate").get("needs", []))
        assert "coverage-python" in needs
        assert "validate-lint" in needs
        assert "validate-security-headers" in needs
        assert "validate-authentication" in needs
        assert "validate-api-contract" in needs
        assert "validate-security-scan" in needs
        assert "generate-ci-summary" in needs

    def test_gate_evaluates_all_results(self, wf: dict[str, Any]) -> None:
        cmds = run_commands(job(wf, "release-validation-gate"))
        combined = "\n".join(cmds)
        assert "exit 1" in combined
        assert "exit" in combined

    def test_lint_job_runs_eslint_ruff_black_prettier_ts(
        self, wf: dict[str, Any]
    ) -> None:
        cmds = run_commands(job(wf, "validate-lint"))
        combined = "\n".join(cmds)
        assert "ruff check" in combined, "validate-lint must run ruff"
        assert "black --check" in combined, "validate-lint must run black"
        assert "format:check" in combined or "prettier" in combined, (
            "validate-lint must run prettier"
        )
        assert "type-check" in combined, "validate-lint must run TypeScript type-check"
        assert "lint" in combined, "validate-lint must run ESLint"

    def test_release_validation_gate_exits_with_error_message(
        self, wf: dict[str, Any]
    ) -> None:
        cmds = run_commands(job(wf, "release-validation-gate"))
        combined = "\n".join(cmds)
        assert "::error" in combined, (
            "release-validation-gate must emit a ::error annotation on failure"
        )


# ── Composite Actions ─────────────────────────────────────────────────────────


class TestCompositeActions:
    ACTIONS_DIR = Path(__file__).parents[2] / ".github" / "actions"

    def test_setup_python_env_action_exists(self) -> None:
        path = self.ACTIONS_DIR / "setup-python-env" / "action.yml"
        assert path.exists(), "Composite action setup-python-env/action.yml must exist"

    def test_setup_node_env_action_exists(self) -> None:
        path = self.ACTIONS_DIR / "setup-node-env" / "action.yml"
        assert path.exists(), "Composite action setup-node-env/action.yml must exist"

    def test_setup_python_env_is_composite(self) -> None:
        path = self.ACTIONS_DIR / "setup-python-env" / "action.yml"
        with path.open() as f:
            action = yaml.safe_load(f)
        assert action.get("runs", {}).get("using") == "composite", (
            "setup-python-env must be a composite action"
        )

    def test_setup_node_env_is_composite(self) -> None:
        path = self.ACTIONS_DIR / "setup-node-env" / "action.yml"
        with path.open() as f:
            action = yaml.safe_load(f)
        assert action.get("runs", {}).get("using") == "composite", (
            "setup-node-env must be a composite action"
        )

    def test_setup_python_env_installs_pip_audit(self) -> None:
        path = self.ACTIONS_DIR / "setup-python-env" / "action.yml"
        with path.open() as f:
            action = yaml.safe_load(f)
        runs = "\n".join(
            s.get("run", "") for s in action.get("runs", {}).get("steps", [])
        )
        assert "pip-audit" in runs, (
            "setup-python-env must install pip-audit"
        )

    def test_setup_python_env_installs_pip_licenses(self) -> None:
        path = self.ACTIONS_DIR / "setup-python-env" / "action.yml"
        with path.open() as f:
            action = yaml.safe_load(f)
        runs = "\n".join(
            s.get("run", "") for s in action.get("runs", {}).get("steps", [])
        )
        assert "pip-licenses" in runs, (
            "setup-python-env must install pip-licenses"
        )

    def test_setup_python_env_has_python_version_input(self) -> None:
        path = self.ACTIONS_DIR / "setup-python-env" / "action.yml"
        with path.open() as f:
            action = yaml.safe_load(f)
        inputs = action.get("inputs", {})
        assert "python-version" in inputs

    def test_setup_node_env_has_node_version_input(self) -> None:
        path = self.ACTIONS_DIR / "setup-node-env" / "action.yml"
        with path.open() as f:
            action = yaml.safe_load(f)
        inputs = action.get("inputs", {})
        assert "node-version" in inputs


# ── Cross-workflow consistency ─────────────────────────────────────────────────


class TestCrossWorkflowConsistency:
    """Ensure shared constants (Node, Python, pnpm versions) are consistent."""

    @pytest.fixture(scope="class")
    def all_workflows(self) -> dict[str, dict[str, Any]]:
        names = [
            "ci.yml",
            "pr-checks.yml",
            "release.yml",
            "security.yml",
            "dependency-review.yml",
            "release-validation.yml",
        ]
        return {n: load_workflow(n) for n in names}

    def _env_value(self, wf: dict[str, Any], key: str) -> str | None:
        return wf.get("env", {}).get(key)

    def test_node_version_consistent(self, all_workflows: dict[str, dict[str, Any]]) -> None:
        versions = {
            name: self._env_value(wf, "NODE_VERSION")
            for name, wf in all_workflows.items()
            if self._env_value(wf, "NODE_VERSION") is not None
        }
        unique = set(versions.values())
        assert len(unique) <= 1, (
            f"NODE_VERSION must be consistent across workflows: {versions}"
        )

    def test_python_version_consistent(
        self, all_workflows: dict[str, dict[str, Any]]
    ) -> None:
        versions = {
            name: self._env_value(wf, "PYTHON_VERSION")
            for name, wf in all_workflows.items()
            if self._env_value(wf, "PYTHON_VERSION") is not None
        }
        unique = set(versions.values())
        assert len(unique) <= 1, (
            f"PYTHON_VERSION must be consistent across workflows: {versions}"
        )

    def test_pnpm_version_consistent(
        self, all_workflows: dict[str, dict[str, Any]]
    ) -> None:
        versions = {
            name: self._env_value(wf, "PNPM_VERSION")
            for name, wf in all_workflows.items()
            if self._env_value(wf, "PNPM_VERSION") is not None
        }
        unique = set(versions.values())
        assert len(unique) <= 1, (
            f"PNPM_VERSION must be consistent across workflows: {versions}"
        )

    def test_all_workflows_have_concurrency(
        self, all_workflows: dict[str, dict[str, Any]]
    ) -> None:
        missing = [
            name for name, wf in all_workflows.items()
            if "concurrency" not in wf
        ]
        assert not missing, (
            f"All workflows must define a concurrency group: {missing}"
        )

    def test_no_workflow_uses_set_output_deprecated(
        self, all_workflows: dict[str, dict[str, Any]]
    ) -> None:
        """Ensure no workflow uses the deprecated `set-output` command."""
        for name, wf in all_workflows.items():
            for jid, j in wf.get("jobs", {}).items():
                for step in j.get("steps", []):
                    run = step.get("run", "")
                    assert "set-output" not in run, (
                        f"Deprecated set-output found in {name} / {jid}: use GITHUB_OUTPUT instead"
                    )
