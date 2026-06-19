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

## Prerequisites

- **Python 3.11+** with [uv](https://docs.astral.sh/uv/getting-started/installation/) — Install with: `pip install uv`
- **Node.js 18+** and npm
- **Docker & Docker Compose** (for MongoDB; optional if using existing MongoDB)
- **Databricks workspace** with Foundation Model API access
- **Tavily API key** — Get one at https://tavily.com

---

## Quick Start (5 minutes)

### 1. Clone & navigate
```bash
git clone <repo-url>
cd demo
```

### 2. Set up environment variables
```bash
cp .env.example backend/.env
```

Edit `backend/.env` with your credentials:
```
DATABRICKS_HOST=https://adb-123456.azuredatabricks.net
DATABRICKS_TOKEN=dapi1234567890abcdef
TAVILY_API_KEY=tvly-1234567890abcdef
MONGODB_URI=mongodb://localhost:27017/sales_db
```

### 3. Start MongoDB (optional)

If you don't have MongoDB running, start it with Docker:
```bash
docker-compose up -d
```

**Already have MongoDB?** Just update `MONGODB_URI` in `backend/.env` to point to your instance.

### 4. Set up backend
```bash
cd backend
uv sync
```

### 5. Seed the databases
```bash
# Seed SQL database with 5 years of CPG sales data
uv run python -m app.db.seed

# Seed vector store with ~50 company documents
uv run python -m app.vector.seed_documents
```

### 6. Start both services
In one terminal (backend):
```bash
cd backend
uv run uvicorn app.main:app --reload --port 8000
```

In another terminal (frontend):
```bash
cd frontend
npm install
npm run dev
```

### 7. Access the app
Open http://localhost:5173 in your browser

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

The project includes two seed scripts that generate realistic demo data:

### SQL Database Seeding
```bash
cd backend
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
```bash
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

```bash
cp .env.example backend/.env
```

### Required Variables

These must be set for the app to function:

| Variable | Description | How to Get |
|----------|-------------|----------|
| `DATABRICKS_HOST` | Databricks workspace URL | Found in your Databricks workspace settings, format: `https://adb-xxxxx.azuredatabricks.net` |
| `DATABRICKS_TOKEN` | Personal access token from Databricks | Generate in Databricks → User Settings → Developer → Personal access tokens |
| `TAVILY_API_KEY` | API key for web search functionality | Create a free account at https://tavily.com and get your API key from the dashboard |

### Optional Variables

| Variable | Description | Default | Notes |
|----------|-------------|---------|----------|
| `MONGODB_URI` | MongoDB connection string | `mongodb://localhost:27017/sales_db` | Only needed if using external MongoDB. Leave as default if using `docker-compose up` |

**Example `.env` file:**
```
DATABRICKS_HOST=https://adb-123456.azuredatabricks.net
DATABRICKS_TOKEN=dapi1234567890abcdef
TAVILY_API_KEY=tvly-1234567890abcdef
MONGODB_URI=mongodb://localhost:27017/sales_db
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
  "category": "Snacks" (Optional)

To run MongoDB in a container instead of installing locally:

```bash
docker-compose up -d
```

This starts MongoDB on port 27017. The backend and frontend run locally via `npm` and `uv`.

**If you have your own MongoDB instance**, skip this step and update `MONGODB_URI` in `backend/.env` to point to it instead.

---

## Running with Docker

To run the entire stack in containers:

```bash
docker-compose up
```

This starts:
- MongoDB on port 27017
- Backend (FastAPI) on port 8000
- Frontend (Vite) on port 5173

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

