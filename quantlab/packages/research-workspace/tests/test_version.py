"""
tests/test_version.py
=======================
Tests for the quantlab_research.version module.
"""

from __future__ import annotations

from quantlab_research.version import __version__, __version_info__


def test_version_is_string():
    assert isinstance(__version__, str)


def test_version_format():
    parts = __version__.split(".")
    assert len(parts) == 3
    assert all(p.isdigit() for p in parts)


def test_version_info_is_tuple():
    assert isinstance(__version_info__, tuple)
    assert len(__version_info__) == 3


def test_version_info_matches_version():
    major, minor, patch = __version_info__
    assert f"{major}.{minor}.{patch}" == __version__
