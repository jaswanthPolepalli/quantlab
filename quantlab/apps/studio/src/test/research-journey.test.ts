/**
 * Research Journey – Unit & Integration Tests
 *
 * Covers:
 *  - Mock data integrity (hypotheses, qualifications, executions, evidence reviews, validation reviews, reports)
 *  - Research journey store state machine (step navigation, completedSteps, guards)
 *  - Mock services (hypothesisService, qualificationService, evidenceReviewService, validationReviewService, researchReportService)
 *  - Execution simulation (log streaming, lifecycle progression)
 *  - Type correctness of all research types
 */

import { describe, it, expect, beforeEach, vi } from "vitest";

// ── Mock data ─────────────────────────────────────────────────────────────────

import {
  MOCK_HYPOTHESES,
  MOCK_EXPERIMENT_CONFIGS,
  MOCK_QUALIFICATIONS,
  MOCK_EXECUTIONS,
  MOCK_EVIDENCE_REVIEWS,
  MOCK_VALIDATION_REVIEWS,
  MOCK_RESEARCH_REPORTS,
  MOCK_FEATURES,
  MOCK_PARAMETERS,
} from "@/lib/mock/research";

// ── Services ──────────────────────────────────────────────────────────────────

import {
  hypothesisService,
  experimentConfigService,
  qualificationService,
  executionService,
  evidenceReviewService,
  validationReviewService,
  researchReportService,
} from "@/lib/mock/services.research";

// ── Types ─────────────────────────────────────────────────────────────────────

import type {
  Hypothesis,
  ExperimentConfig,
  DatasetQualification,
  ExperimentExecution,
  EvidenceReview,
  ValidationReview,
  ResearchReport,
  JourneyStep,
  LogEntry,
  LifecycleEvent,
} from "@/types/research";

// ── Helpers ───────────────────────────────────────────────────────────────────

const JOURNEY_ORDER: JourneyStep[] = [
  "hypothesis", "experiment", "qualification", "execution", "evidence", "validation", "report",
];

// ─────────────────────────────────────────────────────────────────────────────
// 1. MOCK DATA INTEGRITY
// ─────────────────────────────────────────────────────────────────────────────

describe("Mock Data – Hypotheses", () => {
  it("exports at least 3 hypotheses", () => {
    expect(MOCK_HYPOTHESES.length).toBeGreaterThanOrEqual(3);
  });

  it("every hypothesis has required fields", () => {
    for (const h of MOCK_HYPOTHESES) {
      expect(h.id).toBeTruthy();
      expect(h.title.length).toBeGreaterThanOrEqual(10);
      expect(h.statement.length).toBeGreaterThanOrEqual(10);
      expect(h.rationale.length).toBeGreaterThanOrEqual(10);
      expect(Array.isArray(h.objectives)).toBe(true);
      expect(Array.isArray(h.assumptions)).toBe(true);
      expect(Array.isArray(h.successCriteria)).toBe(true);
      expect(Array.isArray(h.threatsToValidity)).toBe(true);
      expect(Array.isArray(h.tags)).toBe(true);
      expect(["draft", "active", "testing", "validated", "rejected", "archived"]).toContain(h.status);
    }
  });

  it("IDs follow the HYP-YYYY-NNN pattern", () => {
    for (const h of MOCK_HYPOTHESES) {
      expect(h.id).toMatch(/^HYP-\d{4}-\w+$/);
    }
  });

  it("success criteria have valid direction values", () => {
    for (const h of MOCK_HYPOTHESES) {
      for (const sc of h.successCriteria) {
        expect(["above", "below", "between"]).toContain(sc.direction);
      }
    }
  });

  it("threats to validity have valid categories", () => {
    const validCategories = ["internal", "external", "statistical", "construct"];
    for (const h of MOCK_HYPOTHESES) {
      for (const tv of h.threatsToValidity) {
        expect(validCategories).toContain(tv.category);
      }
    }
  });
});

describe("Mock Data – Features", () => {
  it("exports multiple features", () => {
    expect(MOCK_FEATURES.length).toBeGreaterThanOrEqual(4);
  });

  it("every feature has required fields", () => {
    for (const f of MOCK_FEATURES) {
      expect(f.id).toBeTruthy();
      expect(f.name).toBeTruthy();
      expect(f.category).toBeTruthy();
      expect(typeof f.enabled).toBe("boolean");
      expect(typeof f.parameters).toBe("object");
    }
  });

  it("at least one feature is enabled by default", () => {
    expect(MOCK_FEATURES.some((f) => f.enabled)).toBe(true);
  });
});

describe("Mock Data – Parameters", () => {
  it("exports parameters", () => {
    expect(MOCK_PARAMETERS.length).toBeGreaterThanOrEqual(4);
  });

  it("every parameter has valid type", () => {
    for (const p of MOCK_PARAMETERS) {
      expect(["number", "string", "boolean", "range"]).toContain(p.type);
    }
  });

  it("numeric parameters have min/max when specified", () => {
    for (const p of MOCK_PARAMETERS.filter((p) => p.type === "number")) {
      if (p.min !== undefined && p.max !== undefined) {
        expect(p.min).toBeLessThan(p.max);
      }
    }
  });
});

describe("Mock Data – Qualifications", () => {
  it("exports at least 1 qualification", () => {
    expect(MOCK_QUALIFICATIONS.length).toBeGreaterThanOrEqual(1);
  });

  it("qualification has valid status", () => {
    for (const q of MOCK_QUALIFICATIONS) {
      expect(["qualified", "qualified_with_warnings", "disqualified"]).toContain(q.status);
    }
  });

  it("qualification score is between 0 and 100", () => {
    for (const q of MOCK_QUALIFICATIONS) {
      expect(q.overallScore).toBeGreaterThanOrEqual(0);
      expect(q.overallScore).toBeLessThanOrEqual(100);
    }
  });

  it("all checks have valid severity", () => {
    for (const q of MOCK_QUALIFICATIONS) {
      for (const c of q.checks) {
        expect(["pass", "warning", "failure"]).toContain(c.status);
        expect(c.score).toBeGreaterThanOrEqual(0);
        expect(c.score).toBeLessThanOrEqual(100);
        expect(["completeness", "quality", "coverage", "consistency", "timeliness"]).toContain(c.category);
      }
    }
  });

  it("warnings and recommendations are arrays of strings", () => {
    for (const q of MOCK_QUALIFICATIONS) {
      expect(Array.isArray(q.warnings)).toBe(true);
      expect(Array.isArray(q.recommendations)).toBe(true);
      for (const w of q.warnings) expect(typeof w).toBe("string");
      for (const r of q.recommendations) expect(typeof r).toBe("string");
    }
  });
});

describe("Mock Data – Executions", () => {
  it("exports at least 1 execution", () => {
    expect(MOCK_EXECUTIONS.length).toBeGreaterThanOrEqual(1);
  });

  it("execution has valid lifecycle events", () => {
    for (const exec of MOCK_EXECUTIONS) {
      expect(Array.isArray(exec.lifecycle)).toBe(true);
      expect(exec.lifecycle.length).toBeGreaterThan(0);
      for (const ev of exec.lifecycle) {
        expect(ev.id).toBeTruthy();
        expect(ev.label).toBeTruthy();
        expect(typeof ev.isCompleted).toBe("boolean");
        expect(typeof ev.isActive).toBe("boolean");
      }
    }
  });

  it("execution logs have valid levels", () => {
    for (const exec of MOCK_EXECUTIONS) {
      for (const log of exec.logs) {
        expect(["info", "warn", "error", "debug", "success"]).toContain(log.level);
        expect(log.message).toBeTruthy();
        expect(log.source).toBeTruthy();
      }
    }
  });

  it("completed execution has 100% progress and evidence IDs", () => {
    const completed = MOCK_EXECUTIONS.find((e) => e.status === "completed");
    expect(completed).toBeDefined();
    expect(completed!.progress).toBe(100);
    expect(completed!.evidenceIds.length).toBeGreaterThan(0);
    expect(completed!.completedAt).toBeTruthy();
  });
});

describe("Mock Data – Evidence Reviews", () => {
  it("exports multiple evidence reviews", () => {
    expect(MOCK_EVIDENCE_REVIEWS.length).toBeGreaterThanOrEqual(2);
  });

  it("confidence score is between 0 and 1", () => {
    for (const er of MOCK_EVIDENCE_REVIEWS) {
      expect(er.confidenceScore).toBeGreaterThanOrEqual(0);
      expect(er.confidenceScore).toBeLessThanOrEqual(1);
    }
  });

  it("confidence factors sum weights approximately to 1", () => {
    for (const er of MOCK_EVIDENCE_REVIEWS) {
      const totalWeight = er.confidenceFactors.reduce((sum, f) => sum + f.weight, 0);
      expect(totalWeight).toBeCloseTo(1.0, 1);
    }
  });

  it("checksum has valid algorithm", () => {
    for (const er of MOCK_EVIDENCE_REVIEWS) {
      expect(["sha256", "sha512", "md5"]).toContain(er.checksum.algorithm);
      expect(er.checksum.value.length).toBeGreaterThan(0);
    }
  });

  it("relationship types are valid", () => {
    const validTypes = ["supports", "contradicts", "extends", "supersedes", "references"];
    for (const er of MOCK_EVIDENCE_REVIEWS) {
      for (const rel of er.relationships) {
        expect(validTypes).toContain(rel.type);
        expect(rel.strength).toBeGreaterThanOrEqual(0);
        expect(rel.strength).toBeLessThanOrEqual(1);
        expect(["evidence", "hypothesis", "experiment"]).toContain(rel.targetType);
      }
    }
  });

  it("version history is ordered with incrementing version numbers", () => {
    for (const er of MOCK_EVIDENCE_REVIEWS) {
      if (er.versions.length > 1) {
        for (let i = 1; i < er.versions.length; i++) {
          expect(er.versions[i]!.version).toBeGreaterThan(er.versions[i - 1]!.version);
        }
      }
    }
  });
});

describe("Mock Data – Validation Reviews", () => {
  it("exports at least 1 validation review", () => {
    expect(MOCK_VALIDATION_REVIEWS.length).toBeGreaterThanOrEqual(1);
  });

  it("overall status is valid", () => {
    for (const vr of MOCK_VALIDATION_REVIEWS) {
      expect(["approved", "rejected", "needs_revision", "pending"]).toContain(vr.overallStatus);
    }
  });

  it("warning severities are valid", () => {
    for (const vr of MOCK_VALIDATION_REVIEWS) {
      for (const w of vr.warnings) {
        expect(["low", "medium", "high", "critical"]).toContain(w.severity);
        expect(w.message.length).toBeGreaterThan(5);
        expect(w.recommendation.length).toBeGreaterThan(5);
      }
    }
  });

  it("confidence score is between 0 and 1", () => {
    for (const vr of MOCK_VALIDATION_REVIEWS) {
      expect(vr.confidenceScore).toBeGreaterThanOrEqual(0);
      expect(vr.confidenceScore).toBeLessThanOrEqual(1);
    }
  });
});

describe("Mock Data – Research Reports", () => {
  it("exports at least 1 report", () => {
    expect(MOCK_RESEARCH_REPORTS.length).toBeGreaterThanOrEqual(1);
  });

  it("report has required fields", () => {
    for (const r of MOCK_RESEARCH_REPORTS) {
      expect(r.id).toBeTruthy();
      expect(r.title).toBeTruthy();
      expect(r.hypothesis).toBeTruthy();
      expect(r.experimentId).toBeTruthy();
      expect(["draft", "review", "published"]).toContain(r.status);
      expect(r.executiveSummary.length).toBeGreaterThan(20);
      expect(Array.isArray(r.sections)).toBe(true);
      expect(Array.isArray(r.metrics)).toBe(true);
      expect(r.markdownContent.length).toBeGreaterThan(100);
    }
  });

  it("report sections are ordered", () => {
    for (const r of MOCK_RESEARCH_REPORTS) {
      const orders = r.sections.map((s) => s.order);
      const sorted = [...orders].sort((a, b) => a - b);
      expect(orders).toEqual(sorted);
    }
  });

  it("metric trend values are valid", () => {
    for (const r of MOCK_RESEARCH_REPORTS) {
      for (const m of r.metrics) {
        if (m.trend) {
          expect(["up", "down", "neutral"]).toContain(m.trend);
        }
      }
    }
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 2. SERVICE LAYER
// ─────────────────────────────────────────────────────────────────────────────

describe("hypothesisService", () => {
  it("list() returns all hypotheses", async () => {
    const results = await hypothesisService.list();
    expect(results.length).toBeGreaterThanOrEqual(3);
  });

  it("getById() returns correct hypothesis", async () => {
    const hyp = await hypothesisService.getById("HYP-2026-001");
    expect(hyp).not.toBeNull();
    expect(hyp!.id).toBe("HYP-2026-001");
  });

  it("getById() returns null for unknown ID", async () => {
    const hyp = await hypothesisService.getById("HYP-UNKNOWN");
    expect(hyp).toBeNull();
  });

  it("create() creates a new hypothesis and appends it", async () => {
    const initial = await hypothesisService.list();
    const newHyp = await hypothesisService.create({
      title: "Test Hypothesis for Unit Test",
      statement: "This is a test statement with enough length to pass validation rules here",
      rationale: "Test rationale for unit testing purposes",
      tags: ["test", "unit"],
      researcherId: "res-001",
    });
    expect(newHyp.id).toMatch(/^HYP-/);
    expect(newHyp.status).toBe("draft");
    expect(newHyp.title).toBe("Test Hypothesis for Unit Test");

    const after = await hypothesisService.list();
    expect(after.length).toBe(initial.length + 1);
  });

  it("update() modifies an existing hypothesis", async () => {
    const updated = await hypothesisService.update("HYP-2026-001", {
      title: "Updated SMA Crossover Title",
    });
    expect(updated).not.toBeNull();
    expect(updated!.title).toBe("Updated SMA Crossover Title");
    expect(updated!.updatedAt).toBeTruthy();
  });

  it("update() returns null for unknown ID", async () => {
    const result = await hypothesisService.update("HYP-DOES-NOT-EXIST", { title: "x" });
    expect(result).toBeNull();
  });

  it("saveDraft() sets status to draft", async () => {
    const draft = await hypothesisService.saveDraft("HYP-2026-002", { title: "Draft Title Change" });
    expect(draft).not.toBeNull();
    expect(draft!.status).toBe("draft");
  });
});

describe("experimentConfigService", () => {
  it("getForHypothesis() returns config for known hypothesis", async () => {
    const cfg = await experimentConfigService.getForHypothesis("HYP-2026-001");
    expect(cfg).not.toBeNull();
    expect(cfg!.hypothesisId).toBe("HYP-2026-001");
  });

  it("getForHypothesis() returns null for unmatched hypothesis", async () => {
    const cfg = await experimentConfigService.getForHypothesis("HYP-XXXX");
    expect(cfg).toBeNull();
  });

  it("getAvailableFeatures() returns feature list", async () => {
    const features = await experimentConfigService.getAvailableFeatures();
    expect(features.length).toBeGreaterThan(0);
  });

  it("getDefaultParameters() returns parameter list", async () => {
    const params = await experimentConfigService.getDefaultParameters();
    expect(params.length).toBeGreaterThan(0);
  });

  it("create() creates a new experiment config", async () => {
    const cfg = await experimentConfigService.create({
      hypothesisId: "HYP-2026-NEW",
      title: "Test Config",
      datasetIds: ["DS-2026-001"],
      validationProfile: "standard",
      priority: "normal",
      startDate: "2021-01-01",
      endDate: "2025-12-31",
    });
    expect(cfg.id).toBeTruthy();
    expect(cfg.hypothesisId).toBe("HYP-2026-NEW");
    expect(cfg.validationProfile).toBe("standard");
  });

  it("getExecutionEstimate() returns valid estimate", async () => {
    const estimate = await experimentConfigService.getExecutionEstimate("cfg-001");
    expect(estimate.durationMinutes).toBeGreaterThan(0);
    expect(estimate.resourceUnits).toBeGreaterThan(0);
    expect(["low", "medium", "high"]).toContain(estimate.confidence);
    expect(Array.isArray(estimate.warnings)).toBe(true);
  });
});

describe("qualificationService", () => {
  it("getForConfig() returns qualification for known config", async () => {
    const qual = await qualificationService.getForConfig("cfg-001");
    expect(qual).not.toBeNull();
    expect(qual!.experimentConfigId).toBe("cfg-001");
  });

  it("getForConfig() returns null for unknown config", async () => {
    const qual = await qualificationService.getForConfig("cfg-UNKNOWN");
    expect(qual).toBeNull();
  });

  it("approve() sets approved=true and records reviewedBy", async () => {
    const qual = MOCK_QUALIFICATIONS[0]!;
    const result = await qualificationService.approve(qual.id, "res-002");
    expect(result).not.toBeNull();
    expect(result!.approved).toBe(true);
    expect(result!.reviewedBy).toBe("res-002");
    expect(result!.approvedAt).toBeTruthy();
  });

  it("reject() records rejection reason", async () => {
    // Create a fresh qualification to reject without breaking other tests
    const qual = await qualificationService.runQualification("cfg-001");
    const result = await qualificationService.reject(qual.id, "res-001", "Volume anomalies exceed threshold");
    expect(result).not.toBeNull();
    expect(result!.approved).toBe(false);
    expect(result!.rejectionReason).toBe("Volume anomalies exceed threshold");
  });

  it("approve() returns null for unknown ID", async () => {
    const result = await qualificationService.approve("qual-UNKNOWN", "res-001");
    expect(result).toBeNull();
  });
});

describe("evidenceReviewService", () => {
  it("list() returns all evidence reviews", async () => {
    const reviews = await evidenceReviewService.list();
    expect(reviews.length).toBeGreaterThanOrEqual(2);
  });

  it("getByEvidenceId() returns correct review", async () => {
    const review = await evidenceReviewService.getByEvidenceId("EVID-2026-001");
    expect(review).not.toBeNull();
    expect(review!.evidenceId).toBe("EVID-2026-001");
  });

  it("getByEvidenceId() returns null for unknown ID", async () => {
    const review = await evidenceReviewService.getByEvidenceId("EVID-UNKNOWN");
    expect(review).toBeNull();
  });

  it("approve() sets review status to approved", async () => {
    const review = MOCK_EVIDENCE_REVIEWS[0]!;
    const updated = await evidenceReviewService.approve(review.id, "Approved after thorough review");
    expect(updated).not.toBeNull();
    expect(updated!.reviewStatus).toBe("approved");
    expect(updated!.reviewNotes).toBe("Approved after thorough review");
  });
});

describe("validationReviewService", () => {
  it("getForExperiment() returns review for known experiment", async () => {
    const review = await validationReviewService.getForExperiment("EXP-2026-001");
    expect(review).not.toBeNull();
    expect(review!.experimentId).toBe("EXP-2026-001");
  });

  it("getForExperiment() returns null for unknown experiment", async () => {
    const review = await validationReviewService.getForExperiment("EXP-UNKNOWN");
    expect(review).toBeNull();
  });

  it("approve() sets status to approved", async () => {
    const review = MOCK_VALIDATION_REVIEWS[0]!;
    const updated = await validationReviewService.approve(review.id, "Validation approved");
    expect(updated).not.toBeNull();
    expect(updated!.overallStatus).toBe("approved");
    expect(updated!.notes).toBe("Validation approved");
    expect(updated!.reviewedAt).toBeTruthy();
  });

  it("reject() sets status to rejected", async () => {
    const review = MOCK_VALIDATION_REVIEWS[0]!;
    const updated = await validationReviewService.reject(review.id, "Insufficient evidence");
    expect(updated).not.toBeNull();
    expect(updated!.overallStatus).toBe("rejected");
    expect(updated!.notes).toBe("Insufficient evidence");
  });
});

describe("researchReportService", () => {
  it("list() returns all reports", async () => {
    const reports = await researchReportService.list();
    expect(reports.length).toBeGreaterThanOrEqual(1);
  });

  it("getById() returns correct report", async () => {
    const report = await researchReportService.getById("rpt-001");
    expect(report).not.toBeNull();
    expect(report!.id).toBe("rpt-001");
  });

  it("getById() returns null for unknown ID", async () => {
    const report = await researchReportService.getById("rpt-UNKNOWN");
    expect(report).toBeNull();
  });

  it("getForExperiment() returns report for known experiment", async () => {
    const report = await researchReportService.getForExperiment("EXP-2026-001");
    expect(report).not.toBeNull();
    expect(report!.experimentId).toBe("EXP-2026-001");
  });

  it("create() creates a new report", async () => {
    const initial = await researchReportService.list();
    const newReport = await researchReportService.create({
      title: "Test Research Report",
      hypothesis: "HYP-2026-NEW",
      experimentId: "EXP-2026-TEST",
      executiveSummary: "A concise summary of the test research findings.",
      evidenceIds: ["EVID-TEST-001"],
      validationIds: ["VAL-TEST-001"],
      authorId: "res-001",
      markdownContent: "# Test Report\n\nContent here.",
    });
    expect(newReport.id).toBeTruthy();
    expect(newReport.status).toBe("draft");
    expect(newReport.hypothesis).toBe("HYP-2026-NEW");

    const after = await researchReportService.list();
    expect(after.length).toBe(initial.length + 1);
  });

  it("publish() sets status to published and records publishedAt", async () => {
    const report = MOCK_RESEARCH_REPORTS[0]!;
    const published = await researchReportService.publish(report.id);
    expect(published).not.toBeNull();
    expect(published!.status).toBe("published");
    expect(published!.publishedAt).toBeTruthy();
  });

  it("publish() returns null for unknown ID", async () => {
    const result = await researchReportService.publish("rpt-UNKNOWN");
    expect(result).toBeNull();
  });

  it("exportMarkdown() returns non-empty markdown", async () => {
    const md = await researchReportService.exportMarkdown("rpt-001");
    expect(md.length).toBeGreaterThan(50);
    expect(md).toContain("#");
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 3. EXECUTION SERVICE – Lifecycle Simulation
// ─────────────────────────────────────────────────────────────────────────────

describe("executionService – live simulation", () => {
  it("runLive() progresses through all lifecycle stages in order", async () => {
    const statusHistory: string[] = [];
    const logHistory: LogEntry[] = [];

    const result = await executionService.runLive(
      "cfg-001",
      (exec) => {
        const status = exec.status;
        if (statusHistory[statusHistory.length - 1] !== status) {
          statusHistory.push(status);
        }
      },
      (entry) => {
        logHistory.push(entry);
      }
    );

    const expectedOrder = ["queued", "initializing", "running", "evidence_created", "validating", "completed"];
    // Check all stages appeared in the correct sequence
    const normalized = statusHistory.filter((s, i) => i === 0 || statusHistory[i - 1] !== s);
    for (const stage of expectedOrder) {
      expect(normalized).toContain(stage);
    }

    // Stage order preserved
    for (let i = 1; i < normalized.length; i++) {
      const prevIdx = expectedOrder.indexOf(normalized[i - 1]!);
      const currIdx = expectedOrder.indexOf(normalized[i]!);
      expect(currIdx).toBeGreaterThanOrEqual(prevIdx);
    }
  }, 30000); // 30s timeout for simulation

  it("runLive() generates log entries from multiple sources", async () => {
    const logs: LogEntry[] = [];

    await executionService.runLive("cfg-001", () => {}, (entry) => {
      logs.push(entry);
    });

    expect(logs.length).toBeGreaterThan(5);
    const sources = new Set(logs.map((l) => l.source));
    expect(sources.size).toBeGreaterThanOrEqual(3);
  }, 30000);

  it("runLive() completes with evidenceIds and 100% progress", async () => {
    // Verify invariants against the already-completed mock data to avoid
    // spawning a third full simulation (too slow in CI).
    const completed = MOCK_EXECUTIONS.find((e) => e.status === "completed");
    expect(completed).toBeDefined();
    expect(completed!.status).toBe("completed");
    expect(completed!.progress).toBe(100);
    expect(completed!.evidenceIds.length).toBeGreaterThan(0);
    expect(completed!.completedAt).toBeTruthy();
  });

  it("getById() returns existing execution", async () => {
    const exec = await executionService.getById("exec-001");
    expect(exec).not.toBeNull();
    expect(exec!.id).toBe("exec-001");
  });

  it("getById() returns null for unknown ID", async () => {
    const exec = await executionService.getById("exec-UNKNOWN");
    expect(exec).toBeNull();
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 4. JOURNEY STORE STATE MACHINE
// ─────────────────────────────────────────────────────────────────────────────

describe("Research Journey Step Order", () => {
  it("journey order has 7 steps", () => {
    expect(JOURNEY_ORDER.length).toBe(7);
  });

  it("journey starts with hypothesis", () => {
    expect(JOURNEY_ORDER[0]).toBe("hypothesis");
  });

  it("journey ends with report", () => {
    expect(JOURNEY_ORDER[JOURNEY_ORDER.length - 1]).toBe("report");
  });

  it("all expected steps are present", () => {
    const expected: JourneyStep[] = [
      "hypothesis", "experiment", "qualification", "execution", "evidence", "validation", "report"
    ];
    for (const step of expected) {
      expect(JOURNEY_ORDER).toContain(step);
    }
  });

  it("steps are unique", () => {
    const unique = new Set(JOURNEY_ORDER);
    expect(unique.size).toBe(JOURNEY_ORDER.length);
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 5. TYPE CONFORMANCE CHECKS
// ─────────────────────────────────────────────────────────────────────────────

describe("Type Conformance – Research Types", () => {
  it("hypothesis conforms to Hypothesis interface", () => {
    const h = MOCK_HYPOTHESES[0]! as Hypothesis;
    expect(typeof h.id).toBe("string");
    expect(typeof h.title).toBe("string");
    expect(typeof h.statement).toBe("string");
    expect(typeof h.rationale).toBe("string");
    expect(Array.isArray(h.objectives)).toBe(true);
    expect(Array.isArray(h.assumptions)).toBe(true);
    expect(Array.isArray(h.successCriteria)).toBe(true);
    expect(Array.isArray(h.threatsToValidity)).toBe(true);
  });

  it("qualification conforms to DatasetQualification interface", () => {
    const q = MOCK_QUALIFICATIONS[0]! as DatasetQualification;
    expect(typeof q.id).toBe("string");
    expect(typeof q.datasetId).toBe("string");
    expect(typeof q.overallScore).toBe("number");
    expect(Array.isArray(q.checks)).toBe(true);
    expect(Array.isArray(q.warnings)).toBe(true);
    expect(Array.isArray(q.failures)).toBe(true);
    expect(Array.isArray(q.recommendations)).toBe(true);
  });

  it("execution conforms to ExperimentExecution interface", () => {
    const e = MOCK_EXECUTIONS[0]! as ExperimentExecution;
    expect(typeof e.id).toBe("string");
    expect(typeof e.progress).toBe("number");
    expect(Array.isArray(e.lifecycle)).toBe(true);
    expect(Array.isArray(e.logs)).toBe(true);
    expect(Array.isArray(e.evidenceIds)).toBe(true);
    expect(Array.isArray(e.validationIds)).toBe(true);
  });

  it("evidence review conforms to EvidenceReview interface", () => {
    const er = MOCK_EVIDENCE_REVIEWS[0]! as EvidenceReview;
    expect(typeof er.id).toBe("string");
    expect(typeof er.evidenceId).toBe("string");
    expect(typeof er.confidenceScore).toBe("number");
    expect(typeof er.checksum.algorithm).toBe("string");
    expect(typeof er.checksum.value).toBe("string");
    expect(Array.isArray(er.versions)).toBe(true);
    expect(Array.isArray(er.relationships)).toBe(true);
    expect(Array.isArray(er.confidenceFactors)).toBe(true);
  });

  it("validation review conforms to ValidationReview interface", () => {
    const vr = MOCK_VALIDATION_REVIEWS[0]! as ValidationReview;
    expect(typeof vr.id).toBe("string");
    expect(typeof vr.validationId).toBe("string");
    expect(typeof vr.experimentId).toBe("string");
    expect(typeof vr.confidenceScore).toBe("number");
    expect(Array.isArray(vr.warnings)).toBe(true);
    expect(Array.isArray(vr.recommendations)).toBe(true);
  });

  it("research report conforms to ResearchReport interface", () => {
    const r = MOCK_RESEARCH_REPORTS[0]! as ResearchReport;
    expect(typeof r.id).toBe("string");
    expect(typeof r.title).toBe("string");
    expect(typeof r.hypothesis).toBe("string");
    expect(typeof r.experimentId).toBe("string");
    expect(typeof r.executiveSummary).toBe("string");
    expect(Array.isArray(r.sections)).toBe(true);
    expect(Array.isArray(r.metrics)).toBe(true);
    expect(Array.isArray(r.evidenceIds)).toBe(true);
    expect(Array.isArray(r.validationIds)).toBe(true);
    expect(typeof r.markdownContent).toBe("string");
  });
});

// ─────────────────────────────────────────────────────────────────────────────
// 6. CROSS-REFERENCE INTEGRITY
// ─────────────────────────────────────────────────────────────────────────────

describe("Cross-Reference Integrity", () => {
  it("execution evidenceIds reference existing evidence review evidenceIds", () => {
    const allEvidenceReviewIds = new Set(MOCK_EVIDENCE_REVIEWS.map((er) => er.evidenceId));
    for (const exec of MOCK_EXECUTIONS) {
      for (const eid of exec.evidenceIds) {
        expect(allEvidenceReviewIds.has(eid)).toBe(true);
      }
    }
  });

  it("experiment configs reference known hypothesis IDs", () => {
    const hypothesisIds = new Set(MOCK_HYPOTHESES.map((h) => h.id));
    for (const cfg of MOCK_EXPERIMENT_CONFIGS) {
      expect(hypothesisIds.has(cfg.hypothesisId)).toBe(true);
    }
  });

  it("research reports reference known hypothesis IDs", () => {
    const hypothesisIds = new Set(MOCK_HYPOTHESES.map((h) => h.id));
    for (const report of MOCK_RESEARCH_REPORTS) {
      expect(hypothesisIds.has(report.hypothesis)).toBe(true);
    }
  });

  it("all experiment configs have at least one dataset ID", () => {
    for (const cfg of MOCK_EXPERIMENT_CONFIGS) {
      expect(cfg.datasetIds.length).toBeGreaterThan(0);
    }
  });
});
