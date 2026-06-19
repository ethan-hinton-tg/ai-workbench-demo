"""Data source status and vector document management endpoints."""

from fastapi import APIRouter, HTTPException
from sqlalchemy import inspect, text

from app.db.database import get_engine
from app.models.schemas import AddDocumentRequest
from app.vector.store import get_collection

router = APIRouter()


@router.get("/sources/status")
async def get_sources_status() -> dict:
    """Return connection and document counts for each data source."""
    # SQL
    try:
        inspector = inspect(get_engine())
        tables = inspector.get_table_names()
        with get_engine().connect() as conn:
            order_count = conn.execute(text("SELECT COUNT(*) FROM orders")).scalar() or 0
            customer_count = conn.execute(text("SELECT COUNT(*) FROM customers")).scalar() or 0
        sql_status = {
            "connected": True,
            "tables": len(tables),
            "order_count": int(order_count),
            "customer_count": int(customer_count),
        }
    except Exception as exc:
        sql_status = {"connected": False, "error": str(exc)}

    # Vector
    try:
        collection = get_collection()
        doc_count = collection.count()
        vector_status = {"connected": True, "document_count": doc_count}
    except Exception as exc:
        vector_status = {"connected": False, "error": str(exc)}

    return {
        "sql": sql_status,
        "vector": vector_status,
        "websearch": {"connected": True, "provider": "Tavily"},
    }


@router.post("/sources/vector/add")
async def add_vector_document(request: AddDocumentRequest) -> dict:
    """Index a document into the sentiment vector store."""
    try:
        collection = get_collection()
        collection.upsert(
            ids=[request.document_id],
            documents=[request.content],
            metadatas=[request.metadata or {}],
        )
        return {
            "status": "indexed",
            "id": request.document_id,
            "document_count": collection.count(),
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
