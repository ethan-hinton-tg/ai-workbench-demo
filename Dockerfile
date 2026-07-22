# ── Stage 1: Build frontend ───────────────────────────────────────────────────
FROM node:20-slim AS frontend-builder

WORKDIR /build
COPY frontend/package.json frontend/package-lock.json* ./
RUN npm ci
COPY frontend/ ./
RUN npm run build


# ── Stage 2: Production image ─────────────────────────────────────────────────
FROM python:3.11-slim

# Install nginx and supervisord
RUN apt-get update && apt-get install -y --no-install-recommends \
        nginx \
        supervisor \
    && rm -rf /var/lib/apt/lists/*

# Pull the uv binary from its official distroless image (no pip bootstrap needed).
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /usr/local/bin/

WORKDIR /app
ENV UV_PROJECT_ENVIRONMENT=/app/.venv \
    PATH="/app/.venv/bin:$PATH"

# Install dependencies first (from the lockfile only) so this layer is cached
# and only rebuilt when pyproject.toml/uv.lock change, not on app code edits.
COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --frozen --no-install-project --no-dev

# Copy backend application code, then sync the project itself into the venv.
COPY backend/app ./app
RUN uv sync --frozen --no-dev

# Bake in pre-seeded data: SQLite sales DB + ChromaDB vector index.
# These are read-only at runtime; the app will use them as-is.
COPY backend/data ./data

# Serve the built frontend via nginx
COPY --from=frontend-builder /build/dist /usr/share/nginx/html

# nginx configuration (replaces default site)
RUN rm -f /etc/nginx/sites-enabled/default
COPY deploy/nginx.conf /etc/nginx/conf.d/app.conf

# supervisord configuration
COPY deploy/supervisord.conf /etc/supervisor/conf.d/supervisord.conf

# Container Apps will route external traffic to this port
EXPOSE 8080

CMD ["/usr/bin/supervisord", "-n", "-c", "/etc/supervisor/conf.d/supervisord.conf"]
