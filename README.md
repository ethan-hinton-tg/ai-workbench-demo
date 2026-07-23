# AI Workbench Demo

A chat-first AI workbench that connects an LLM (Databricks Foundation Models) to three data sources via MCP servers: a SQL sales database, a vector sentiment index, and live web search via Tavily.

## Architecture

```
frontend/   React + Vite + Tailwind (port 5173)
backend/    FastAPI + uvicorn (port 8000)
  ├── MCP server: SQL  (SQLAlchemy → MongoDB)
  ├── MCP server: Vector (ChromaDB + Databricks embeddings)
  └── MCP server: Web search (Tavily Python SDK)
```

The LLM orchestrates tool calls across MCP servers in a streaming agentic loop.

---

## Prerequisites (Windows)

Install the following before you start. All commands below assume **PowerShell**.

1. **[Git for Windows](https://git-scm.com/download/win)** — used to clone the repository.
2. **[Visual Studio Code](https://code.visualstudio.com/)** — the workspace file in this repo (`ai-workbench.code-workspace`) provides pre-configured build/run tasks used throughout this guide.
3. **[Docker Desktop](https://www.docker.com/products/docker-desktop/)** — required to run the backend + MongoDB. During installation, make sure the **WSL 2 backend** is enabled (the installer will prompt you). After installing, **start Docker Desktop and wait until it says "Docker Desktop is running"** before using any Docker commands.
4. **[Node.js 18+ (LTS)](https://nodejs.org/)** — includes `npm`, used to run the frontend. Verify with:
   ```powershell
   node -v
   npm -v
   ```
5. **Databricks workspace** with Foundation Model API access (for `DATABRICKS_HOST` / `DATABRICKS_TOKEN`).
6. **Tavily API key** — create a free account at https://tavily.com to get `TAVILY_API_KEY`.
7. **[Python 3.11+](https://www.python.org/downloads/)** with **[uv](https://docs.astral.sh/uv/getting-started/installation/)** — required for the **one-time** data seeding step below (`pip install uv`). The backend itself runs inside Docker; uv/Python are only used to generate `backend/data` before the first build.

---

## Quick Start (Windows)

### 1. Clone the repository
```powershell
git clone <repo-url>
cd ai-workbench-demo
```

### 2. Open the workspace in VS Code
```powershell
code ai-workbench.code-workspace
```
Opening the `.code-workspace` file (rather than just the folder) enables the pre-configured tasks used in steps 4–6 below, plus sensible file-explorer excludes for `.venv`/`data`.

### 3. Set up environment variables
```powershell
Copy-Item .env.example backend\.env
```
Edit `backend\.env` and fill in your credentials:
```
DATABRICKS_HOST=https://adb-123456.azuredatabricks.net
DATABRICKS_TOKEN=dapi1234567890abcdef
TAVILY_API_KEY=tvly-1234567890abcdef
```

### 4. Seed the backend data (one-time only)
`backend/data` (the SQLite sales DB + Chroma vector store) is **not checked into git** and must exist before the backend image is built. In VS Code run the task:

`Terminal` → `Run Task...` → **Seed backend data**

This runs `uv sync` followed by the two seed scripts, using the `DATABRICKS_HOST`/`DATABRICKS_TOKEN` from `backend/.env` to generate embeddings for the vector store. It only needs to be run **once** — re-run it later only if you want to regenerate the demo data (see [Data Seeding](#data-seeding)).

Equivalently, from a terminal:
```powershell
cd backend
uv sync
uv run python -m app.db.seed
uv run python -m app.vector.seed_documents
```

### 5. Start the backend (Docker)
Make sure **Docker Desktop is running**, then in VS Code run the task:

`Terminal` → `Run Task...` → **Run backend**

This task will:
1. Start MongoDB via `docker compose up -d mongodb`
2. Build the backend image from `backend/Dockerfile`
3. Run the backend container, exposing the API on **http://localhost:8000**

Equivalently, from a terminal in the repo root:
```powershell
docker compose up -d mongodb
docker build -f backend/Dockerfile -t ai-workbench-backend .
docker run --name ai_workbench_backend --network ai-workbench-demo_default `
  --env-file backend/.env -e MONGODB_URL=mongodb://mongodb:27017 `
  -p 8000:8000 ai-workbench-backend
```

### 6. Start the frontend (npm)
In VS Code run the task:

`Terminal` → `Run Task...` → **Run frontend**

This installs frontend dependencies (`npm install`) and then runs `npm run dev -- --open=false`, serving the app on **http://localhost:5173**.

Equivalently, from a terminal:
```powershell
cd frontend
npm install
npm run dev
```

### 7. Access the app
Open **http://localhost:5173** in your browser.

### 8. Stop everything
When you're done, run the **Stop backend and MongoDB** task (or `docker rm -f ai_workbench_backend; docker compose down` from the repo root). Stop the frontend by pressing `Ctrl+C` in its terminal, or by ending the "Run frontend" task from the Terminal panel.

---

## VS Code Workspace & Tasks

This repo includes [ai-workbench.code-workspace](ai-workbench.code-workspace), which defines five tasks (visible via `Terminal` → `Run Task...`):

| Task | Purpose |
|------|---------|
| **Build frontend** | Runs `npm install` in `frontend/` |
| **Run frontend** | Depends on **Build frontend**, then runs `npm run dev -- --open=false` (background task) on port 5173 |
| **Seed backend data** | **One-time setup step.** Runs `uv sync` plus the SQL and vector store seed scripts to generate `backend/data` (not in git). Must be run before the first **Run backend** build |
| **Run backend** | Starts MongoDB via Docker Compose, builds the backend Docker image (baking in `backend/data`), and runs it on port 8000 (background task) |
| **Stop backend and MongoDB** | Removes the backend container and stops the `docker compose` services |

Background tasks keep running in a dedicated terminal panel; use the trash/stop icon in the Terminal panel (or the **Stop backend and MongoDB** task) to tear them down.

---

## Project Structure

```
backend/
  ├── app/
  │   ├── api/                    # FastAPI routes
  │   │   ├── chat.py            # Chat endpoint (orchestrates MCP calls)
  │   │   ├── history.py         # Chat history management
  │   │   ├── research.py        # Research/report generation
  │   │   └── slides.py          # Slide deck generation (PowerPoint)
  │   ├── db/
  │   │   ├── database.py        # MongoDB connection
  │   │   ├── models.py          # Data models (Customer, Order, Product)
  │   │   └── seed.py            # Generate 5 years of sales data
  │   ├── mcp_servers/           # MCP tool implementations
  │   │   ├── sql_server.py      # Sales data queries
  │   │   ├── vector_server.py   # Document search & indexing
  │   │   └── web_search_server.py  # Tavily web search
  │   ├── services/
  │   │   ├── agent.py           # Agentic loop (LLM + MCP orchestration)
  │   │   ├── mcp_orchestrator.py # MCP tool registry
  │   │   └── databricks_client.py # LLM API wrapper
  │   ├── vector/
  │   │   ├── store.py           # ChromaDB wrapper
  │   │   └── seed_documents.py  # Load ~50 company documents
  │   ├── config.py              # Configuration & environment
  │   └── main.py                # FastAPI app setup
  ├── data/
  │   ├── chroma/                # ChromaDB vector store
  │   └── sales.db               # (auto-created by seed script)
  └── pyproject.toml             # uv dependencies

frontend/
  ├── src/
  │   ├── components/
  │   │   ├── Header.tsx         # App header & logo
  │   │   ├── MessageList.tsx    # Chat message display
  │   │   ├── InputArea.tsx      # User input & send button
  │   │   ├── ToolCallCard.tsx   # MCP tool call visualization
  │   │   └── research/          # Research & slide views
  │   ├── hooks/
  │   │   ├── useChat.ts         # Chat state & streaming
  │   │   └── useHistory.ts      # Chat history management
  │   ├── lib/
  │   │   └── buildPptx.ts       # PowerPoint generation
  │   ├── types/
  │   │   └── index.ts           # TypeScript interfaces
  │   ├── App.tsx                # Main app component
  │   └── main.tsx               # React entry point
  ├── package.json               # npm dependencies
  ├── vite.config.ts             # Vite configuration
  └── tailwind.config.js         # Tailwind CSS setup

docker-compose.yml              # MongoDB container
```

---

## Data Seeding

`backend/data/` (the SQLite sales DB + Chroma vector store) is **required for the app to work** but is **not checked into git** (it's excluded via `.gitignore`). The backend Docker image bakes in whatever exists in `backend/data/` at build time (`COPY backend/data ./data` in `backend/Dockerfile`), so this data must be generated locally **once**, before the first `Run backend` build.

The **Seed backend data** VS Code task (see above) does this for you. It requires Python 3.11+ and [uv](https://docs.astral.sh/uv/getting-started/installation/) installed locally (`pip install uv`), plus valid `DATABRICKS_HOST`/`DATABRICKS_TOKEN` in `backend/.env` (used to generate embeddings for the vector store).

You only need to re-run seeding if you want to regenerate/reset the demo data — in that case, rebuild the backend image afterwards (re-run the **Run backend** task) so the container picks up the refreshed data.

### SQL Database Seeding
```powershell
cd backend
uv sync
uv run python -m app.db.seed          # Seed with default data
uv run python -m app.db.seed --reset  # Drop and re-seed
```

**Generated data:**
- 10 regions (UK, US, France, Germany, Australia)
- 45 retailers (Tesco, Walmart, Carrefour, etc.)
- 30 products across 6 categories (snacks, confectionery, beverages, personal care, household, baby/pet)
- 5 years of order history (2020–2025) with:
  - Realistic seasonality
  - ~8% annual revenue growth
  - Retailer-specific preferences

### Vector Store Seeding
```powershell
cd backend
uv run python -m app.vector.seed_documents          # Seed with default documents
uv run python -m app.vector.seed_documents --reset  # Wipe and re-seed
```

**Generated documents (~50 total):**
- Company overview, history, mission & values
- Executive team profiles
- Strategic roadmaps (2025–2028)
- Sustainability reports
- Product category guides
- Regional market analyses

---

## Environment Variables

Create `backend/.env` from the example:

```powershell
Copy-Item .env.example backend\.env
```

### Required Variables

These must be set for the app to function:

| Variable | Description | How to Get |
|----------|-------------|----------|
| `DATABRICKS_HOST` | Databricks workspace URL | Found in your Databricks workspace settings, format: `https://adb-xxxxx.azuredatabricks.net` |
| `DATABRICKS_TOKEN` | Personal access token from Databricks | Generate in Databricks → User Settings → Developer → Personal access tokens |
| `TAVILY_API_KEY` | API key for web search functionality | Create a free account at https://tavily.com and get your API key from the dashboard |

### Optional Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `CHAT_MODEL` | Databricks Foundation Model serving endpoint for chat | `databricks-meta-llama-3-3-70b-instruct` |
| `EMBEDDING_MODEL` | Databricks embedding model | `databricks-gte-large-en` |
| `MONGODB_URL` | MongoDB connection string | `mongodb://localhost:27017` |

> `MONGODB_URL` does **not** need to be set in `backend/.env` for the standard setup — the **Run backend** task already passes `-e MONGODB_URL=mongodb://mongodb:27017` to the container so it can reach the `mongodb` service over the Docker Compose network. Only override it if you're pointing at an external MongoDB instance.

**Example `.env` file:**
```
DATABRICKS_HOST=https://adb-123456.azuredatabricks.net
DATABRICKS_TOKEN=dapi1234567890abcdef
TAVILY_API_KEY=tvly-1234567890abcdef
```

---

## Database Schemas

### MongoDB Collections

#### `customers`
```json
{
  "_id": "ObjectId",
  "name": "Tesco",
  "email": "orders@procurement.tesco.com",
  "region_id": "ObjectId",
  "created_at": "2020-01-15"
}
```

#### `orders`
```json
{
  "_id": "ObjectId",
  "customer_id": "ObjectId",
  "product_id": "ObjectId",
  "quantity": 120,
  "unit_price": 0.48,
  "total_amount": 57.60,
  "order_date": "2025-06-15",
  "status": "completed"
}
```

#### `products`
```json
{
  "_id": "ObjectId",
  "name": "Ridge & Crisp Original 150g",
  "category": "Snacks",
  "unit_price": 0.48,
  "created_at": "2020-01-15"
}
```

`docker-compose.yml` in the repo root defines only the `mongodb` service (used by the **Run backend** task). The backend and frontend themselves run as described in [Quick Start](#quick-start-windows) — backend via Docker, frontend via `npm run dev`.

> The root [Dockerfile](Dockerfile) builds a combined production image (frontend + backend behind nginx/supervisord) for cloud deployment. It is **not** part of the local Windows dev workflow above — use `backend/Dockerfile` (via the **Run backend** task) for local development instead.

---

## API Endpoints

### Chat
- `POST /api/chat` — Send a message to the AI agent (streams responses)
- `GET /api/history` — Get chat history

### Data Sources
- `GET /api/sources/sql` — Execute SQL queries
- `POST /api/sources/vector/add` — Add documents to vector store
- `GET /api/sources/vector/search` — Search documents
- `GET /api/sources/web/search` — Perform web search

### Outputs
- `POST /api/research` — Generate research reports
- `POST /api/slides` — Generate PowerPoint presentations

---

## Example Demo Queries

Ask the AI agent:
- *"What are our top 5 products by revenue this year?"*
- *"Which region has the most customers?"*
- *"Search the company documents for our 2025-2028 strategy"*
- *"What are current consumer trends in snacking?"*
- *"Compare our sales data against market trends for packaged goods"*
- *"Create a slide deck analyzing Q2 2025 performance"*
- *"Generate a research report on market opportunities in Australia"*

---

## Troubleshooting

### Backend won't start
- Check that MongoDB is running: `docker-compose ps`
- Verify `DATABRICKS_TOKEN` and `DATABRICKS_HOST` are correct in `.env`
- Check Python version: `python --version` (requires 3.11+)

### Seeding fails
- Ensure MongoDB is running and accessible at `MONGODB_URI`
- Clear existing data: `uv run python -m app.db.seed --reset`
- Check logs for connection errors

### Frontend won't load
- Ensure backend is running on port 8000
- Check that npm dependencies are installed: `npm install`
- Clear Vite cache: `rm -rf frontend/node_modules frontend/dist`

### MCP tool calls not working
- Verify `TAVILY_API_KEY` is set for web search
- Check that vector documents have been seeded: `uv run python -m app.vector.seed_documents`
- Ensure MongoDB collections exist: `uv run python -m app.db.seed`

---

## Development

### Hot reload
Both frontend and backend support hot reload during development:
- **Backend:** Changes to `app/` auto-reload via `--reload` flag
- **Frontend:** Vite dev server provides instant HMR

### Adding new data
To add custom products or retailers, edit the `PRODUCTS` and `RETAILERS` lists in [backend/app/db/seed.py](backend/app/db/seed.py) before running the seed script.

To add custom documents to the vector store, edit [backend/app/vector/seed_documents.py](backend/app/vector/seed_documents.py).

---

