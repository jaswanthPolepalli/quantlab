"""Application entrypoint."""

from __future__ import annotations

import uvicorn

from quantlab_api.app import create_app
from quantlab_api.core.config import get_settings

# Singleton application instance
app = create_app()


def run() -> None:
    """Run the development server via script entrypoint."""
    settings = get_settings()
    uvicorn.run(
        "quantlab_api.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.reload or settings.is_development,
        workers=1 if (settings.reload or settings.is_development) else settings.workers,
        log_level=settings.log_level.value,
    )


if __name__ == "__main__":
    run()
