"""
kernel.logging.levels
=====================
Custom log level definitions extending Python's standard logging module.

Adds TRACE (5) as a level below DEBUG to support fine-grained diagnostic
output without polluting DEBUG streams.  All standard levels are re-exported
so callers need import only this module.
"""

from __future__ import annotations

import logging

# ---------------------------------------------------------------------------
# Custom levels
# ---------------------------------------------------------------------------

TRACE: int = 5

logging.addLevelName(TRACE, "TRACE")

# Re-export standard levels for convenience.
DEBUG: int = logging.DEBUG
INFO: int = logging.INFO
WARNING: int = logging.WARNING
ERROR: int = logging.ERROR
CRITICAL: int = logging.CRITICAL

# ---------------------------------------------------------------------------
# Level name mapping
# ---------------------------------------------------------------------------

_NAME_TO_LEVEL: dict[str, int] = {
    "TRACE": TRACE,
    "DEBUG": DEBUG,
    "INFO": INFO,
    "WARNING": WARNING,
    "WARN": WARNING,
    "ERROR": ERROR,
    "CRITICAL": CRITICAL,
    "FATAL": CRITICAL,
}

_LEVEL_TO_NAME: dict[int, str] = {
    TRACE: "TRACE",
    DEBUG: "DEBUG",
    INFO: "INFO",
    WARNING: "WARNING",
    ERROR: "ERROR",
    CRITICAL: "CRITICAL",
}


def resolve_level(level: int | str) -> int:
    """Convert a level name or integer to its numeric value.

    Parameters
    ----------
    level:
        A log level name (case-insensitive) or an integer level value.

    Returns
    -------
    int
        Numeric log level.

    Raises
    ------
    ValueError
        When *level* is a string that is not recognised.
    """
    if isinstance(level, int):
        return level
    key = level.upper()
    if key not in _NAME_TO_LEVEL:
        raise ValueError(f"Unknown log level {level!r}. Valid names: {sorted(_NAME_TO_LEVEL)}")
    return _NAME_TO_LEVEL[key]


def level_name(level: int) -> str:
    """Return the canonical name for a numeric level.

    Falls back to ``logging.getLevelName`` for levels not in the custom map.
    """
    return _LEVEL_TO_NAME.get(level, logging.getLevelName(level))
