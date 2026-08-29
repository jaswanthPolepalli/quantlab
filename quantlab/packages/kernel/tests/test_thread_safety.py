"""
Tests for singleton thread-safety.
"""

from __future__ import annotations

import threading
from pathlib import Path

from kernel.config import load_config


class TestThreadSafety:
    def test_concurrent_loads_return_same_instance(
        self,
        clean_env: None,
        tmp_path: Path,
    ) -> None:
        results: list[object] = []
        barrier = threading.Barrier(10)

        def worker() -> None:
            barrier.wait()  # all threads start simultaneously
            cfg = load_config(
                env_file=tmp_path / ".env",
                env_local_file=tmp_path / ".env.local",
            )
            results.append(cfg)

        threads = [threading.Thread(target=worker) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert len(results) == 10
        # All references must point to the exact same object.
        first = results[0]
        for r in results[1:]:
            assert r is first

    def test_concurrent_reloads_do_not_raise(
        self,
        clean_env: None,
        tmp_path: Path,
    ) -> None:
        from kernel.config import reload_config

        errors: list[Exception] = []

        def reloader() -> None:
            try:
                reload_config(
                    env_file=tmp_path / ".env",
                    env_local_file=tmp_path / ".env.local",
                )
            except Exception as exc:
                errors.append(exc)

        threads = [threading.Thread(target=reloader) for _ in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert errors == [], f"Errors during concurrent reload: {errors}"
