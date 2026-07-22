# ── Backend-only image ────────────────────────────────────────────────────────
# Builds and runs just the FastAPI backend (no frontend, no nginx/supervisord).
FROM python:3.11-slim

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
# These are generated locally beforehand (see README) via:
#   uv run python -m app.db.seed
#   uv run python -m app.vector.seed_documents
# and are read-only at runtime; the app uses them as-is.
#
# NOTE: seeding is intentionally NOT run as a `RUN` step in this build stage.
# `app.vector.seed_documents` calls out to the Databricks embeddings endpoint,
# which would require real DATABRICKS_HOST/DATABRICKS_TOKEN secrets and network
# egress to be available at image-build time. Baking secrets/network calls
# into a build layer is best avoided (they can leak into layer history/build
# cache, and it makes the build non-reproducible/offline-incapable). Keeping
# seeding as a separate, explicit step run against real credentials — with only
# the resulting data copied in — keeps secrets out of the image entirely.
COPY backend/data ./data

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
