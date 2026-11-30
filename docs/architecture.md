# PortfolioIQ architecture

## PIQ-001 runtime

```mermaid
flowchart LR
    Client --> Uvicorn --> FastAPI --> Health["GET /api/v1/health"]
    Environment --> Settings --> FastAPI
    Dotenv["Optional .env"] --> Settings
    FastAPI --> Stdout["JSON application logs"]
```

Uvicorn serves the ASGI application factory. The factory validates its settings, configures logging, and attaches the health router under /api/v1. The endpoint is a process liveness probe with a stable response and no external dependencies. Readiness checks can be designed when the application has dependencies.

Community development uses one local Windows process and a workspace virtual environment. The optional OCI image runs the same app on Linux under an unprivileged user. Start with one worker, then measure latency, throughput, and memory before increasing workers or replicas.

## Enterprise reference

A future Azure Container Apps deployment can run the same image with managed ingress and horizontal scaling. Azure Container Registry can store images, Key Vault can supply secrets through runtime configuration, and Azure Monitor can collect logs. These services are reference options with deployment and operational costs. The reference provisions no Azure resources.

When business logic is introduced, keep it independent of HTTP, cloud services, and persistence adapters. Add tenant identity and authorization before accepting tenant data, and enforce isolation at each storage and query boundary. Introduce worker, web, pipeline, and deployment directories alongside real components.

## Design decisions

- **Git and a monorepo.** Snapshot-based version control keeps API, documentation, and future clients reviewable together. Separate repositories offer independent access and release boundaries at the cost of cross-repo coordination. Azure Repos or GitHub Enterprise can supply organization-level controls.
- **Python and uv.** uv resolves transitive constraints into a lockfile and syncs an isolated environment. pip-tools and Poetry are free alternatives. uv is installed and supports both native and container workflows. The lockfile is specific to uv. Enterprise can retain uv with an approved package feed such as Azure Artifacts. Review dependency changes and keep package-index credentials out of source.
- **FastAPI and Uvicorn.** FastAPI combines routing, type-based validation, and OpenAPI. Uvicorn translates HTTP to ASGI calls. Flask and Django REST Framework have different integration and convention trade-offs. Hypercorn is an alternative ASGI server. The selected OSS stack can run locally or in Azure Container Apps. Async I/O helps concurrent requests, while CPU-intensive work needs a separate execution strategy. Configure ingress and API documentation exposure before public deployment.
- **Settings and logs.** Pydantic Settings validates values from process environment and local dotenv once at app creation. Manual environment parsing or Dynaconf are local alternatives. Standard logging uses a formatter to serialize records as JSON. structlog is an alternative if richer context propagation is needed. Keep credentials and request payloads out of logs. Azure Key Vault and Azure Monitor cover secret delivery and log aggregation in the enterprise reference.
- **pytest, HTTPX, and Ruff.** pytest discovers tests and provides fixtures. HTTPX's ASGI transport sends requests directly to the application in process. unittest is built in but offers a different fixture model. Ruff parses Python for linting and formatting and replaces several tools where its rule set suffices. Black, Flake8, and isort are free alternatives. Keep local checks fast and run the same commands in future CI. Restrict future CI tokens and avoid loading secrets in unit tests.
- **OCI image.** The Dockerfile packages locked runtime dependencies and runs an unprivileged API process. Docker Engine and Podman on Linux are OSS options. Docker Desktop use depends on license eligibility. Compose becomes useful when there are several services. Each replica has its own memory footprint. Keep the build context limited and review base-image updates.
