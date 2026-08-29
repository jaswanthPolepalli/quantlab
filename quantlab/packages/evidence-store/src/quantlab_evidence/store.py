"""
quantlab_evidence.store
========================
QuantLab Evidence Store – production-grade, filesystem-based immutable
evidence repository.

Architecture
------------
Evidence is stored as JSON files under a configurable root directory::

    <root>/
        <evidence_id>/
            evidence.json      ← canonical evidence record
            .meta.json         ← store-internal metadata

The directory name IS the evidence_id (UUID v4), giving O(1) existence
checks via ``os.path.isdir``.  No database is used; the in-memory
:class:`~quantlab_evidence.registry.EvidenceRegistry` provides O(1)
lookups after initial load.

Immutability
------------
Once written, ``evidence.json`` is never overwritten.  Calling
:meth:`EvidenceStore.save` with an existing ID raises
:class:`~quantlab_evidence.exceptions.EvidenceAlreadyExistsException`.
To record a new version, callers use
:meth:`~quantlab_evidence.evidence.Evidence.new_version` and save the
resulting record independently.

Lifecycle events
----------------
Three events are published through the kernel event dispatcher:

* ``evidence.created``  – after successful persist
* ``evidence.updated``  – after a new version is persisted
* ``evidence.deleted``  – after a soft-delete marker is written

Logging
-------
All store operations are instrumented via ``kernel.logging``.
"""

from __future__ import annotations

import json
import os
import shutil
from datetime import UTC, datetime
from typing import Any

from kernel.events import Event, EventDispatcher
from kernel.logging import get_logger

from quantlab_evidence.evidence import Evidence
from quantlab_evidence.exceptions import (
    EvidenceAlreadyExistsException,
    EvidenceChecksumException,
    EvidenceNotFoundException,
)
from quantlab_evidence.query import EvidenceQuery
from quantlab_evidence.registry import EvidenceRegistry
from quantlab_evidence.search import EvidenceSearchEngine
from quantlab_evidence.summary import EvidenceStoreSummary, generate_store_summary

_LOG = get_logger("quantlab.evidence.store")

# File name constants
_EVIDENCE_FILE = "evidence.json"
_META_FILE = ".meta.json"
_DELETED_MARKER = ".deleted"


class EvidenceStore:
    """Filesystem-backed immutable evidence repository.

    Parameters
    ----------
    root_dir:
        Absolute path to the directory where evidence will be persisted.
        Created automatically if it does not exist.
    dispatcher:
        Kernel event dispatcher for lifecycle event publishing.
        If ``None``, events are silently suppressed.
    verify_checksums:
        When ``True`` (default), the SHA-256 checksum of every loaded
        evidence record is verified on read.  Set to ``False`` to trade
        integrity guarantees for speed.
    """

    def __init__(
        self,
        root_dir: str,
        *,
        dispatcher: EventDispatcher | None = None,
        verify_checksums: bool = True,
    ) -> None:
        self._root = os.path.abspath(root_dir)
        self._dispatcher = dispatcher
        self._verify = verify_checksums
        self._registry = EvidenceRegistry()

        os.makedirs(self._root, exist_ok=True)
        self._load_all()
        _LOG.info(
            "EvidenceStore initialised",
            extra={"root_dir": self._root, "loaded": self._registry.count()},
        )

    # ------------------------------------------------------------------
    # Core CRUD
    # ------------------------------------------------------------------

    def save(self, evidence: Evidence) -> Evidence:
        """Persist a new evidence record to the store.

        Parameters
        ----------
        evidence:
            The evidence to persist.  Must not already exist in the store.

        Returns
        -------
        Evidence
            The persisted evidence (identical to input; returned for chaining).

        Raises
        ------
        EvidenceAlreadyExistsException
            If an evidence record with the same ``evidence_id`` already exists.
        """
        eid = evidence.evidence_id

        if self._registry.exists(eid) or self._exists_on_disk(eid):
            raise EvidenceAlreadyExistsException(eid)

        ev_dir = self._evidence_dir(eid)
        os.makedirs(ev_dir, exist_ok=True)

        # Write canonical evidence file
        ev_path = os.path.join(ev_dir, _EVIDENCE_FILE)
        _write_json(ev_path, evidence.to_dict())

        # Write store-internal metadata
        meta_path = os.path.join(ev_dir, _META_FILE)
        _write_json(meta_path, _build_meta(evidence))

        # Update in-memory registry
        self._registry.add(evidence)

        # Publish lifecycle event
        is_version = evidence.previous_version_id is not None
        event_type = "evidence.updated" if is_version else "evidence.created"
        self._publish(event_type, evidence)

        _LOG.info(
            "Evidence saved",
            extra={
                "evidence_id": eid,
                "experiment_id": evidence.experiment_id,
                "version": evidence.version,
                "event_type": event_type,
            },
        )
        return evidence

    def load(self, evidence_id: str) -> Evidence:
        """Load an evidence record by ID.

        Parameters
        ----------
        evidence_id:
            The UUID of the evidence to load.

        Returns
        -------
        Evidence
            The loaded evidence record.

        Raises
        ------
        EvidenceNotFoundException
            If no evidence with that ID exists.
        EvidenceChecksumException
            If checksum verification is enabled and the digest does not match.
        """
        # Fast path: registry hit
        ev = self._registry.get(evidence_id)
        if ev is not None:
            return ev

        # Slow path: not in registry (e.g. deleted from index but on disk)
        if not self._exists_on_disk(evidence_id):
            raise EvidenceNotFoundException(evidence_id)

        ev = self._load_from_disk(evidence_id)
        return ev

    def exists(self, evidence_id: str) -> bool:
        """Return ``True`` when evidence with the given ID is in the store."""
        return self._registry.exists(evidence_id) or self._exists_on_disk(evidence_id)

    def delete(self, evidence_id: str) -> None:
        """Soft-delete an evidence record.

        The JSON files are preserved; a ```.deleted``` marker is written so
        the record is excluded from all subsequent reads and searches.
        The in-memory index entry is removed.

        Parameters
        ----------
        evidence_id:
            The UUID of the evidence to delete.

        Raises
        ------
        EvidenceNotFoundException
            If no evidence with that ID exists.
        """
        if not self.exists(evidence_id):
            raise EvidenceNotFoundException(evidence_id)

        ev_dir = self._evidence_dir(evidence_id)
        marker = os.path.join(ev_dir, _DELETED_MARKER)
        _write_json(
            marker,
            {"deleted_at": datetime.now(tz=UTC).isoformat(), "evidence_id": evidence_id},
        )

        self._registry.remove(evidence_id)
        self._publish("evidence.deleted", None, extra={"evidence_id": evidence_id})

        _LOG.info("Evidence soft-deleted", extra={"evidence_id": evidence_id})

    def list(
        self,
        *,
        experiment_id: str | None = None,
        hypothesis_id: str | None = None,
        tag: str | None = None,
    ) -> list[Evidence]:
        """Return evidence records, optionally filtered by a single dimension.

        For multi-dimensional filtering, use :meth:`search` or :meth:`filter`.

        Parameters
        ----------
        experiment_id:
            If given, return only evidence for this experiment.
        hypothesis_id:
            If given, return only evidence for this hypothesis.
        tag:
            If given, return only evidence carrying this tag.

        Returns
        -------
        list[Evidence]
            Matched records, newest-first.
        """
        if experiment_id is not None:
            results = self._registry.by_experiment(experiment_id)
        elif hypothesis_id is not None:
            results = self._registry.by_hypothesis(hypothesis_id)
        elif tag is not None:
            results = self._registry.by_tag(tag)
        else:
            results = self._registry.all()

        return sorted(results, key=lambda e: e.created_at, reverse=True)

    def search(self, query: EvidenceQuery, *, text: str | None = None) -> list[Evidence]:
        """Execute a declarative search query against the store.

        Parameters
        ----------
        query:
            A :class:`~quantlab_evidence.query.EvidenceQuery` instance.
        text:
            Optional free-text search term.

        Returns
        -------
        list[Evidence]
            Matching records, newest-first.
        """
        engine = EvidenceSearchEngine(self._registry.all())
        return engine.query(query, text=text)

    def filter(self, **kwargs: Any) -> list[Evidence]:
        """Convenience wrapper: build an :class:`EvidenceQuery` from kwargs and search.

        Examples
        --------
        >>> store.filter(experiment_id="exp-1", tags=["production"])
        """
        query = EvidenceQuery(**kwargs)
        return self.search(query)

    def summary(self) -> EvidenceStoreSummary:
        """Generate a store summary in < 50 ms.

        Returns
        -------
        EvidenceStoreSummary
            Lightweight snapshot of the store's current state.
        """
        return generate_store_summary(self._registry.all())

    def version_chain(self, evidence_id: str) -> list[Evidence]:
        """Return the complete version history for an evidence record.

        Parameters
        ----------
        evidence_id:
            Any evidence_id in the chain.

        Returns
        -------
        list[Evidence]
            All versions, oldest first.
        """
        return self._registry.version_chain(evidence_id)

    def count(self) -> int:
        """Return the number of live (non-deleted) evidence records."""
        return self._registry.count()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _evidence_dir(self, evidence_id: str) -> str:
        return os.path.join(self._root, evidence_id)

    def _exists_on_disk(self, evidence_id: str) -> bool:
        ev_path = os.path.join(self._evidence_dir(evidence_id), _EVIDENCE_FILE)
        marker = os.path.join(self._evidence_dir(evidence_id), _DELETED_MARKER)
        return os.path.isfile(ev_path) and not os.path.isfile(marker)

    def _load_from_disk(self, evidence_id: str) -> Evidence:
        ev_path = os.path.join(self._evidence_dir(evidence_id), _EVIDENCE_FILE)
        data = _read_json(ev_path)
        ev = Evidence.from_dict(data)

        if self._verify and not ev.verify_checksum():
            stored = ev.checksum
            from quantlab_evidence.evidence import _compute_checksum
            computed = _compute_checksum(ev)
            raise EvidenceChecksumException(evidence_id, stored, computed)

        return ev

    def _load_all(self) -> None:
        """Scan the root directory and populate the registry on startup."""
        if not os.path.isdir(self._root):
            return

        for entry in os.scandir(self._root):
            if not entry.is_dir():
                continue
            evidence_id = entry.name
            marker = os.path.join(entry.path, _DELETED_MARKER)
            if os.path.isfile(marker):
                continue  # Skip soft-deleted
            ev_path = os.path.join(entry.path, _EVIDENCE_FILE)
            if not os.path.isfile(ev_path):
                continue
            try:
                ev = self._load_from_disk(evidence_id)
                self._registry.add(ev)
            except Exception as exc:  # noqa: BLE001
                _LOG.warning(
                    "Failed to load evidence record – skipping",
                    extra={"evidence_id": evidence_id, "error": str(exc)},
                )

    def _publish(
        self,
        event_type: str,
        evidence: Evidence | None,
        extra: dict[str, Any] | None = None,
    ) -> None:
        if self._dispatcher is None:
            return
        payload: dict[str, Any] = extra or {}
        if evidence is not None:
            payload = {
                "evidence_id": evidence.evidence_id,
                "experiment_id": evidence.experiment_id,
                "version": evidence.version,
                **(extra or {}),
            }
        try:
            event = Event(
                event_type=event_type,
                source="quantlab.evidence.store",
                payload=payload,
            )
            self._dispatcher.publish(event)
        except Exception as exc:  # noqa: BLE001
            _LOG.warning(
                "Failed to publish evidence lifecycle event",
                extra={"event_type": event_type, "error": str(exc)},
            )


# ---------------------------------------------------------------------------
# Filesystem helpers
# ---------------------------------------------------------------------------

def _write_json(path: str, data: dict[str, Any]) -> None:
    """Atomically write JSON to *path* (write to temp then rename)."""
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


def _read_json(path: str) -> dict[str, Any]:
    """Read and parse a JSON file."""
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)  # type: ignore[no-any-return]


def _build_meta(evidence: Evidence) -> dict[str, Any]:
    """Build store-internal metadata for an evidence record."""
    return {
        "evidence_id": evidence.evidence_id,
        "stored_at": datetime.now(tz=UTC).isoformat(),
        "version": evidence.version,
        "previous_version_id": evidence.previous_version_id,
        "experiment_id": evidence.experiment_id,
        "hypothesis_id": evidence.hypothesis_id,
        "checksum": evidence.checksum,
    }
