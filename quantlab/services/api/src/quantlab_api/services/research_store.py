"""In-process research store.

Provides persistence for the research workflow domain objects that are not
already covered by the experiment/evidence/validation packages:
- ExperimentConfig  (research-side config before an Experiment is created)
- Qualification     (dataset qualification records)
- Execution         (experiment execution records)
- EvidenceReview    (human review records attached to Evidence)
- ValidationReview  (human review records attached to Validation)
- ResearchReports   (delegated to report_store)

All objects are stored in-memory with JSON file persistence.
"""

from __future__ import annotations

import json
import os
import threading
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

_lock = threading.Lock()

_experiment_configs: dict[str, dict] = {}
_qualifications: dict[str, dict] = {}
_executions: dict[str, dict] = {}
_evidence_reviews: dict[str, dict] = {}
_validation_reviews: dict[str, dict] = {}
_feature_catalogue: list[dict] = []
_parameter_catalogue: list[dict] = []
_inited = False


def _root() -> Path:
    base = os.environ.get("QUANTLAB_DATA_DIR", "/tmp/quantlab-data")
    p = Path(base) / "research"
    p.mkdir(parents=True, exist_ok=True)
    return p


def _read_store(filename: str) -> dict:
    path = _root() / filename
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            return {}
    return {}


def _write_store(filename: str, data: dict) -> None:
    path = _root() / filename
    path.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")


def _init() -> None:
    global _inited, _experiment_configs, _qualifications, _executions
    global _evidence_reviews, _validation_reviews, _feature_catalogue, _parameter_catalogue
    if _inited:
        return
    _experiment_configs = _read_store("experiment_configs.json")
    _qualifications = _read_store("qualifications.json")
    _executions = _read_store("executions.json")
    _evidence_reviews = _read_store("evidence_reviews.json")
    _validation_reviews = _read_store("validation_reviews.json")

    # Default feature catalogue
    _feature_catalogue = [
        {"id": "f-close", "name": "close", "description": "Closing price", "type": "price"},
        {"id": "f-volume", "name": "volume", "description": "Trading volume", "type": "volume"},
        {"id": "f-open", "name": "open", "description": "Opening price", "type": "price"},
        {"id": "f-high", "name": "high", "description": "Daily high price", "type": "price"},
        {"id": "f-low", "name": "low", "description": "Daily low price", "type": "price"},
        {"id": "f-returns", "name": "returns", "description": "Daily returns", "type": "derived"},
        {"id": "f-sma20", "name": "sma_20", "description": "20-day simple moving average", "type": "indicator"},
        {"id": "f-sma50", "name": "sma_50", "description": "50-day simple moving average", "type": "indicator"},
        {"id": "f-rsi", "name": "rsi_14", "description": "14-day relative strength index", "type": "indicator"},
        {"id": "f-macd", "name": "macd", "description": "MACD (12, 26, 9)", "type": "indicator"},
        {"id": "f-atr", "name": "atr_14", "description": "14-day average true range", "type": "indicator"},
        {"id": "f-bbands", "name": "bbands", "description": "Bollinger Bands (20, 2)", "type": "indicator"},
    ]

    # Default parameter catalogue
    _parameter_catalogue = [
        {"id": "p-fast-window", "name": "fast_window", "description": "Fast moving average window", "defaultValue": 20, "type": "integer", "min": 1, "max": 200},
        {"id": "p-slow-window", "name": "slow_window", "description": "Slow moving average window", "defaultValue": 50, "type": "integer", "min": 1, "max": 500},
        {"id": "p-rsi-period", "name": "rsi_period", "description": "RSI period", "defaultValue": 14, "type": "integer", "min": 2, "max": 100},
        {"id": "p-random-seed", "name": "random_seed", "description": "Random seed for reproducibility", "defaultValue": 42, "type": "integer", "min": 0},
        {"id": "p-walk-window", "name": "walk_window", "description": "Walk-forward validation window", "defaultValue": 252, "type": "integer", "min": 21},
        {"id": "p-walk-step", "name": "walk_step", "description": "Walk-forward step size", "defaultValue": 21, "type": "integer", "min": 1},
        {"id": "p-confidence", "name": "confidence_level", "description": "Statistical confidence level", "defaultValue": 0.95, "type": "float", "min": 0.5, "max": 0.999},
    ]
    _inited = True


# ---------------------------------------------------------------------------
# Experiment Configs
# ---------------------------------------------------------------------------

def save_config(config: dict) -> dict:
    with _lock:
        _init()
        if "id" not in config:
            config["id"] = str(uuid.uuid4())
        config.setdefault("createdAt", datetime.now(UTC).isoformat())
        config.setdefault("updatedAt", config["createdAt"])
        _experiment_configs[config["id"]] = config
        _write_store("experiment_configs.json", _experiment_configs)
    return config


def get_config(config_id: str) -> dict | None:
    with _lock:
        _init()
        return _experiment_configs.get(config_id)


def list_configs(hypothesis_id: str | None = None, page_size: int = 20) -> list[dict]:
    with _lock:
        _init()
        all_c = list(_experiment_configs.values())
    if hypothesis_id:
        all_c = [c for c in all_c if c.get("hypothesisId") == hypothesis_id or c.get("hypothesis_id") == hypothesis_id]
    all_c.sort(key=lambda c: c.get("updatedAt", ""), reverse=True)
    return all_c[:page_size]


def update_config(config_id: str, updates: dict) -> dict | None:
    with _lock:
        _init()
        cfg = _experiment_configs.get(config_id)
        if cfg is None:
            return None
        cfg = {**cfg, **updates}
        cfg["updatedAt"] = datetime.now(UTC).isoformat()
        _experiment_configs[config_id] = cfg
        _write_store("experiment_configs.json", _experiment_configs)
        return cfg


# ---------------------------------------------------------------------------
# Qualifications
# ---------------------------------------------------------------------------

def save_qualification(qual: dict) -> dict:
    with _lock:
        _init()
        if "id" not in qual:
            qual["id"] = str(uuid.uuid4())
        qual.setdefault("createdAt", datetime.now(UTC).isoformat())
        qual.setdefault("status", "pending")
        _qualifications[qual["id"]] = qual
        _write_store("qualifications.json", _qualifications)
    return qual


def get_qualification(qual_id: str) -> dict | None:
    with _lock:
        _init()
        return _qualifications.get(qual_id)


def list_qualifications(config_id: str | None = None, page_size: int = 20) -> list[dict]:
    with _lock:
        _init()
        all_q = list(_qualifications.values())
    if config_id:
        all_q = [q for q in all_q if q.get("configId") == config_id or q.get("config_id") == config_id]
    all_q.sort(key=lambda q: q.get("createdAt", ""), reverse=True)
    return all_q[:page_size]


def update_qualification(qual_id: str, updates: dict) -> dict | None:
    with _lock:
        _init()
        q = _qualifications.get(qual_id)
        if q is None:
            return None
        q = {**q, **updates}
        _qualifications[qual_id] = q
        _write_store("qualifications.json", _qualifications)
        return q


# ---------------------------------------------------------------------------
# Executions
# ---------------------------------------------------------------------------

def save_execution(exec_rec: dict) -> dict:
    with _lock:
        _init()
        if "id" not in exec_rec:
            exec_rec["id"] = str(uuid.uuid4())
        exec_rec.setdefault("createdAt", datetime.now(UTC).isoformat())
        exec_rec.setdefault("status", "queued")
        _executions[exec_rec["id"]] = exec_rec
        _write_store("executions.json", _executions)
    return exec_rec


def get_execution(exec_id: str) -> dict | None:
    with _lock:
        _init()
        return _executions.get(exec_id)


def list_executions(config_id: str | None = None, page_size: int = 20) -> list[dict]:
    with _lock:
        _init()
        all_e = list(_executions.values())
    if config_id:
        all_e = [e for e in all_e if e.get("configId") == config_id or e.get("config_id") == config_id]
    all_e.sort(key=lambda e: e.get("createdAt", ""), reverse=True)
    return all_e[:page_size]


# ---------------------------------------------------------------------------
# Evidence Reviews
# ---------------------------------------------------------------------------

def save_evidence_review(review: dict) -> dict:
    with _lock:
        _init()
        if "id" not in review:
            review["id"] = str(uuid.uuid4())
        review.setdefault("createdAt", datetime.now(UTC).isoformat())
        review.setdefault("status", "pending")
        _evidence_reviews[review["id"]] = review
        _write_store("evidence_reviews.json", _evidence_reviews)
    return review


def get_evidence_review(review_id: str) -> dict | None:
    with _lock:
        _init()
        return _evidence_reviews.get(review_id)


def get_evidence_review_by_evidence(evidence_id: str) -> dict | None:
    with _lock:
        _init()
        for r in _evidence_reviews.values():
            if r.get("evidenceId") == evidence_id or r.get("evidence_id") == evidence_id:
                return r
    return None


def list_evidence_reviews() -> list[dict]:
    with _lock:
        _init()
        return sorted(_evidence_reviews.values(), key=lambda r: r.get("createdAt", ""), reverse=True)


def update_evidence_review(review_id: str, updates: dict) -> dict | None:
    with _lock:
        _init()
        r = _evidence_reviews.get(review_id)
        if r is None:
            return None
        r = {**r, **updates}
        _evidence_reviews[review_id] = r
        _write_store("evidence_reviews.json", _evidence_reviews)
        return r


# ---------------------------------------------------------------------------
# Validation Reviews
# ---------------------------------------------------------------------------

def save_validation_review(review: dict) -> dict:
    with _lock:
        _init()
        if "id" not in review:
            review["id"] = str(uuid.uuid4())
        review.setdefault("createdAt", datetime.now(UTC).isoformat())
        review.setdefault("status", "pending")
        _validation_reviews[review["id"]] = review
        _write_store("validation_reviews.json", _validation_reviews)
    return review


def get_validation_review(review_id: str) -> dict | None:
    with _lock:
        _init()
        return _validation_reviews.get(review_id)


def list_validation_reviews(experiment_id: str | None = None, page_size: int = 20) -> list[dict]:
    with _lock:
        _init()
        all_r = list(_validation_reviews.values())
    if experiment_id:
        all_r = [r for r in all_r if r.get("experimentId") == experiment_id or r.get("experiment_id") == experiment_id]
    all_r.sort(key=lambda r: r.get("createdAt", ""), reverse=True)
    return all_r[:page_size]


def update_validation_review(review_id: str, updates: dict) -> dict | None:
    with _lock:
        _init()
        r = _validation_reviews.get(review_id)
        if r is None:
            return None
        r = {**r, **updates}
        _validation_reviews[review_id] = r
        _write_store("validation_reviews.json", _validation_reviews)
        return r


# ---------------------------------------------------------------------------
# Features & Parameters
# ---------------------------------------------------------------------------

def get_features() -> list[dict]:
    with _lock:
        _init()
        return list(_feature_catalogue)


def get_parameters() -> list[dict]:
    with _lock:
        _init()
        return list(_parameter_catalogue)
