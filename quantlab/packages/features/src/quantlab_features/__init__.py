"""
quantlab_features
=================
Public API for the QuantLab feature-computation package.

Typical usage
-------------
::

    from quantlab_features import SimpleMovingAverage
    from kernel.events import EventDispatcher

    dispatcher = EventDispatcher()
    sma = SimpleMovingAverage(dispatcher=dispatcher, window=20)
    enriched_df = sma.compute(dataset.dataframe)

Events emitted
--------------
* ``feature.calculated``  – published after a successful computation.
* ``feature.failed``      – published when computation raises an error.
"""

from __future__ import annotations

from quantlab_features.exceptions import FeatureException, InsufficientDataException
from quantlab_features.sma import SimpleMovingAverage

__all__ = [
    "SimpleMovingAverage",
    "FeatureException",
    "InsufficientDataException",
]
