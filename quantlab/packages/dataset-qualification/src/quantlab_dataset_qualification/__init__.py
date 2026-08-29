"""
quantlab_dataset_qualification
================================
Dataset Qualification Framework for QuantLab.

Evaluates whether a dataset is scientifically suitable for experimentation
before any experiment is allowed to execute.

Public API
----------
* :class:`DatasetQualifier`    – primary entry point
* :class:`QualificationConfig` – configuration dataclass
* :class:`QualificationReport` – immutable report produced by the qualifier
* :class:`QualificationStatus` – PASS / WARNING / FAIL enum
* :class:`CheckResult`         – per-check result record
* :class:`DatasetStatistics`   – scalar dataset statistics

Events
------
* ``dataset.qualified`` – published on PASS or WARNING
* ``dataset.rejected``  – published on FAIL

Example
-------
::

    import pandas as pd
    from kernel.events import EventDispatcher
    from quantlab_dataset_qualification import (
        DatasetQualifier,
        QualificationConfig,
        QualificationStatus,
    )

    dispatcher = EventDispatcher()
    config = QualificationConfig(min_rows=50, required_features=["close"])
    qualifier = DatasetQualifier(dispatcher=dispatcher, config=config)

    df = pd.read_csv("my_dataset.csv")
    report = qualifier.qualify(df, dataset_id="my-dataset-v1")

    print(report.overall_status)      # WARNING / PASS / FAIL
    print(report.suitability_score)   # 0–100
    print(report.recommendations)     # list of strings
"""

from __future__ import annotations

from quantlab_dataset_qualification.exceptions import (
    DatasetQualificationException,
    InsufficientDataException,
    MissingRequiredColumnsException,
    QualificationConfigurationException,
)
from quantlab_dataset_qualification.qualifier import DatasetQualifier, QualificationConfig
from quantlab_dataset_qualification.report import (
    CheckResult,
    DatasetStatistics,
    QualificationReport,
)
from quantlab_dataset_qualification.status import QualificationStatus
from quantlab_dataset_qualification.version import __version__

__all__ = [
    # Core
    "DatasetQualifier",
    "QualificationConfig",
    "QualificationReport",
    "QualificationStatus",
    "CheckResult",
    "DatasetStatistics",
    # Exceptions
    "DatasetQualificationException",
    "QualificationConfigurationException",
    "InsufficientDataException",
    "MissingRequiredColumnsException",
    # Version
    "__version__",
]
