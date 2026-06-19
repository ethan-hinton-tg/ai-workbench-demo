"""ChromaDB vector store backed by Databricks embeddings."""

import os
from typing import List

import chromadb
from chromadb import EmbeddingFunction, Embeddings
from openai import OpenAI

from app.config import get_settings

_chroma_client: chromadb.ClientAPI | None = None
_embedding_fn: "DatabricksEmbeddingFunction | None" = None


class DatabricksEmbeddingFunction(EmbeddingFunction):
    """ChromaDB-compatible embedding function using Databricks Foundation Models."""

    def __init__(self) -> None:
        settings = get_settings()
        self._client = OpenAI(
            base_url=f"{settings.databricks_host}/serving-endpoints",
            api_key=settings.databricks_token,
        )

    def __call__(self, input: List[str]) -> Embeddings:
        settings = get_settings()
        response = self._client.embeddings.create(
            model=settings.embedding_model,
            input=input,
        )
        return [item.embedding for item in response.data]


def get_chroma_client() -> chromadb.ClientAPI:
    global _chroma_client
    if _chroma_client is None:
        path = get_settings().chroma_persist_path
        os.makedirs(path, exist_ok=True)
        _chroma_client = chromadb.PersistentClient(path=path)
    return _chroma_client


def get_embedding_fn() -> DatabricksEmbeddingFunction:
    global _embedding_fn
    if _embedding_fn is None:
        _embedding_fn = DatabricksEmbeddingFunction()
    return _embedding_fn


def get_collection() -> chromadb.Collection:
    client = get_chroma_client()
    return client.get_or_create_collection(
        name=get_settings().chroma_collection_name,
        embedding_function=get_embedding_fn(),
        metadata={"hnsw:space": "cosine"},
    )
