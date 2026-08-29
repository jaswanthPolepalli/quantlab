"""
quantlab_data_loader
====================
Public API for the QuantLab CSV data-loading package.

Typical usage
-------------
::

    from quantlab_data_loader import CSVLoader
    from kernel.events import EventDispatcher

    dispatcher = EventDispatcher()
    loader = CSVLoader(dispatcher=dispatcher)
    dataset = loader.load("data/ohlcv.csv")

Events emitted
--------------
* ``data.dataset_loaded``  – published after a successful load.
* ``data.load_failed``     – published when loading raises an error.
"""

from __future__ import annotations

from quantlab_data_loader.exceptions import (
    DataLoaderException,
    MissingColumnsException,
    SchemaValidationException,
)
from quantlab_data_loader.loader import CSVLoader, Dataset

__all__ = [
    "CSVLoader",
    "Dataset",
    "DataLoaderException",
    "MissingColumnsException",
    "SchemaValidationException",
]
