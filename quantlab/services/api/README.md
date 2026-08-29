# QuantLab API Service

FastAPI backend for the QuantLab platform.

## Stack

| Component | Technology |
|-----------|-----------|
| Framework | FastAPI 0.115+ |
| Runtime   | Python 3.13+ |
| Server    | Uvicorn |
| Validation | Pydantic v2 |
| Data      | DuckDB + Polars |
| Testing   | Pytest + httpx |
| Linting   | Ruff + MyPy |
| Formatting | Black |

## Getting Started

```bash
# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -e ".[dev]"

# Start development server
python -m quantlab_api.main
# → http://localhost:8000
# → http://localhost:8000/docs (Swagger UI)
```

## Commands

```bash
# Run tests
pytest

# Run tests with coverage
pytest --cov=src --cov-report=html

# Lint
ruff check src tests

# Format
black src tests

# Type check
mypy src
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/v1/health` | Liveness probe |
| GET | `/api/v1/health/ready` | Readiness probe |
| GET | `/api/v1/health/ping` | Ping |

## Environment Variables

All variables are prefixed with `QUANTLAB_`.

| Variable | Default | Description |
|----------|---------|-------------|
| `QUANTLAB_ENVIRONMENT` | `development` | Runtime environment |
| `QUANTLAB_HOST` | `0.0.0.0` | Bind address |
| `QUANTLAB_PORT` | `8000` | Bind port |
| `QUANTLAB_LOG_LEVEL` | `info` | Log level |
| `QUANTLAB_CORS_ORIGINS` | `http://localhost:3000` | Allowed CORS origins |

> M003 scope: No trading logic, market data, or auth implemented.
