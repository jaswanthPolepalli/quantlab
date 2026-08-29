# kernel.config — QuantLab Kernel Configuration Module

> **Milestone:** M004.1 · Epic: EPIC-001 Engineering Foundation  
> **Package:** `packages/kernel` · **Module:** `config`  
> **Status:** Production

---

## Purpose

`kernel.config` is the foundational configuration framework for every QuantLab service, package, and application. It provides:

- **Strongly-typed** configuration via Pydantic v2 frozen models
- **Layered environment loading** with explicit precedence rules
- **Validation** with human-readable error messages
- **Immutability** — loaded configuration cannot be mutated at runtime
- **Singleton semantics** — one configuration object per process, protected by a threading lock
- **Provenance metadata** — every loaded configuration carries a record of *how* and *when* it was assembled
- **Zero QuantLab business knowledge** — purely infrastructural

---

## Architecture

```
src/kernel/
└── config/
    ├── __init__.py      # Public API surface (load_config, reload_config, validate, export)
    ├── base.py          # KernelConfig – frozen Pydantic model
    ├── environment.py   # Environment enum (DEVELOPMENT, STAGING, PRODUCTION, TEST)
    ├── loader.py        # ConfigLoader – reads and merges all sources
    ├── validator.py     # ConfigValidator – validates raw values, injects metadata
    ├── metadata.py      # ConfigurationMetadata – immutable provenance record
    └── exceptions.py    # Typed exception hierarchy
```

### Data-flow

```
os.environ  ──┐
.env.local  ──┤  ConfigLoader.load()  →  raw dict
.env        ──┤                             │
defaults    ──┘                             ▼
                                   ConfigValidator.validate()
                                             │
                                             ▼
                                      KernelConfig (frozen)
                                      + ConfigurationMetadata
```

### Precedence (highest → lowest)

| Priority | Source |
|----------|--------|
| 1 | Environment variables (`os.environ`) |
| 2 | `.env.local` |
| 3 | `.env` |
| 4 | Hard-coded defaults |

---

## Public API

### `load_config()`

```python
from kernel.config import load_config

config = load_config()
```

Returns the singleton `KernelConfig`. On first call, reads all sources, validates, and caches. Subsequent calls return the cached instance.

**Optional parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `env_file` | `Path \| None` | `.env` (cwd) | Custom path to the `.env` file |
| `env_local_file` | `Path \| None` | `.env.local` (cwd) | Custom path to the `.env.local` file |
| `force_reload` | `bool` | `False` | Discard cache and reload (same as `reload_config`) |

---

### `reload_config()`

```python
from kernel.config import reload_config

config = reload_config()
```

Discards the cached instance and rebuilds from all sources. Use in tests or long-running processes that support dynamic reconfiguration (e.g., after `SIGHUP`).

---

### `validate(config)`

```python
from kernel.config import validate

validate(config)   # raises InvalidConfigurationException on failure
```

Runs semantic checks on an already-loaded `KernelConfig` (e.g., ensures `debug` is `False` in production).

---

### `KernelConfig` fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `version` | `str` | `"0.1.0"` | Application semver string |
| `environment` | `Environment` | `DEVELOPMENT` | Deployment environment |
| `app_name` | `str` | `"QuantLab"` | Human-readable application name |
| `debug` | `bool` | `False` | Enable debug mode |
| `timezone` | `str` | `"UTC"` | IANA timezone identifier |
| `log_level` | `str` | `"INFO"` | Python log level name |
| `metadata` | `ConfigurationMetadata \| None` | `None` | Provenance record (injected by loader) |

#### Helper methods

```python
config.to_dict()   # → dict[str, object]
config.export()    # alias for to_dict()
```

---

### Environment variables

| Variable | Maps to | Notes |
|----------|---------|-------|
| `KERNEL_VERSION` | `version` | |
| `KERNEL_ENVIRONMENT` | `environment` | |
| `KERNEL_APP_NAME` | `app_name` | |
| `KERNEL_DEBUG` | `debug` | `true`/`1`/`yes` → `True` |
| `KERNEL_TIMEZONE` | `timezone` | |
| `KERNEL_LOG_LEVEL` | `log_level` | |
| `QUANTLAB_ENVIRONMENT` | `environment` | Legacy alias |
| `QUANTLAB_DEBUG` | `debug` | Legacy alias |
| `QUANTLAB_LOG_LEVEL` | `log_level` | Legacy alias |

---

### `ConfigurationMetadata` fields

| Field | Type | Description |
|-------|------|-------------|
| `config_version` | `str` | Semver of the configuration schema |
| `loaded_at` | `datetime` | UTC timestamp of load |
| `sources` | `list[str]` | Sources consulted (low → high precedence) |
| `environment` | `Environment` | Resolved deployment environment |

---

### Exception hierarchy

```
ConfigurationException
├── MissingConfigurationException   # required key absent from all sources
└── InvalidConfigurationException   # value fails type or semantic validation
```

---

## Examples

### Basic usage

```python
from kernel.config import load_config

config = load_config()

print(config.environment)   # Environment.DEVELOPMENT
print(config.log_level)     # "INFO"
print(config.debug)         # False
print(config.app_name)      # "QuantLab"
```

### Environment override

```bash
KERNEL_ENVIRONMENT=production KERNEL_LOG_LEVEL=WARNING python main.py
```

```python
config = load_config()
assert config.environment.value == "production"
assert config.log_level == "WARNING"
```

### `.env` file

```dotenv
KERNEL_APP_NAME=MyService
KERNEL_LOG_LEVEL=DEBUG
KERNEL_TIMEZONE=America/New_York
```

### Reload in tests

```python
from kernel.config import reload_config

def test_something(monkeypatch):
    monkeypatch.setenv("KERNEL_LOG_LEVEL", "CRITICAL")
    config = reload_config()
    assert config.log_level == "CRITICAL"
```

### Export to dictionary

```python
config = load_config()
data = config.export()
# {
#   "version": "0.1.0",
#   "environment": "development",
#   "app_name": "QuantLab",
#   "debug": False,
#   "timezone": "UTC",
#   "log_level": "INFO",
#   "metadata": { "config_version": "1.0.0", "loaded_at": "...", ... }
# }
```

### Handling validation errors

```python
from kernel.config import ConfigurationException, load_config

try:
    config = load_config()
except ConfigurationException as exc:
    print(f"Configuration failed: {exc}")
```

---

## Best Practices

1. **Call `load_config()` once at startup** — subsequent calls are free (singleton).
2. **Never mutate the returned object** — it is frozen; attempts raise `TypeError`.
3. **Use `reload_config()` in tests** — always pair with the `reset_singleton` fixture to prevent cross-test contamination.
4. **Store secrets outside `.env`** — use `.env.local` (never committed) or a secrets manager.
5. **Validate after load in production** — call `validate(config)` immediately after `load_config()` to catch semantic issues (e.g., `debug=True` in production) early.
6. **Do not import `_instance` directly** — use the public `load_config()` / `reload_config()` API.

---

## Future Extensions

The following capabilities are intentionally deferred to future milestones:

- **Secret manager integration** — AWS Secrets Manager, HashiCorp Vault
- **Schema versioning and migration** — config schema evolution across releases
- **Dynamic reconfiguration** — hot-reload triggered by file-system watch or signal
- **Hierarchical configuration** — layered config for multi-tenant deployments
- **Config diff / audit trail** — tracking changes across reloads
- **Remote config source** — Consul, etcd, or a custom config service

---

## Development

### Install

```bash
cd packages/kernel
pip install -e ".[dev]"
```

### Run tests

```bash
pytest
```

### Lint

```bash
ruff check src tests
```

### Format

```bash
black src tests
```

### Type-check

```bash
mypy src
```
