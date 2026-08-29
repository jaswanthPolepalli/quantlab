"""
quantlab_features.sma
=====================
Simple Moving Average (SMA) feature for QuantLab Milestone M005.

:class:`SimpleMovingAverage` appends an ``sma_<window>`` column to the
provided DataFrame, then publishes a ``feature.calculated`` event through
the Kernel dispatcher.

Design
------
* The window is configurable; defaults to 20.
* Input column is ``close`` (the OHLCV convention).
* Returns a **copy** of the DataFrame – the original is never mutated.
* NaN values in leading rows (< window) are intentionally preserved.
"""

from __future__ import annotations

import time
from typing import Any

import pandas as pd

from kernel.events import Event, EventDispatcher
from kernel.logging import get_logger

from quantlab_features.exceptions import FeatureException

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

DEFAULT_WINDOW = 20
INPUT_COLUMN = "close"

EVENT_FEATURE_CALCULATED = "feature.calculated"
EVENT_FEATURE_FAILED = "feature.failed"

_SOURCE = "quantlab_features.SimpleMovingAverage"

_logger = get_logger(_SOURCE)


# ---------------------------------------------------------------------------
# SimpleMovingAverage
# ---------------------------------------------------------------------------


class SimpleMovingAverage:
    """Compute a Simple Moving Average over the ``close`` column.

    Parameters
    ----------
    dispatcher:
        Kernel :class:`~kernel.events.EventDispatcher`.
    window:
        Rolling window size (number of periods).  Defaults to 20.
    """

    def __init__(
        self,
        dispatcher: EventDispatcher,
        *,
        window: int = DEFAULT_WINDOW,
    ) -> None:
        if window < 1:
            raise ValueError(f"window must be >= 1, got {window}")
        self._dispatcher = dispatcher
        self._window = window

    # ------------------------------------------------------------------
    # Public
    # ------------------------------------------------------------------

    @property
    def window(self) -> int:
        """The configured rolling window."""
        return self._window

    @property
    def output_column(self) -> str:
        """Name of the column added to the DataFrame."""
        return f"sma_{self._window}"

    def compute(self, df: pd.DataFrame) -> pd.DataFrame:
        """Compute the SMA and return an enriched copy of *df*.

        Parameters
        ----------
        df:
            DataFrame containing at least a ``close`` column.

        Returns
        -------
        pd.DataFrame
            Copy of *df* with the ``sma_<window>`` column appended.

        Raises
        ------
        FeatureException
            If the ``close`` column is absent.
        """
        _logger.info(
            "SimpleMovingAverage: computing SMA(window=%d) on %d rows",
            self._window,
            len(df),
        )
        start = time.perf_counter()

        try:
            result = self._compute_internal(df)
        except FeatureException as exc:
            duration = time.perf_counter() - start
            _logger.error(
                "SimpleMovingAverage: computation FAILED after %.4fs – %s",
                duration,
                exc.message,
            )
            self._publish_failure(str(exc))
            raise

        duration = time.perf_counter() - start
        non_nan = int(result[self.output_column].notna().sum())
        _logger.info(
            "SimpleMovingAverage: SMA computation SUCCESS – %d/%d non-NaN values, %.4fs",
            non_nan,
            len(result),
            duration,
        )
        self._publish_calculated(df=result, duration=duration)
        return result

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _compute_internal(self, df: pd.DataFrame) -> pd.DataFrame:
        if INPUT_COLUMN not in df.columns:
            raise FeatureException(
                f"Required column '{INPUT_COLUMN}' not found in DataFrame. "
                f"Available columns: {list(df.columns)}"
            )

        _logger.debug(
            "SimpleMovingAverage: computing rolling mean with min_periods=1, window=%d",
            self._window,
        )
        result = df.copy()
        result[self.output_column] = (
            df[INPUT_COLUMN].rolling(window=self._window, min_periods=self._window).mean()
        )
        return result

    # ------------------------------------------------------------------
    # Event helpers
    # ------------------------------------------------------------------

    def _publish_calculated(self, df: pd.DataFrame, duration: float) -> None:
        """Publish a ``feature.calculated`` event."""
        payload: dict[str, Any] = {
            "feature": "SimpleMovingAverage",
            "window": self._window,
            "output_column": self.output_column,
            "rows_total": len(df),
            "rows_with_value": int(df[self.output_column].notna().sum()),
            "duration_seconds": round(duration, 6),
        }
        event = Event(
            event_type=EVENT_FEATURE_CALCULATED,
            source=_SOURCE,
            payload=payload,
        )
        self._dispatcher.publish(event)
        _logger.debug(
            "SimpleMovingAverage: published event '%s'", EVENT_FEATURE_CALCULATED
        )

    def _publish_failure(self, error_message: str) -> None:
        """Publish a ``feature.failed`` event."""
        event = Event(
            event_type=EVENT_FEATURE_FAILED,
            source=_SOURCE,
            payload={"error": error_message},
        )
        self._dispatcher.publish(event)
        _logger.debug("SimpleMovingAverage: published event '%s'", EVENT_FEATURE_FAILED)
