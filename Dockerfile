# syntax=docker/dockerfile:1

FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim

# uv configuration: compile bytecode and copy packages into the venv
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PATH="/app/.venv/bin:$PATH"

WORKDIR /app

# Install dependencies first (cached layer) using only the lockfile + manifest
COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-install-project --no-dev

# Copy the application source
COPY . .

# Install the project itself
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev

EXPOSE 8000

# Serve the ADK web UI, binding to all interfaces so the container is reachable.
# --reload_agents enables hot reload of agent code changes mounted into /app.
CMD ["adk", "web", "--host", "0.0.0.0", "--port", "8000", "--reload_agents", "."]
