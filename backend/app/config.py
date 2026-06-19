from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    databricks_host: str
    databricks_token: str
    tavily_api_key: str

    chat_model: str = "databricks-meta-llama-3-3-70b-instruct"
    embedding_model: str = "databricks-gte-large-en"

    database_url: str = "sqlite:///./data/sales.db"
    chroma_persist_path: str = "./data/chroma"
    chroma_collection_name: str = "sentiment_reports"

    mongodb_url: str = "mongodb://localhost:27017"
    mongodb_db: str = "ai_workbench"

    model_config = {"env_file": (".env", "../.env"), "env_file_encoding": "utf-8"}


@lru_cache
def get_settings() -> Settings:
    return Settings()
