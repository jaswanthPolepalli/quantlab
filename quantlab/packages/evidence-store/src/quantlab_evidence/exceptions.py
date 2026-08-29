"""
quantlab_evidence.exceptions
=============================
All exceptions raised by the Evidence Store.

Hierarchy
---------
EvidenceStoreException
├── EvidenceNotFoundException
├── EvidenceAlreadyExistsException
├── EvidenceImmutabilityException
├── EvidenceChecksumException
├── EvidenceValidationException
├── EvidenceRelationshipException
└── EvidenceSearchException
"""

from __future__ import annotations


class EvidenceStoreException(Exception):
    """Base exception for all Evidence Store errors."""

    def __init__(self, message: str, *, evidence_id: str | None = None) -> None:
        super().__init__(message)
        self.evidence_id = evidence_id

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}({str(self)!r})"


class EvidenceNotFoundException(EvidenceStoreException):
    """Raised when evidence cannot be found by its ID."""

    def __init__(self, evidence_id: str) -> None:
        super().__init__(f"Evidence not found: {evidence_id!r}", evidence_id=evidence_id)


class EvidenceAlreadyExistsException(EvidenceStoreException):
    """Raised when evidence with the same ID already exists in the store."""

    def __init__(self, evidence_id: str) -> None:
        super().__init__(
            f"Evidence already exists: {evidence_id!r}", evidence_id=evidence_id
        )


class EvidenceImmutabilityException(EvidenceStoreException):
    """Raised when a caller attempts to mutate an immutable evidence record."""

    def __init__(self, evidence_id: str, detail: str = "") -> None:
        msg = f"Evidence {evidence_id!r} is immutable and cannot be modified."
        if detail:
            msg = f"{msg} {detail}"
        super().__init__(msg, evidence_id=evidence_id)


class EvidenceChecksumException(EvidenceStoreException):
    """Raised when a stored evidence checksum does not match the computed value."""

    def __init__(self, evidence_id: str, expected: str, actual: str) -> None:
        super().__init__(
            f"Checksum mismatch for evidence {evidence_id!r}: "
            f"expected={expected!r}, actual={actual!r}",
            evidence_id=evidence_id,
        )
        self.expected = expected
        self.actual = actual


class EvidenceValidationException(EvidenceStoreException):
    """Raised when evidence data fails structural or semantic validation."""

    def __init__(self, message: str, *, evidence_id: str | None = None) -> None:
        super().__init__(message, evidence_id=evidence_id)


class EvidenceRelationshipException(EvidenceStoreException):
    """Raised on invalid relationship operations between evidence records."""

    def __init__(self, message: str, *, evidence_id: str | None = None) -> None:
        super().__init__(message, evidence_id=evidence_id)


class EvidenceSearchException(EvidenceStoreException):
    """Raised when a search query is malformed or cannot be executed."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
