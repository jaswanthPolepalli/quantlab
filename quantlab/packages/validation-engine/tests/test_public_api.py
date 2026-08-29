"""
Tests for the public API surface of quantlab_validation.

Verifies that all symbols listed in __all__ are importable and that the
package version is correctly set.
"""

from __future__ import annotations

import importlib
from typing import ClassVar

import pytest

import quantlab_validation as qv


class TestPublicAPIImports:
    """All symbols in __all__ must be importable from quantlab_validation."""

    _EXPECTED_SYMBOLS: ClassVar[list[str]] = [
        "Validation",
        "ValidationMetadata",
        "ValidationRegistry",
        "ValidationRequest",
        "ValidationType",
        "ValidationResult",
        "ValidationStatus",
        "allowed_transitions",
        "validate_status_transition",
        "DuplicateRequestException",
        "InvalidValidationException",
        "InvalidValidationTransitionException",
        "ValidationAlreadyExistsException",
        "ValidationEngineException",
        "ValidationNotFoundException",
        "ValidationRegistryException",
        "ValidationRequestException",
        "__version__",
        "__version_info__",
    ]

    @pytest.mark.parametrize("symbol", _EXPECTED_SYMBOLS)
    def test_symbol_importable(self, symbol: str) -> None:
        assert hasattr(qv, symbol), f"Missing public symbol: {symbol}"

    def test_all_contains_expected(self) -> None:
        for sym in self._EXPECTED_SYMBOLS:
            assert sym in qv.__all__, f"{sym} missing from __all__"


class TestVersion:
    def test_version_string(self) -> None:
        assert isinstance(qv.__version__, str)
        parts = qv.__version__.split(".")
        assert len(parts) == 3

    def test_version_info_tuple(self) -> None:
        assert isinstance(qv.__version_info__, tuple)
        assert len(qv.__version_info__) == 3
        assert all(isinstance(p, int) for p in qv.__version_info__)

    def test_version_matches_version_info(self) -> None:
        expected = ".".join(str(p) for p in qv.__version_info__)
        assert qv.__version__ == expected


class TestModuleSubmoduleImports:
    """Individual submodules can be imported directly."""

    _MODULES: ClassVar[list[str]] = [
        "quantlab_validation.validation",
        "quantlab_validation.validation_metadata",
        "quantlab_validation.validation_registry",
        "quantlab_validation.validation_request",
        "quantlab_validation.validation_result",
        "quantlab_validation.validation_status",
        "quantlab_validation.validation_version",
        "quantlab_validation.exceptions",
    ]

    @pytest.mark.parametrize("module", _MODULES)
    def test_module_importable(self, module: str) -> None:
        mod = importlib.import_module(module)
        assert mod is not None
