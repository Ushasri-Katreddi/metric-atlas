# Docker for Metric Atlas · from first image to live API

## 1. Explain it like I'm five

Imagine you want your friend to make the same sandwich you made.

- **Dockerfile** is the recipe. It says which ingredients to use and in what order.
- **Image** is the packed lunchbox. It already contains the sandwich and everything needed to serve it.
- **Container** is an opened lunchbox that someone is using. You can open two copies from the same packed template. Each copy can be used separately.
- **Docker Engine** is the kitchen equipment that builds the lunchbox and opens it when asked.
- **Registry** is a shelf on the internet where people store and retrieve images. Docker Hub and GitHub Container Registry are examples. Our finished image stayed on this computer.

For Metric Atlas, the image contains Linux-side Python, the API package, and the required libraries. A running container starts Uvicorn, which serves the API. Building the image prepares the package. Running a container starts the server.

## 2. The mental model

Think about three separate places:

| Place | What lives there | What changes it |
|---|---|---|
| Repository | Source, Dockerfile, package manifest, and lockfile | Editing files and making Git commits |
| Local Docker image store | Built, read-only image layers and metadata | Building, pulling, or tagging images |
| Running container | A process and a writable layer attached to its image | Starting the container and running the app |

Editing Python on Windows does not update an image already built. Rebuild the image and recreate the container to use the new code. Stopping a container leaves the image available. A Git push publishes repository history. An image push is a separate operation that publishes image layers to a registry.

Docker Desktop provides the Windows interface and manages the Linux backend. The **Docker CLI** is the command you type. It asks the engine to perform the work. This project used the `desktop-linux` context, which tells the CLI which engine to contact. The Linux containers in this setup use the kernel provided by Docker Desktop's Linux backend. [Docker container overview](https://docs.docker.com/learn/content/what-is-a-container/)

~~~mermaid
flowchart LR
    P["PowerShell docker CLI"] --> E["Docker Desktop Linux engine"]
    D["Dockerfile and filtered workspace"] --> B["BuildKit builder"]
    E --> B
    R["Registries supply base images"] --> B
    B --> I["Local image metric-atlas:piq-001"]
    E --> C["Running Linux container"]
    I --> C
~~~

## 3. How we built the Metric Atlas image

From the repository root, we ran:

~~~powershell
docker build -t metric-atlas:piq-001 .
~~~

| Part | Purpose |
|---|---|
| `docker build` | Ask Docker's builder to produce an image. |
| `-t` | Assign the resulting image a name and tag. |
| `metric-atlas:piq-001` | A local image name and a label for this PBI. A tag can be reassigned by a later build. |
| `.` | Use the current directory as the build context, the set of files available to the build. |

The builder read [Dockerfile](../Dockerfile), applied [.dockerignore](../.dockerignore), pulled the needed base image layers, installed the locked runtime environment, and saved the resulting image locally. The allowlist admits the Dockerfile, manifest, lockfile, README, and Python source. It excludes local dotenv files and caches. A developer's Windows `.venv` never becomes the image's Python environment. The build creates a new Linux `.venv` inside `/app`.

### Read the actual Dockerfile

~~~dockerfile
FROM ghcr.io/astral-sh/uv:0.12.5 AS uv
FROM python:3.12-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1 \
    UV_PYTHON_DOWNLOADS=never

COPY --from=uv /uv /usr/local/bin/uv
COPY pyproject.toml uv.lock README.md ./
COPY src ./src
RUN uv sync --locked --no-dev --no-editable --no-cache \
    && useradd --no-create-home --uid 10001 portfolioiq

USER 10001
EXPOSE 8000
CMD ["/app/.venv/bin/uvicorn", "portfolio_iq.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]
~~~

| Instruction | What happens and why |
|---|---|
| First `FROM … AS uv` | Names a source stage containing the uv executable. |
| Second `FROM` | Starts the final stage from a slim Linux Python 3.12 image. Only the uv binary is copied from the first stage. |
| `WORKDIR /app` | Sets the working directory for later build commands and the running app. Relative copy destinations resolve here. |
| `ENV` | Makes Python output unbuffered for immediate logs and directs uv to use the Python already provided by the base image. |
| `COPY` | Brings in the uv binary, the project files, and the source. The README is an input available in the build, while the manifest and lock define dependency resolution. |
| `RUN uv sync …` | Runs during image construction. `--locked` rejects a stale lock, `--no-dev` excludes local quality tools, `--no-editable` installs a regular package copy, and `--no-cache` avoids retaining uv's cache. |
| `&& useradd …` | The shell runs user creation only after the sync succeeds. `--no-create-home` skips a home directory and `--uid 10001` selects the numeric identity. |
| `USER 10001` | Configures the process to run with that non-root identity. |
| `EXPOSE 8000` | Documents the listening port. Host access is established when the container is run with a port mapping. |
| `CMD` | Sets the default startup command. Its JSON array starts Uvicorn directly. The import target identifies the app factory, `--factory` calls it, and `--host 0.0.0.0` listens on the container's IPv4 interfaces. |

### What Docker stores internally

BuildKit is the build system that executes image build instructions. Filesystem changes from instructions such as `COPY` and `RUN` become reusable layers. Image metadata stores details like the startup command and configured user. If inputs for a build step still match, the builder can reuse cached work. In this Dockerfile, source is copied before dependency sync, so a source edit can invalidate the sync step even when the lock stays the same. The lockfile pins the application resolution, while the `python:3.12-slim` tag can resolve to a newer base image in a future build. [Dockerfile reference](https://docs.docker.com/reference/dockerfile/)

## 4. What happens when we run the image

This is the reproduction command for the working host port in your demo:

~~~powershell
docker run --rm -p 127.0.0.1:8001:8000 metric-atlas:piq-001
~~~

- `docker run` creates a container from the local image and starts its default command.
- `--rm` removes the container after it exits. The image stays in the local store.
- `-p 127.0.0.1:8001:8000` accepts connections on Windows loopback port `8001` and forwards them to container port `8000`.
- `metric-atlas:piq-001` identifies the image for the container. Leave the foreground command running while testing. Press **Ctrl+C** when finished.

The engine sets up a filesystem view from the image's read-only layers plus a container-specific writable layer. Linux **namespaces** isolate views of resources such as processes and networks. **Control groups** account for and can limit resources such as CPU and memory. A container shares the Linux kernel, while a full virtual machine boots its own kernel. On Windows, the Linux backend provides the kernel these Linux containers use.

Uvicorn starts as the container's primary process. It imports and calls `create_app`, which validates settings, configures logging, and mounts the health router. When the primary process exits, Docker stops the container. Application output is available through Docker's logs.

~~~mermaid
sequenceDiagram
    participant C as Client on Windows
    participant H as Docker host port 8001
    participant U as Uvicorn in container port 8000
    participant A as FastAPI health route
    C->>H: GET /api/v1/health
    H->>U: Forward the connection
    U->>A: Dispatch GET request
    A-->>U: Status dictionary becomes JSON
    U-->>C: HTTP 200 and health JSON through the port mapping
~~~

### Why both ports answered

Docker confirmed `127.0.0.1:8001->8000/tcp` for the Metric Atlas container. A separate server on the computer also answered on host port `8000`. Its process identity was not verified. Both could return the same JSON because each server has its own listening port on the host. Attempting to publish another listener on occupied host port `8000` produced the port allocation error. [Docker port publishing](https://docs.docker.com/engine/network/port-publishing/)

## 5. Reproduce and inspect the smoke test

In a second PowerShell terminal:

~~~powershell
docker image ls metric-atlas:piq-001
docker ps --filter ancestor=metric-atlas:piq-001 --format '{{.Image}} {{.Ports}}'
$response = Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:8001/api/v1/health'
$response.StatusCode
$response.Content
~~~

The image command lists the locally saved artifact. The container listing filters for running instances of that image and shows the host mapping. The web request shows the live status code and body. Open [Swagger UI](http://127.0.0.1:8001/docs) while the container is up. In Swagger, choose **Try it out → Execute** and read **Server response**. The `200` in the static **Responses** section is the documented expectation.

### What actually happened

- Docker Desktop initially timed out while starting. A retry reached Linux engine `29.9.2`.
- The build installed **17 runtime packages** with Linux Python **3.12.16** and produced image ID beginning `762cbac80387` with configured user `10001`.
- The automated smoke test used `docker run -d --rm -p 127.0.0.1::8000 metric-atlas:piq-001`. `-d` ran it in the background and the empty host port let Docker choose `55208`. The probe returned **HTTP 200** with `{"status":"ok"}`. We collected logs, stopped that temporary container, and verified its removal.
- In the later manual run, Docker confirmed host port `8001` forwarded to container port `8000`. Live requests to both host ports returned **HTTP 200**. Port `8001` verified this container.
- No image was pushed to a registry. The [engineering journal](../features/2026-11-30_feature.md#docker-verification-follow-up--2026-12-01) records the dated evidence.

## 6. What changes as the system grows

- **Persistence.** The container's writable layer disappears when a temporary container is removed. A Docker volume can keep data independently of the container. A bind mount exposes a specific host path to it. The health endpoint needs neither.
- **Multi-service operation.** Compose can declare the app and future dependencies together, including their ports, volumes, and private networking. PIQ-001 has one service and uses plain Docker commands.
- **Configuration and secrets.** Keep secrets out of the build context and image layers. Supply settings at runtime. Binding the host side to `127.0.0.1` limits this published port to local access.
- **Deployment.** A registry can distribute a reviewed image to other hosts. An image digest identifies specific content, while a tag is movable. Confirm platform compatibility and build verification before releasing an image.
- **Health.** The current check proves process liveness and the HTTP path through Docker. Future dependency readiness, resource limits, load, and deployment behavior have separate verification needs.
