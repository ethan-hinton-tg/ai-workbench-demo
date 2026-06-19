from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    databricks_host: str
    databricks_token: str
    tavily_api_key: str

    chat_model: str = "databricks-meta-llama-3-3-70b-instruct"

    # Databricks managed MCP — Genie space ID (from the Genie space URL)
    genie_space_id: str = ""

    # Databricks managed MCP — Vector Search catalog/schema path
    # e.g. "dev/wwld"  (the part after /api/2.0/mcp/ai-search/)
    vector_search_path: str = ""

    mongodb_url: str = "mongodb://localhost:27017"
    mongodb_db: str = "ai_workbench"

    model_config = {"env_file": (".env", "../.env"), "env_file_encoding": "utf-8"}


@lru_cache
def get_settings() -> Settings:
    return Settings()
