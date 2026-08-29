"""Unit tests for quantlab_api.security.headers."""

from __future__ import annotations

import pytest

from quantlab_api.security.config import SecuritySettings
from quantlab_api.security.headers import (
    COEP_REQUIRE_CORP,
    COEP_UNSAFE_NONE,
    H_COEP,
    H_COOP,
    H_CORP,
    H_CSP,
    H_HSTS,
    H_PP,
    H_RP,
    H_XCTO,
    H_XFO,
    SECURITY_HEADERS_DEFAULT,
    build_headers,
)


@pytest.mark.unit
class TestHeaderConstants:
    def test_all_header_names_are_nonempty_strings(self) -> None:
        for h in (H_HSTS, H_XCTO, H_XFO, H_RP, H_PP, H_CSP, H_COOP, H_CORP, H_COEP):
            assert isinstance(h, str) and len(h) > 0

    def test_default_map_contains_all_nine_headers(self) -> None:
        expected = {H_HSTS, H_XCTO, H_XFO, H_RP, H_PP, H_CSP, H_COOP, H_CORP, H_COEP}
        assert expected == set(SECURITY_HEADERS_DEFAULT.keys())

    def test_xcto_default_is_nosniff(self) -> None:
        assert SECURITY_HEADERS_DEFAULT[H_XCTO] == "nosniff"

    def test_xfo_default_is_deny(self) -> None:
        assert SECURITY_HEADERS_DEFAULT[H_XFO] == "DENY"

    def test_hsts_includes_max_age_and_subdomains(self) -> None:
        value = SECURITY_HEADERS_DEFAULT[H_HSTS]
        assert "max-age=" in value
        assert "includeSubDomains" in value

    def test_csp_default_is_self_only(self) -> None:
        assert SECURITY_HEADERS_DEFAULT[H_CSP] == "default-src 'self'"


@pytest.mark.unit
class TestBuildHeaders:
    def _settings(self, **overrides: object) -> SecuritySettings:
        base = {
            "security_enabled": True,
            "security_headers_enabled": True,
            "hsts_enabled": True,
            "csp_policy": "default-src 'self'",
            "coep_policy": COEP_REQUIRE_CORP,
            "allowed_origins": ["http://localhost:3000"],
        }
        base.update(overrides)
        return SecuritySettings(**base)  # type: ignore[arg-type]

    def test_returns_empty_dict_when_headers_disabled(self) -> None:
        s = self._settings(security_headers_enabled=False)
        assert build_headers(s) == {}

    def test_all_nine_headers_present_when_fully_enabled(self) -> None:
        s = self._settings()
        headers = build_headers(s)
        for h in (H_XCTO, H_XFO, H_RP, H_PP, H_CSP, H_COOP, H_CORP, H_COEP, H_HSTS):
            assert h in headers, f"Missing header: {h}"

    def test_hsts_absent_when_hsts_disabled(self) -> None:
        s = self._settings(hsts_enabled=False)
        headers = build_headers(s)
        assert H_HSTS not in headers

    def test_hsts_present_when_hsts_enabled(self) -> None:
        s = self._settings(hsts_enabled=True)
        assert H_HSTS in build_headers(s)

    def test_custom_csp_policy_is_used(self) -> None:
        custom = "default-src 'none'; script-src 'self'"
        s = self._settings(csp_policy=custom)
        assert build_headers(s)[H_CSP] == custom

    def test_coep_require_corp(self) -> None:
        s = self._settings(coep_policy=COEP_REQUIRE_CORP)
        assert build_headers(s)[H_COEP] == COEP_REQUIRE_CORP

    def test_coep_unsafe_none(self) -> None:
        s = self._settings(coep_policy=COEP_UNSAFE_NONE)
        assert build_headers(s)[H_COEP] == COEP_UNSAFE_NONE

    def test_xcto_value_is_nosniff(self) -> None:
        s = self._settings()
        assert build_headers(s)[H_XCTO] == "nosniff"

    def test_xfo_value_is_deny(self) -> None:
        s = self._settings()
        assert build_headers(s)[H_XFO] == "DENY"

    def test_referrer_policy_value(self) -> None:
        s = self._settings()
        assert build_headers(s)[H_RP] == "strict-origin-when-cross-origin"

    def test_permissions_policy_disables_camera_mic_geo(self) -> None:
        s = self._settings()
        pp = build_headers(s)[H_PP]
        assert "camera=()" in pp
        assert "microphone=()" in pp
        assert "geolocation=()" in pp

    def test_coop_value_is_same_origin(self) -> None:
        s = self._settings()
        assert build_headers(s)[H_COOP] == "same-origin"

    def test_corp_value_is_same_origin(self) -> None:
        s = self._settings()
        assert build_headers(s)[H_CORP] == "same-origin"
