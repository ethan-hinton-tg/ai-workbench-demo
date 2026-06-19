import logging
import time

from fastmcp import FastMCP
from sqlalchemy import inspect, text

from app.db.database import get_engine

logger = logging.getLogger(__name__)
mcp = FastMCP("sql-server")


@mcp.tool()
def list_tables() -> list[str]:
    """List all tables available in the sales database."""
    inspector = inspect(get_engine())
    return inspector.get_table_names()


@mcp.tool()
def describe_table(table_name: str) -> dict:
    """Return the column schema and foreign keys for a table.

    Args:
        table_name: Name of the table to describe.
    """
    inspector = inspect(get_engine())
    available = inspector.get_table_names()
    if table_name not in available:
        return {"error": f"Table '{table_name}' not found. Available: {available}"}

    columns = inspector.get_columns(table_name)
    foreign_keys = inspector.get_foreign_keys(table_name)
    return {
        "table": table_name,
        "columns": [{"name": c["name"], "type": str(c["type"])} for c in columns],
        "foreign_keys": [
            {
                "column": fk["constrained_columns"],
                "references": f"{fk['referred_table']}.{fk['referred_columns']}",
            }
            for fk in foreign_keys
        ],
    }


@mcp.tool()
def get_schema() -> dict:
    """Return the complete schema for all tables in the sales database, including
    column names, types, and foreign-key relationships. Call this before writing
    any SQL to ensure you use the correct column names.
    """
    inspector = inspect(get_engine())
    schema = {}
    for table_name in inspector.get_table_names():
        columns = inspector.get_columns(table_name)
        foreign_keys = inspector.get_foreign_keys(table_name)
        schema[table_name] = {
            "columns": [{"name": c["name"], "type": str(c["type"])} for c in columns],
            "foreign_keys": [
                {
                    "column": fk["constrained_columns"],
                    "references": f"{fk['referred_table']}.{fk['referred_columns']}",
                }
                for fk in foreign_keys
            ],
        }
    return schema


@mcp.tool()
def execute_query(sql: str) -> list[dict]:
    """Execute a read-only SELECT query against the sales database and return rows.
    If the query fails, an error dict is returned so you can correct and retry.

    Args:
        sql: A SQL SELECT statement. Only SELECT queries are permitted.
    """
    if not sql.strip().upper().startswith("SELECT"):
        logger.warning("Blocked non-SELECT query: %s", sql[:200])
        return [{"error": "Only SELECT statements are permitted."}]

    logger.info("Executing SQL: %s", sql)
    t0 = time.perf_counter()
    try:
        with get_engine().connect() as conn:
            result = conn.execute(text(sql))
            rows = [dict(row._mapping) for row in result]
        logger.info("SQL completed | elapsed=%.2fs | rows=%d", time.perf_counter() - t0, len(rows))
        return rows[:500]
    except Exception as exc:
        logger.warning("SQL error: %s", exc)
        return [{"error": str(exc), "hint": "Call get_schema to verify column names, then correct the SQL and retry."}]
