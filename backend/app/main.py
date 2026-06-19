import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.chat import router as chat_router
from app.api.history import router as history_router
from app.api.research import router as research_router
from app.api.slides import router as slides_router
from app.api.sources import router as sources_router
from app.config import get_settings
from app.db.database import init_db
from app.services.agent import build_graph, build_tools

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting up...")

    logger.info("Initialising database...")
    init_db()
    logger.info("Database initialised.")

    logger.info("Loading MCP tools...")
    tools = await build_tools()

    # Try MongoDB checkpointer; fall back to in-memory if unavailable
    try:
        from langgraph.checkpoint.mongodb import MongoDBSaver
        settings = get_settings()
        with MongoDBSaver.from_conn_string(
            settings.mongodb_url, db_name=settings.mongodb_db,
            serverSelectionTimeoutMS=2000,
        ) as checkpointer:
            logger.info("MongoDB checkpointer connected at %s / %s", settings.mongodb_url, settings.mongodb_db)
            app.state.graph = build_graph(tools, checkpointer)
            logger.info("Startup complete.")
            yield
            logger.info("Shutting down.")
    except Exception as exc:
        from langgraph.checkpoint.memory import MemorySaver
        checkpointer = MemorySaver()
        logger.warning("MongoDB unavailable (%s) — using in-memory checkpointer (history lost on restart)", exc)
        app.state.graph = build_graph(tools, checkpointer)
        logger.info("Startup complete.")
        yield
        logger.info("Shutting down.")
    finally:
        from app.db.mongo import close_client
        await close_client()


app = FastAPI(title="AI Workbench API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router, prefix="/api")
app.include_router(history_router, prefix="/api")
app.include_router(research_router, prefix="/api")
app.include_router(slides_router, prefix="/api")
app.include_router(sources_router, prefix="/api")


@app.get("/api/health")
async def health() -> dict:
    return {"status": "ok"}
