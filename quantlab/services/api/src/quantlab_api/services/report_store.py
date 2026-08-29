"""In-process report store.

Stores ResearchReport instances in memory (keyed by report_id).
Reports are serialised to the data directory so they survive restarts.
"""

from __future__ import annotations

import json
import os
import threading
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from kernel.logging import get_logger

_LOG = get_logger("quantlab.api.services.report_store")

_lock = threading.Lock()
_reports: dict[str, dict] = {}  # report_id → plain dict
_loaded = False
_store_path: Path | None = None


def _get_path() -> Path:
    root = os.environ.get("QUANTLAB_DATA_DIR", "/tmp/quantlab-data")
    p = Path(root) / "reports"
    p.mkdir(parents=True, exist_ok=True)
    return p


def _load_all() -> None:
    global _loaded
    if _loaded:
        return
    path = _get_path()
    for f in path.glob("*.json"):
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
            _reports[data["report_id"]] = data
        except Exception as exc:  # noqa: BLE001
            _LOG.warning("Failed to load report %s: %s", f, exc)
    _loaded = True


def _save(report_dict: dict) -> None:
    path = _get_path()
    rid = report_dict["report_id"]
    (path / f"{rid}.json").write_text(
        json.dumps(report_dict, indent=2, default=str), encoding="utf-8"
    )


def save_report(report_dict: dict) -> dict:
    """Save a report dict and return it."""
    with _lock:
        _load_all()
        _reports[report_dict["report_id"]] = report_dict
        _save(report_dict)
    return report_dict


def get_report(report_id: str) -> dict | None:
    with _lock:
        _load_all()
        return _reports.get(report_id)


def list_reports(*, experiment_id: str | None = None, page_size: int = 20) -> list[dict]:
    with _lock:
        _load_all()
        all_r = list(_reports.values())
    if experiment_id:
        all_r = [r for r in all_r if r.get("experiment", {}).get("experiment_id") == experiment_id]
    all_r.sort(key=lambda r: r.get("generated_at", ""), reverse=True)
    return all_r[:page_size]


def publish_report(report_id: str) -> dict | None:
    with _lock:
        _load_all()
        r = _reports.get(report_id)
        if r is None:
            return None
        r = dict(r)
        r["published"] = True
        r["published_at"] = datetime.now(UTC).isoformat()
        _reports[report_id] = r
        _save(r)
        return r
