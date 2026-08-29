"""
quantlab_validation.validation_registry
=========================================
Validation Registry – O(1) registration and lookup.

The registry is the single authoritative in-memory store for all
:class:`~quantlab_validation.validation.Validation` instances within a
process lifetime.  It prevents duplicate IDs, supports filtered listing,
and exposes a search interface by field values.

Thread Safety
-------------
All mutations and lookups are protected by a reentrant lock.  The registry
is safe for concurrent use from multiple threads.

Performance
-----------
- register()  : O(1) amortised (dict insert + duplicate check)
- get()       : O(1)
- exists()    : O(1)
- delete()    : O(1)
- list()      : O(n) where n = registered validations
- search()    : O(n)
"""

from __future__ import annotations

import threading
from collections.abc import Callable
from typing import Any

from quantlab_validation.exceptions import (
    ValidationAlreadyExistsException,
    ValidationNotFoundException,
)
from quantlab_validation.validation import Validation
from quantlab_validation.validation_status import ValidationStatus


class ValidationRegistry:
    """In-memory, thread-safe registry for Validation domain objects.

    Parameters
    ----------
    max_size:
        Optional upper bound on the number of registered validations.
        ``None`` (default) means unlimited.
    """

    def __init__(self, *, max_size: int | None = None) -> None:
        self._store: dict[str, Validation] = {}
        self._lock = threading.RLock()
        self._max_size = max_size

    # ------------------------------------------------------------------
    # Write operations
    # ------------------------------------------------------------------

    def register(self, validation: Validation) -> Validation:
        """Register *validation* in the registry.

        Parameters
        ----------
        validation:
            The :class:`~quantlab_validation.validation.Validation` to store.

        Returns
        -------
        Validation
            The registered validation (identical to the input).

        Raises
        ------
        ValidationAlreadyExistsException
            If a validation with the same ``validation_id`` already exists.
        ValueError
            If ``max_size`` has been reached.
        """
        with self._lock:
            if validation.validation_id in self._store:
                raise ValidationAlreadyExistsException(validation.validation_id)
            if self._max_size is not None and len(self._store) >= self._max_size:
                raise ValueError(
                    f"Registry is full (max_size={self._max_size}). "
                    "Delete a validation before registering a new one."
                )
            self._store[validation.validation_id] = validation
            return validation

    def update(self, validation: Validation) -> Validation:
        """Replace an existing registry entry with *validation*.

        Used internally to persist status transitions.

        Raises
        ------
        ValidationNotFoundException
            If the validation is not in the registry.
        """
        with self._lock:
            if validation.validation_id not in self._store:
                raise ValidationNotFoundException(validation.validation_id)
            self._store[validation.validation_id] = validation
            return validation

    def delete(self, validation_id: str) -> None:
        """Remove the validation with *validation_id* from the registry.

        Raises
        ------
        ValidationNotFoundException
            If no validation with that ID is registered.
        """
        with self._lock:
            if validation_id not in self._store:
                raise ValidationNotFoundException(validation_id)
            del self._store[validation_id]

    # ------------------------------------------------------------------
    # Read operations
    # ------------------------------------------------------------------

    def get(self, validation_id: str) -> Validation:
        """Return the validation with *validation_id*.

        Raises
        ------
        ValidationNotFoundException
            If not found.
        """
        with self._lock:
            validation = self._store.get(validation_id)
        if validation is None:
            raise ValidationNotFoundException(validation_id)
        return validation

    def exists(self, validation_id: str) -> bool:
        """Return ``True`` if *validation_id* is present in the registry."""
        with self._lock:
            return validation_id in self._store

    def list(
        self,
        *,
        filter_fn: Callable[[Validation], bool] | None = None,
    ) -> list[Validation]:
        """Return all registered validations, optionally filtered.

        Parameters
        ----------
        filter_fn:
            Optional predicate.  Only validations for which the predicate
            returns ``True`` are included.

        Returns
        -------
        list[Validation]
            Snapshot of matching validations in insertion order.
        """
        with self._lock:
            validations = list(self._store.values())
        if filter_fn is None:
            return validations
        return [v for v in validations if filter_fn(v)]

    def search(self, **criteria: Any) -> list[Validation]:
        """Search registered validations by field values.

        Supports matching on any :class:`~quantlab_validation.validation.Validation`
        attribute.  String comparisons are case-insensitive substring matches;
        other types use equality.

        Parameters
        ----------
        **criteria:
            Keyword arguments where each key is a Validation field name
            and the value is the pattern to match.

        Returns
        -------
        list[Validation]
            All validations matching all supplied criteria.

        Examples
        --------
        ::

            registry.search(validation_type=ValidationType.WALK_FORWARD)
            registry.search(status=ValidationStatus.PASSED)
            registry.search(experiment_id="exp-001")
        """
        if not criteria:
            return self.list()

        def _matches(val: Validation) -> bool:
            for field, pattern in criteria.items():
                value = getattr(val, field, None)
                if value is None and pattern is not None:
                    return False
                if isinstance(pattern, str) and isinstance(value, str):
                    if pattern.lower() not in value.lower():
                        return False
                elif value != pattern:
                    return False
            return True

        return self.list(filter_fn=_matches)

    def list_by_status(self, status: ValidationStatus) -> list[Validation]:
        """Return all validations with the given *status*.

        Parameters
        ----------
        status:
            The :class:`~quantlab_validation.validation_status.ValidationStatus`
            to filter by.

        Returns
        -------
        list[Validation]
            Matching validations in insertion order.
        """
        return self.list(filter_fn=lambda v: v.status == status)

    def list_by_experiment(self, experiment_id: str) -> list[Validation]:
        """Return all validations linked to *experiment_id*."""
        return self.list(filter_fn=lambda v: v.experiment_id == experiment_id)

    # ------------------------------------------------------------------
    # Metadata / dunder helpers
    # ------------------------------------------------------------------

    def __len__(self) -> int:
        with self._lock:
            return len(self._store)

    def __contains__(self, validation_id: str) -> bool:
        with self._lock:
            return validation_id in self._store

    def __repr__(self) -> str:
        with self._lock:
            count = len(self._store)
        return f"ValidationRegistry(validations={count})"
