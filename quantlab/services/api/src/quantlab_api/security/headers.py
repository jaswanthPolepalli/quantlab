"""Security header definitions and default values.

Each header is documented with:
- Purpose
- Default value (production-safe)
- References (MDN / RFC / spec)

Usage::

    from quantlab_api.security.headers import build_headers

    headers = build_headers(settings)
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from quantlab_api.security.config import SecuritySettings


# ---------------------------------------------------------------------------
# Header name constants
# ---------------------------------------------------------------------------

H_HSTS = "Strict-Transport-Security"
"""
Forces HTTPS connections for the specified duration.

Default: ``max-age=31536000; includeSubDomains``
Reference: https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Strict-Transport-Security
RFC 6797
"""

H_XCTO = "X-Content-Type-Options"
"""
Prevents MIME-type sniffing by the browser.

Default: ``nosniff``
Reference: https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/X-Content-Type-Options
"""

H_XFO = "X-Frame-Options"
"""
Prevents clickjacking by disallowing the page to be embedded in an iframe.

Default: ``DENY``
Reference: https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/X-Frame-Options
"""

H_RP = "Referrer-Policy"
"""
Controls the Referer header sent with requests.

Default: ``strict-origin-when-cross-origin``
Reference: https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Referrer-Policy
"""

H_PP = "Permissions-Policy"
"""
Controls which browser features and APIs may be used.

Default: restrictive – disables camera, microphone, geolocation, payment,
usb, and interest-cohort.
Reference: https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Permissions-Policy
"""

H_CSP = "Content-Security-Policy"
"""
Controls what resources the browser is allowed to load.

Default: ``default-src 'self'`` – strictly same-origin only.
Reference: https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Content-Security-Policy
"""

H_COOP = "Cross-Origin-Opener-Policy"
"""
Isolates the browsing context from cross-origin windows.

Default: ``same-origin``
Reference: https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Cross-Origin-Opener-Policy
"""

H_CORP = "Cross-Origin-Resource-Policy"
"""
Prevents cross-origin reads of the resource.

Default: ``same-origin``
Reference: https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Cross-Origin-Resource-Policy
"""

H_COEP = "Cross-Origin-Embedder-Policy"
"""
Requires all sub-resources to opt in to cross-origin isolation.

Default: ``require-corp`` (configurable; set to ``unsafe-none`` when embedding
third-party resources that do not send CORP).
Reference: https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Cross-Origin-Embedder-Policy
"""

# ---------------------------------------------------------------------------
# Production-safe defaults (applied when headers are fully enabled)
# ---------------------------------------------------------------------------

SECURITY_HEADERS_DEFAULT: dict[str, str] = {
    H_HSTS: "max-age=31536000; includeSubDomains",
    H_XCTO: "nosniff",
    H_XFO: "DENY",
    H_RP: "strict-origin-when-cross-origin",
    H_PP: "camera=(), microphone=(), geolocation=(), payment=(), usb=(), interest-cohort=()",
    H_CSP: "default-src 'self'",
    H_COOP: "same-origin",
    H_CORP: "same-origin",
    H_COEP: "require-corp",
}

# Alternate COEP value for deployments that embed third-party content
COEP_UNSAFE_NONE = "unsafe-none"
COEP_REQUIRE_CORP = "require-corp"

# ---------------------------------------------------------------------------
# Builder
# ---------------------------------------------------------------------------


def build_headers(settings: "SecuritySettings") -> dict[str, str]:
    """Return the security headers dict derived from *settings*.

    Headers are only included when :attr:`~SecuritySettings.security_headers_enabled`
    is ``True``.  The HSTS header is additionally gated on
    :attr:`~SecuritySettings.hsts_enabled`.

    The CSP value comes from :attr:`~SecuritySettings.csp_policy` (falls back
    to the default).  COEP is driven by :attr:`~SecuritySettings.coep_policy`.

    Parameters
    ----------
    settings:
        Resolved :class:`~quantlab_api.security.config.SecuritySettings`.

    Returns
    -------
    dict[str, str]
        Mapping of header name → value ready to be injected into the response.
    """
    if not settings.security_headers_enabled:
        return {}

    headers: dict[str, str] = {
        H_XCTO: SECURITY_HEADERS_DEFAULT[H_XCTO],
        H_XFO: SECURITY_HEADERS_DEFAULT[H_XFO],
        H_RP: SECURITY_HEADERS_DEFAULT[H_RP],
        H_PP: SECURITY_HEADERS_DEFAULT[H_PP],
        H_COOP: SECURITY_HEADERS_DEFAULT[H_COOP],
        H_CORP: SECURITY_HEADERS_DEFAULT[H_CORP],
    }

    # HSTS is separately gated – must not be sent over plain HTTP
    if settings.hsts_enabled:
        headers[H_HSTS] = SECURITY_HEADERS_DEFAULT[H_HSTS]

    # CSP: use configured policy or fall back to default
    headers[H_CSP] = settings.csp_policy or SECURITY_HEADERS_DEFAULT[H_CSP]

    # COEP: configurable
    headers[H_COEP] = settings.coep_policy

    return headers
