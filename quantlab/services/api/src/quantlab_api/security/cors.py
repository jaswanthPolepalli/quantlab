"""Configuration-driven CORS utilities.

Replaces the wildcard ``CORSMiddleware`` configuration in ``app.py`` with
an explicit, validated, settings-backed setup.

Public API
----------
- :func:`validate_origin` – check a single origin string
- :func:`build_cors_kwargs` – build the kwargs dict for ``CORSMiddleware``

Logging
-------
CORS violations (invalid origins) are logged at WARNING level via the
standard Python logging hierarchy (``quantlab_api.security.cors``).
Secrets are never included in log messages.
"""

from __future__ import annotations

import logging
import re
from typing import TYPE_CHECKING
from urllib.parse import urlparse

if TYPE_CHECKING:
    from quantlab_api.security.config import SecuritySettings

logger = logging.getLogger(__name__)

# Scheme-host-port pattern: https://host or http://host[:port]
_ORIGIN_RE = re.compile(
    r"^https?://"           # scheme (http or https)
    r"[a-zA-Z0-9._\-]+"    # hostname / IP
    r"(:\d{1,5})?$"        # optional port
)


def validate_origin(origin: str) -> bool:
    """Return ``True`` when *origin* is a structurally valid HTTP/HTTPS origin.

    Validation rules:

    1. Must start with ``http://`` or ``https://``.
    2. Must not contain a path, query string, or fragment.
    3. Must not be the bare wildcard ``*``.
    4. Port (if present) must be in the range 1–65535.

    Parameters
    ----------
    origin:
        Raw origin string to validate (e.g. ``"https://app.quantlab.io"``).

    Returns
    -------
    bool
        ``True`` when structurally valid, ``False`` otherwise.
    """
    if not origin or origin == "*":
        return False

    if not _ORIGIN_RE.match(origin):
        return False

    try:
        parsed = urlparse(origin)
        # Access .port to trigger ValueError on out-of-range ports in Python 3.14+
        _ = parsed.port
    except ValueError:
        return False

    # Must have a scheme and netloc; must not have path, query, or fragment
    if not parsed.scheme or not parsed.netloc:
        return False
    if parsed.path not in ("", "/"):
        return False
    if parsed.query or parsed.fragment:
        return False

    # Validate port range when present (belt-and-suspenders check)
    if parsed.port is not None and not (1 <= parsed.port <= 65535):
        return False

    return True


def _validate_and_filter_origins(origins: list[str]) -> list[str]:
    """Return only structurally valid origins; log a warning for each invalid one."""
    valid: list[str] = []
    for origin in origins:
        if validate_origin(origin):
            valid.append(origin)
        else:
            # Log without including any credential fragment that might appear
            # in a mis-pasted origin string.
            logger.warning(
                "CORS: rejected invalid origin (omitted for security). "
                "Verify QUANTLAB_ALLOWED_ORIGINS configuration."
            )
    return valid


def build_cors_kwargs(settings: "SecuritySettings") -> dict[str, object]:
    """Build the keyword-argument dict for ``CORSMiddleware``.

    The returned dict is safe to unpack directly::

        app.add_middleware(CORSMiddleware, **build_cors_kwargs(sec_settings))

    When :attr:`~SecuritySettings.security_enabled` is ``False``, returns a
    maximally permissive dict suitable for **local development only**.

    Parameters
    ----------
    settings:
        Resolved :class:`~quantlab_api.security.config.SecuritySettings`.

    Returns
    -------
    dict[str, object]
        Keyword arguments for Starlette's ``CORSMiddleware``.
    """
    if not settings.security_enabled:
        logger.warning(
            "CORS: security_enabled=False – using permissive wildcard config. "
            "This must NOT be used in production."
        )
        return {
            "allow_origins": ["*"],
            "allow_credentials": False,
            "allow_methods": ["*"],
            "allow_headers": ["*"],
            "max_age": 600,
        }

    valid_origins = _validate_and_filter_origins(settings.allowed_origins)

    if not valid_origins:
        logger.error(
            "CORS: no valid allowed_origins remain after validation. "
            "All cross-origin requests will be rejected."
        )

    return {
        "allow_origins": valid_origins,
        "allow_credentials": settings.allow_credentials,
        "allow_methods": settings.allowed_methods,
        "allow_headers": settings.allowed_headers,
        "max_age": settings.cors_max_age,
    }
