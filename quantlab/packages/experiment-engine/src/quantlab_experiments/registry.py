"""
quantlab_experiments.registry
==============================
Experiment Registry – O(1) registration and lookup.

The registry is the single authoritative store for all experiments within
a research session.  It prevents duplicate IDs, supports filtered listing,
and exposes a search interface by name and tags (via hypothesis metadata).

Thread Safety
-------------
All mutations and lookups are protected by a reentrant lock.  The registry
is safe for concurrent use from multiple threads.

Performance
-----------
- register()  : O(1) amortised (dict insert + duplicate check)
- get()       : O(1)
- delete()    : O(1)
- list()      : O(n) where n = number of registered experiments
- search()    : O(n)
"""

from __future__ import annotations

import threading
from collections.abc import Callable
from typing import Any

from quantlab_experiments.exceptions import (
    ExperimentAlreadyExistsException,
    ExperimentNotFoundException,
)
from quantlab_experiments.experiment import Experiment


class ExperimentRegistry:
    """In-memory experiment registry with O(1) insert and lookup.

    Parameters
    ----------
    max_size:
        Optional upper bound on the number of registered experiments.
        ``None`` (default) means unlimited.
    """

    def __init__(self, *, max_size: int | None = None) -> None:
        self._store: dict[str, Experiment] = {}
        self._lock = threading.RLock()
        self._max_size = max_size

    # ------------------------------------------------------------------
    # Write operations
    # ------------------------------------------------------------------

    def register(self, experiment: Experiment) -> Experiment:
        """Register *experiment* in the registry.

        Parameters
        ----------
        experiment:
            The experiment to register.  Its ``status`` is advanced to
            ``REGISTERED`` automatically.

        Returns
        -------
        Experiment
            The registered experiment (status = REGISTERED).

        Raises
        ------
        ExperimentAlreadyExistsException
            If an experiment with the same ID is already registered.
        ValueError
            If the registry is full (``max_size`` exceeded).
        """
        from quantlab_experiments.status import ExperimentStatus, validate_transition

        with self._lock:
            if experiment.experiment_id in self._store:
                raise ExperimentAlreadyExistsException(experiment.experiment_id)
            if self._max_size is not None and len(self._store) >= self._max_size:
                raise ValueError(
                    f"Registry is full (max_size={self._max_size}). "
                    "Delete an experiment before registering a new one."
                )
            validate_transition(
                experiment.status,
                ExperimentStatus.REGISTERED,
                experiment.experiment_id,
            )
            registered = experiment.with_status(ExperimentStatus.REGISTERED)
            self._store[registered.experiment_id] = registered
            return registered

    def update(self, experiment: Experiment) -> Experiment:
        """Replace an existing registry entry with *experiment*.

        Used internally by the runner to persist status transitions.

        Raises
        ------
        ExperimentNotFoundException
            If the experiment is not in the registry.
        """
        with self._lock:
            if experiment.experiment_id not in self._store:
                raise ExperimentNotFoundException(experiment.experiment_id)
            self._store[experiment.experiment_id] = experiment
            return experiment

    def delete(self, experiment_id: str) -> None:
        """Remove an experiment from the registry.

        Raises
        ------
        ExperimentNotFoundException
            If the experiment is not registered.
        """
        with self._lock:
            if experiment_id not in self._store:
                raise ExperimentNotFoundException(experiment_id)
            del self._store[experiment_id]

    # ------------------------------------------------------------------
    # Read operations
    # ------------------------------------------------------------------

    def get(self, experiment_id: str) -> Experiment:
        """Return the experiment with *experiment_id*.

        Raises
        ------
        ExperimentNotFoundException
            If not found.
        """
        with self._lock:
            experiment = self._store.get(experiment_id)
        if experiment is None:
            raise ExperimentNotFoundException(experiment_id)
        return experiment

    def list(
        self,
        *,
        filter_fn: Callable[[Experiment], bool] | None = None,
    ) -> list[Experiment]:
        """Return all registered experiments, optionally filtered.

        Parameters
        ----------
        filter_fn:
            Optional predicate.  Only experiments for which the predicate
            returns ``True`` are included.

        Returns
        -------
        list[Experiment]
            Snapshot of matching experiments in insertion order.
        """
        with self._lock:
            experiments = list(self._store.values())
        if filter_fn is None:
            return experiments
        return [e for e in experiments if filter_fn(e)]

    def search(self, **criteria: Any) -> list[Experiment]:
        """Search registered experiments by field values.

        Supports matching on any :class:`~quantlab_experiments.experiment.Experiment`
        field.  String comparisons are case-insensitive substring matches;
        other types use equality.

        Parameters
        ----------
        **criteria:
            Keyword arguments where each key is an Experiment field name and
            the value is the pattern to match.

        Returns
        -------
        list[Experiment]
            All experiments that match all supplied criteria.

        Examples
        --------
        ::

            registry.search(name="sma")
            registry.search(status=ExperimentStatus.COMPLETED)
            registry.search(dataset_version="v2.1")
        """
        if not criteria:
            return self.list()

        def _matches(exp: Experiment) -> bool:
            for field, pattern in criteria.items():
                value = getattr(exp, field, None)
                if value is None and pattern is not None:
                    return False
                if isinstance(pattern, str) and isinstance(value, str):
                    if pattern.lower() not in value.lower():
                        return False
                elif value != pattern:
                    return False
            return True

        return self.list(filter_fn=_matches)

    # ------------------------------------------------------------------
    # Metadata
    # ------------------------------------------------------------------

    def __len__(self) -> int:
        with self._lock:
            return len(self._store)

    def __contains__(self, experiment_id: str) -> bool:
        with self._lock:
            return experiment_id in self._store

    def __repr__(self) -> str:
        with self._lock:
            count = len(self._store)
        return f"ExperimentRegistry(experiments={count})"
