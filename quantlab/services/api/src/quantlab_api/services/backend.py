"""Shared backend service singletons.

All packages are initialised once on first access (lazy singleton) and
re-used across every request.  Data is stored in the filesystem data
directories configured via environment variables or sensible defaults.

Environment variables (all prefixed ``QUANTLAB_``):
    QUANTLAB_DATA_DIR         – root directory for all persisted data
                                 (default: /tmp/quantlab-data)
    QUANTLAB_EVIDENCE_DIR     – override for evidence store root
    QUANTLAB_KNOWLEDGE_DIR    – override for knowledge engine data dir
"""

from __future__ import annotations

import os
import threading
from functools import lru_cache
from pathlib import Path

from kernel.events import EventDispatcher
from kernel.logging import get_logger

_LOG = get_logger("quantlab.api.services.backend")

# ---------------------------------------------------------------------------
# Directory helpers
# ---------------------------------------------------------------------------

def _data_root() -> Path:
    root = os.environ.get("QUANTLAB_DATA_DIR", "/tmp/quantlab-data")
    p = Path(root)
    p.mkdir(parents=True, exist_ok=True)
    return p


def _evidence_dir() -> Path:
    ev = os.environ.get("QUANTLAB_EVIDENCE_DIR")
    if ev:
        p = Path(ev)
    else:
        p = _data_root() / "evidence"
    p.mkdir(parents=True, exist_ok=True)
    return p


def _knowledge_dir() -> Path:
    kn = os.environ.get("QUANTLAB_KNOWLEDGE_DIR")
    if kn:
        p = Path(kn)
    else:
        p = _data_root() / "knowledge"
    p.mkdir(parents=True, exist_ok=True)
    return p


# ---------------------------------------------------------------------------
# Shared event dispatcher
# ---------------------------------------------------------------------------

_dispatcher_lock = threading.Lock()
_dispatcher_instance: EventDispatcher | None = None


def get_dispatcher() -> EventDispatcher:
    """Return the shared kernel EventDispatcher."""
    global _dispatcher_instance
    if _dispatcher_instance is None:
        with _dispatcher_lock:
            if _dispatcher_instance is None:
                _dispatcher_instance = EventDispatcher()
                _LOG.info("Kernel EventDispatcher initialised")
    return _dispatcher_instance


# ---------------------------------------------------------------------------
# Experiment Engine
# ---------------------------------------------------------------------------

_exp_registry_lock = threading.Lock()
_exp_registry_instance = None


def get_experiment_registry():
    """Return shared ExperimentRegistry."""
    global _exp_registry_instance
    if _exp_registry_instance is None:
        with _exp_registry_lock:
            if _exp_registry_instance is None:
                from quantlab_experiments.registry import ExperimentRegistry
                _exp_registry_instance = ExperimentRegistry()
                _LOG.info("ExperimentRegistry initialised")
    return _exp_registry_instance


def get_hypothesis_registry():
    """Return shared in-memory hypothesis store (dict)."""
    return _get_hyp_store()


_hyp_store: dict = {}
_hyp_lock = threading.Lock()


def _get_hyp_store() -> dict:
    return _hyp_store


def get_experiment_runner():
    """Return shared ExperimentRunner."""
    from quantlab_experiments.runner import ExperimentRunner
    return ExperimentRunner(get_experiment_registry(), get_dispatcher())


# ---------------------------------------------------------------------------
# Evidence Store
# ---------------------------------------------------------------------------

_evidence_store_lock = threading.Lock()
_evidence_store_instance = None


def get_evidence_store():
    """Return the shared EvidenceStore."""
    global _evidence_store_instance
    if _evidence_store_instance is None:
        with _evidence_store_lock:
            if _evidence_store_instance is None:
                from quantlab_evidence.store import EvidenceStore
                _evidence_store_instance = EvidenceStore(
                    str(_evidence_dir()),
                    dispatcher=get_dispatcher(),
                    verify_checksums=True,
                )
                _LOG.info(
                    "EvidenceStore initialised at %s",
                    _evidence_dir(),
                )
    return _evidence_store_instance


# ---------------------------------------------------------------------------
# Knowledge Engine
# ---------------------------------------------------------------------------

_knowledge_engine_lock = threading.Lock()
_knowledge_engine_instance = None


def get_knowledge_engine():
    """Return the shared KnowledgeEngine."""
    global _knowledge_engine_instance
    if _knowledge_engine_instance is None:
        with _knowledge_engine_lock:
            if _knowledge_engine_instance is None:
                from quantlab_knowledge.knowledge_engine import KnowledgeEngine
                ke = KnowledgeEngine(
                    data_dir=_knowledge_dir(),
                    dispatcher=get_dispatcher(),
                )
                # Load persisted state if available
                try:
                    ke.load()
                except Exception:  # noqa: BLE001
                    pass  # fresh start
                _knowledge_engine_instance = ke
                _LOG.info(
                    "KnowledgeEngine initialised at %s",
                    _knowledge_dir(),
                )
    return _knowledge_engine_instance


# ---------------------------------------------------------------------------
# Validation Registry
# ---------------------------------------------------------------------------

_val_registry_lock = threading.Lock()
_val_registry_instance = None


def get_validation_registry():
    """Return the shared ValidationRegistry."""
    global _val_registry_instance
    if _val_registry_instance is None:
        with _val_registry_lock:
            if _val_registry_instance is None:
                from quantlab_validation.validation_registry import ValidationRegistry
                _val_registry_instance = ValidationRegistry()
                _LOG.info("ValidationRegistry initialised")
    return _val_registry_instance


# ---------------------------------------------------------------------------
# Research Workspace
# ---------------------------------------------------------------------------

_workspace_lock = threading.Lock()
_workspace_instance = None


def get_workspace():
    """Return the shared ResearchWorkspace."""
    global _workspace_instance
    if _workspace_instance is None:
        with _workspace_lock:
            if _workspace_instance is None:
                from quantlab_research.workspace import ResearchWorkspace
                _workspace_instance = ResearchWorkspace(
                    str(_evidence_dir()),
                    dispatcher=get_dispatcher(),
                    verify_checksums=True,
                )
                _LOG.info("ResearchWorkspace initialised")
    return _workspace_instance


# ---------------------------------------------------------------------------
# Activity log (simple in-memory ring buffer)
# ---------------------------------------------------------------------------

_activity_lock = threading.Lock()
_activity_log: list[dict] = []
_ACTIVITY_MAX = 200


def append_activity(entry: dict) -> None:
    """Append an activity entry to the ring buffer."""
    with _activity_lock:
        _activity_log.append(entry)
        if len(_activity_log) > _ACTIVITY_MAX:
            _activity_log.pop(0)


def get_activity_log() -> list[dict]:
    """Return a copy of the current activity log."""
    with _activity_lock:
        return list(_activity_log)
