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
