"""QuantLab API – Security hardening layer.

Exposes the public surface for the security package:

- :class:`~quantlab_api.security.config.SecuritySettings` – typed settings
- :func:`~quantlab_api.security.config.get_security_settings` – cached factory
- :class:`~quantlab_api.security.middleware.SecurityHeadersMiddleware` – ASGI middleware
- :func:`~quantlab_api.security.cors.build_cors_kwargs` – CORS configuration builder
- :func:`~quantlab_api.security.cors.validate_origin` – strict origin validator
- :mod:`~quantlab_api.security.headers` – header constant definitions
"""

from __future__ import annotations

from quantlab_api.security.config import SecuritySettings, get_security_settings
from quantlab_api.security.cors import build_cors_kwargs, validate_origin
from quantlab_api.security.headers import SECURITY_HEADERS_DEFAULT
from quantlab_api.security.middleware import SecurityHeadersMiddleware

__all__ = [
    "SecuritySettings",
    "get_security_settings",
    "SecurityHeadersMiddleware",
    "build_cors_kwargs",
    "validate_origin",
    "SECURITY_HEADERS_DEFAULT",
]
