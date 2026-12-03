# Metric Atlas API walkthrough

## Start with the mental model

Uvicorn is the front door. It receives an HTTP request and hands it to FastAPI. FastAPI is the receptionist. It reads the request method and address, calls the matching Python function, and sends its result back.

~~~mermaid
flowchart LR
    C["Browser or HTTP client"] --> U["Uvicorn"]
    U --> A["FastAPI router"]
    A --> H["health()"]
    H --> R["HTTP 200 with JSON"]
~~~

## What the code does

- [main.py](../src/portfolio_iq/main.py) defines `create_app()`. A factory is a function that builds and returns an object. This one validates settings, configures logging, creates the FastAPI object, and mounts the router under `/api/v1`. Swagger displays **PortfolioIQ** because that is the current title in the code. **Metric Atlas** is the repository and project name.
- [settings.py](../src/portfolio_iq/settings.py) uses Pydantic Settings to read `PIQ_LOG_LEVEL`. The process environment takes precedence over an optional local `.env`. The default is `INFO`. The `Literal` type lists the accepted values, and an invalid value causes startup validation to fail.
- [logging_config.py](../src/portfolio_iq/logging_config.py) gives application log entries named fields for UTC timestamp, severity, logger, and message. A stream handler writes each JSON entry to stdout. Uvicorn manages its own server and access logs.
- [api/health.py](../src/portfolio_iq/api/health.py) registers a GET handler with the `@router.get("/health")` decorator. A decorator here tells FastAPI which URL and method should invoke the function. The prefix from `main.py` makes the full path `/api/v1/health`. FastAPI turns the returned Python dictionary into JSON and sends HTTP `200`. This is a **liveness** check. It tells us the API can respond.
- [pyproject.toml](../pyproject.toml) declares the package, dependencies, and test and lint settings. [uv.lock](../uv.lock) records resolved versions. The local `.venv` holds Python tools and packages. It is separate from `.env`, which holds configuration values.
- The [tests](../tests/) check the route, settings precedence and validation, and JSON logging. The route test uses HTTPX to send a request directly to the app in process. A live smoke test also exercises the real network connection.
- The [Dockerfile](../Dockerfile) builds a Linux image containing a separate virtual environment and the locked runtime dependencies. The container starts the same application factory under a non-root user.

## Run directly on Windows

From the repository root in PowerShell:

~~~powershell
$env:UV_CACHE_DIR = Join-Path $PWD '.uv-cache'
uv run --locked uvicorn portfolio_iq.main:create_app --factory --host 127.0.0.1 --port 8000
~~~

The first line keeps the uv cache inside the repo. `uv run --locked` uses the project environment and requires the committed lockfile to match the manifest. No manual activation is needed. `--factory` calls `create_app()`. The host and port bind the server to your computer's loopback interface on port 8000.

After **Application startup complete**, open [Swagger](http://127.0.0.1:8000/docs) or the [health endpoint](http://127.0.0.1:8000/api/v1/health).

## Run in Docker

With Docker Desktop running, open another PowerShell terminal. If the image is missing or you changed the source after building it, build it from the repository root first.

~~~powershell
docker build -t metric-atlas:piq-001 .
~~~

The command builds from the current directory and tags the local image `metric-atlas:piq-001`. Then start the image:

~~~powershell
docker run --rm -p 127.0.0.1:8001:8000 metric-atlas:piq-001
~~~

The mapping forwards Windows port 8001 to container port 8000. Using different host ports lets you run the Windows and Docker versions simultaneously. `--rm` removes the container after exit. See the [Docker guide](docker-guide.md) for the image build, isolation, and troubleshooting.

Uvicorn reports `http://0.0.0.0:8000` because it is listening on port 8000 inside the container. In `-p 127.0.0.1:8001:8000`, `8001` is the Windows port you open in your browser, and `8000` is the container port Docker forwards to. The startup log confirms the server started. A request to the published health URL verifies that the forwarding and endpoint work.

Open [Docker Swagger](http://127.0.0.1:8001/docs) or the [Docker health endpoint](http://127.0.0.1:8001/api/v1/health). Docker Hub sign-in is unnecessary for the local image.

## Verify and revise

In either Swagger UI, select **GET /api/v1/health**, then **Try it out → Execute**. The **Server response** should show HTTP 200 and `{"status":"ok"}`. The **Responses** section above or below it describes the expected contract. A direct browser visit shows the body, and PowerShell can show both the live status code and body:

~~~powershell
$response = Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:8001/api/v1/health'
$response.StatusCode
$response.Content
~~~

This command checks Docker on host port 8001. Change the URL to port 8000 to check the direct Windows server. We previously verified the response on both ports and confirmed Docker owned the 8001 mapping. Press **Ctrl+C** in each server terminal when finished.

For the implementation history, test evidence, and interview questions, see the [PIQ-001 engineering journal](../features/2026-11-30_feature.md).
