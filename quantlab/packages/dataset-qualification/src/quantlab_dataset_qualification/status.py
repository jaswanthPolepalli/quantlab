"""
quantlab_dataset_qualification.status
======================================
Qualification status enumeration.
"""

from __future__ import annotations

from enum import Enum


class QualificationStatus(str, Enum):
    """Overall qualification verdict for a dataset.

    PASS    – Dataset meets all thresholds; suitable for experimentation.
    WARNING – Dataset has issues that reduce scientific rigour but is usable
              with caution.
    FAIL    – Dataset is unsuitable; experiment must not proceed.
    """

    PASS = "PASS"
    WARNING = "WARNING"
    FAIL = "FAIL"

    def __str__(self) -> str:
        return self.value
