# Databricks AI Workbench — Manufacturing Analytics Demo

A chat-first AI workbench that connects an LLM (Databricks Foundation Models) to real manufacturing operational data via MCP servers:

- **Databricks Genie** — SQL queries over 8 tables (orders, production runs, shipments, customers, products, suppliers, warehouses, lines)
- **Databricks Vector Search** — Semantic search over 909 document chunks (supplier audits, QA reports, R&D summaries, maintenance logs, etc.)
- **Web Search** — Live internet search via Tavily for market intelligence

Built to showcase **Databricks MCP support** for agentic AI.

## Architecture

```
frontend/       React + Vite + Tailwind (port 5174)
backend/        FastAPI + uvicorn (port 8000)
  ├── MCP client: Databricks Genie (SQL via Genie MCP)
  ├── MCP client: Databricks Vector Search (semantic search via Vector Search MCP)
  └── Local tool: Web search (Tavily Python SDK)
```

The LLM orchestrates tool calls across MCP servers in a streaming ReAct loop (LangGraph).

---

## Prerequisites

- **Python 3.11+** with [uv](https://docs.astral.sh/uv/getting-started/installation/)
- **Node.js 18+** and npm
- **Docker & Docker Compose** (for MongoDB; used for chat history)
- **Databricks workspace** with:
  - Foundation Model API access
  - Genie space with manufacturing data (8 tables, ~2,000 rows)
  - Vector Search index with research documents (909 chunks)
- **Tavily API key** — Get one at https://tavily.com

---

## Quick Start (5 minutes)

### 1. Clone & navigate
```bash
git clone https://github.com/ethan-hinton-tg/databricks-feature-demo
cd ai-workbench-demo
```

### 2. Set up environment variables
```bash
cp .env.example .env
```

Edit `.env` with your credentials:
```
DATABRICKS_HOST=https://adb-123456.azuredatabricks.net
DATABRICKS_TOKEN=dapi1234567890abcdef
GENIE_SPACE_ID=01f16b1dbd621014b2109a01e6e94024
VECTOR_SEARCH_PATH=dev/wwld  # e.g. workspace/catalog/schema
TAVILY_API_KEY=tvly-abcdef1234567890
MONGODB_URI=mongodb://localhost:27017/ai_workbench
```

### 3. Start MongoDB
```bash
docker-compose up -d
```

### 4. Start backend
```bash
cd backend
uv sync
uv run uvicorn app.main:app --port 8000
```

### 5. Start frontend
```bash
cd frontend
npm install
npm run dev
```

### 6. Access the app
Open http://localhost:5174 in your browser

---

## Project Structure

```
backend/
  ├── app/
  │   ├── api/
  │   │   ├── chat.py             # Chat streaming endpoint (SSE)
  │   │   ├── history.py          # Chat history storage
  │   │   ├── research.py         # Research paper generation
  │   │   ├── slides.py           # PowerPoint slide generation
  │   │   └── sources.py          # Data source status probe
  │   ├── db/
  │   │   ├── database.py         # MongoDB connection
  │   │   ├── models.py           # Chat history schema
  │   │   └── mongo.py            # MongoDB helper functions
  │   ├── mcp_servers/
  │   │   ├── sql_server.py       # Local SQL MCP server (unused; Genie handles SQL)
  │   │   ├── vector_server.py    # Local vector MCP server (unused; Vector Search handles search)
  │   │   └── web_search_server.py   # Local web search tools
  │   ├── services/
  │   │   ├── agent.py            # LangGraph ReAct agent
  │   │   ├── mcp_orchestrator.py # MCP tool registry & HTTP client
  │   │   └── databricks_client.py # LLM API wrapper
  │   ├── models/
  │   │   └── schemas.py          # Pydantic models
  │   ├── vector/
  │   │   ├── store.py            # Placeholder (not used)
  │   │   └── seed_documents.py   # Placeholder (not used)
  │   ├── config.py               # Environment variables
  │   └── main.py                 # FastAPI app
  └── pyproject.toml              # Python dependencies

frontend/
  ├── src/
  │   ├── components/
  │   │   ├── Header.tsx          # Page header & logo
  │   │   ├── MessageList.tsx     # Chat history display
  │   │   ├── InputArea.tsx       # Message input box
  │   │   ├── Message.tsx         # Individual message bubble
  │   │   ├── ToolCallCard.tsx    # Tool execution visualization
  │   │   ├── Sidebar.tsx         # Chat history & data source status
  │   │   ├── research/
  │   │   │   ├── ResearchPage.tsx
  │   │   │   ├── TopicInput.tsx
  │   │   │   ├── PlanEditor.tsx
  │   │   │   └── PaperView.tsx
  │   │   └── slides/
  │   │       ├── SlidesPage.tsx
  │   │       ├── DeckView.tsx
  │   │       └── SlideEditor.tsx
  │   ├── hooks/
  │   │   ├── useChat.ts          # Chat streaming & state
  │   │   ├── useHistory.ts       # Chat history management
  │   │   ├── useResearch.ts      # Research paper generation
  │   │   ├── useSlides.ts        # PowerPoint generation
  │   │   └── useSources.ts       # Data source polling
  │   ├── lib/
  │   │   └── utils.ts            # Tailwind & utility functions
  │   ├── types/
  │   │   └── index.ts            # TypeScript interfaces
  │   ├── App.tsx                 # Main app component
  │   ├── main.tsx                # React entry point
  │   └── index.css               # Global styles
  ├── package.json
  ├── vite.config.ts
  └── tailwind.config.js

docker-compose.yml               # MongoDB container
.env.example                      # Environment template
README.md                         # This file
```

---

## Data Sources

### Databricks Genie — Manufacturing Analytics
A **star-schema** with 8 tables and ~2,000 rows covering the full manufacturing lifecycle:

**Dimension Tables:**
- `dim_customers` (50 rows) — B2B accounts across aerospace, automotive, industrial, defense
- `dim_products` (30 rows) — Engineered components with price, weight, material
- `dim_suppliers` (20 rows) — Raw material suppliers with lead times, reliability scores
- `dim_production_lines` (8 rows) — Lines A–H across 5 facilities
- `dim_warehouses` (5 rows) — Distribution centers

**Fact Tables:**
- `fact_orders` (500 rows) — Customer orders with quantity, status, priority
- `fact_shipments` (400 rows) — Tracking with carrier, cost, delivery dates
- `fact_production_runs` (1,000 rows) — Run metrics with planned vs actual, defects

### Databricks Vector Search — Research Documents
A **vector index** with 909 document chunks across 200 research files:

- **Supplier Audit Reports** (36 docs, 174 chunks) — Risk & compliance assessments
- **Quality Inspection Reports** (38 docs, 171 chunks) — Defect analysis & trending
- **Process Engineering Studies** (39 docs, 165 chunks) — Manufacturing optimization
- **Equipment Maintenance Logs** (32 docs, 154 chunks) — Downtime & repairs
- **R&D Project Summaries** (32 docs, 144 chunks) — New materials & processes
- **Material Test Reports** (23 docs, 101 chunks) — Lab results & certifications

Each chunk has metadata: `document_type`, `title`, `author`, `department`, `status`, `keywords`, `related_product_id`, `chunk_index`.

---

## Environment Variables

Required in `.env`:

| Variable | Example | Purpose |
|----------|---------|---------|
| `DATABRICKS_HOST` | `https://adb-xyz.azuredatabricks.net` | Databricks workspace URL |
| `DATABRICKS_TOKEN` | `dapi123...` | API token for Databricks |
| `GENIE_SPACE_ID` | `01f16b1dbd621014b...` | Genie space with operational data |
| `VECTOR_SEARCH_PATH` | `dev/wwld` | Vector Search index (workspace/catalog/schema) |
| `CHAT_MODEL` | `databricks-meta-llama-3-70b-instruct` | LLM to use (default shown) |
| `TAVILY_API_KEY` | `tvly-...` | Web search API key |
| `MONGODB_URI` | `mongodb://localhost:27017/ai_workbench` | Chat history database |

---

## Running Locally

### Start all services:

**Terminal 1 — Backend:**
```bash
cd backend
uv sync
uv run uvicorn app.main:app --port 8000
```

**Terminal 2 — Frontend:**
```bash
cd frontend
npm install
npm run dev
```

**Terminal 3 — MongoDB (if using local):**
```bash
docker-compose up -d
```

Then visit http://localhost:5174

### Stopping services:
```bash
docker-compose down
```

---

## Demo Queries

Try these questions in the chat:

**SQL (Genie):**
- "Which products have the highest defect rate in production?"
- "Show me the top 5 customers by order value this year"
- "What's the average delivery time by supplier?"

**Vector Search:**
- "Search for research on titanium alloy fatigue testing"
- "Find quality inspection reports for aerospace customers"
- "What maintenance issues have been reported on line C?"

**Web Search:**
- "What are current manufacturing trends in Europe?"
- "Latest supply chain disruptions affecting aerospace"

**Multi-source:**
- "Compare our production efficiency to industry benchmarks"
- "Which supplier has the best reliability for this component?"

---

## MCP Integration

This demo showcases Databricks MCP support for **agentic AI**:

- **Genie MCP** — `POST /api/2.0/mcp/genie/{space_id}` (JSON-RPC, streamable HTTP)
- **Vector Search MCP** — `POST /api/2.0/mcp/ai-search/{workspace/catalog/schema}` (JSON-RPC, streamable HTTP)
- **Tool Composition** — Agent automatically selects and combines tools based on the user's question

See `backend/app/services/mcp_orchestrator.py` for the HTTP client implementation.

---

## Troubleshooting

**Port already in use?**
```bash
# Change port in backend:
uv run uvicorn app.main:app --port 8001

# Change port in frontend (vite.config.ts):
# server: { port: 5175 }
```

**MongoDB connection error?**
```bash
# Make sure container is running:
docker-compose ps
# Or skip MongoDB and disable history:
# (Remove useHistory() hook from App.tsx)
```

**LLM or API errors?**
- Verify `DATABRICKS_HOST` and `DATABRICKS_TOKEN` in `.env`
- Check that the Genie space and Vector Search index exist
- Ensure Foundation Model serving endpoint is enabled

---

## Tech Stack

- **Backend:** FastAPI, LangGraph, Pydantic, httpx, pymongo
- **Frontend:** React 18, TypeScript, Vite, Tailwind CSS
- **Data:** Databricks Genie, Databricks Vector Search, MongoDB
- **LLM:** Databricks Foundation Models API
- **Utilities:** Tavily (web search), pptxgen (PowerPoint)

---

## License

MIT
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

