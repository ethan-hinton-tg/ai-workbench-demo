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

WORKDIR /app

# Install Python runtime dependencies.
# Listed explicitly so Docker layer cache is only busted when deps change.
RUN pip install --no-cache-dir \
    "fastapi>=0.111.0" \
    "uvicorn[standard]>=0.30.0" \
    "openai>=1.40.0" \
    "fastmcp>=2.0.0" \
    "sqlalchemy>=2.0.0" \
    "chromadb>=0.5.0" \
    "pydantic>=2.0.0" \
    "pydantic-settings>=2.0.0" \
    "python-dotenv>=1.0.0" \
    "faker>=25.0.0" \
    "tavily-python>=0.3.0" \
    "aiofiles>=23.0.0" \
    "langgraph>=1.2.2" \
    "langchain-openai>=1.2.2" \
    "langgraph-checkpoint-mongodb>=0.4.0" \
    "motor>=3.7.1"

# Copy backend application code
COPY backend/app ./app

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
