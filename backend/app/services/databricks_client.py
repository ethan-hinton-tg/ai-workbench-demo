"""Databricks Foundation Model API client (OpenAI-compatible)."""

from functools import lru_cache

from openai import AsyncOpenAI

from app.config import get_settings


@lru_cache
def get_databricks_client() -> AsyncOpenAI:
    settings = get_settings()
    return AsyncOpenAI(
        base_url=f"{settings.databricks_host}/serving-endpoints",
        api_key=settings.databricks_token,
    )
