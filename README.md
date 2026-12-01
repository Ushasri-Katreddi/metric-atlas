# Metric Atlas

Metric Atlas is a multi-tenant intelligence platform for discovering, validating, and reporting financial and operational data. PIQ-001 establishes its engineering foundation.

## Local setup on Windows

Use Python 3.12 and uv from the repository root. PowerShell commands below use the installed interpreter and keep the uv cache in the workspace.

```powershell
$env:UV_CACHE_DIR = Join-Path $PWD '.uv-cache'
uv sync --locked --python 3.12 --no-managed-python
uv run --locked uvicorn portfolio_iq.main:create_app --factory --host 127.0.0.1 --port 8000
```

The first line selects the workspace cache. `uv sync` installs the locked environment. Uvicorn calls the application factory and listens only on loopback. Press Ctrl+C to stop it. In a second terminal, use `Invoke-RestMethod http://127.0.0.1:8000/api/v1/health` to call the endpoint. It returns HTTP 200 with `{"status":"ok"}`. This is process liveness. OpenAPI documentation is available locally at `/docs`.

The app defaults to `INFO`. Set `PIQ_LOG_LEVEL` in the process environment or create a local `.env` from `.env.example`. Process environment wins. Accepted values are `DEBUG`, `INFO`, `WARNING`, `ERROR`, and `CRITICAL`. The application logger writes JSON to stdout in UTC. Uvicorn uses its own default server and access log formats.

## Quality checks

```powershell
uv run --locked pytest -q
uv run --locked ruff check .
uv run --locked ruff format --check .
```

These commands run the tests, lint the project, and check formatting respectively. Use `uv lock` when intentionally updating dependency resolution.

## Container and project docs

`docker build -t portfolio-iq:piq-001 .` builds the optional Linux image when an eligible engine is available. The API listens on port 8000 inside the container.

- [Architecture and technology decisions](docs/architecture.md)
- [Feature tracker](features.md)
- [Engineering rules](AGENTS.md)
