from __future__ import annotations

import uuid
from typing import Iterable

import chromadb
import numpy as np
from chromadb.api.models.Collection import Collection

from app.rag.chunking import ChunkedText
from app.rag.settings import settings


class ChromaNotConfiguredError(RuntimeError):
    pass


_client: chromadb.Client | None = None
_collection: Collection | None = None


def _doc_id(source: str, chunk: ChunkedText) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"{source}-{chunk.index}-{chunk.text}"))


def _collection_handle() -> Collection:
    global _client, _collection
    if _collection is not None:
        return _collection
    if not settings.chroma_path:
        raise ChromaNotConfiguredError("CHROMA_PATH is not set")
    _client = chromadb.PersistentClient(path=settings.chroma_path)
    _collection = _client.get_or_create_collection(
        name=settings.chroma_collection,
        metadata={"hnsw:space": "cosine"},
    )
    return _collection


def upsert_chunks(chunks: Iterable[ChunkedText], embeddings: list[list[float]], source: str, metadata: dict) -> int:
    coll = _collection_handle()
    ids: list[str] = []
    docs: list[str] = []
    metas: list[dict] = []
    embs: list[list[float]] = []
    for chunk, emb in zip(chunks, embeddings, strict=True):
        ids.append(_doc_id(source, chunk))
        docs.append(chunk.text)
        metas.append(
            {
                "source": source,
                "filename": metadata.get("filename", ""),
                "chunk_index": chunk.index,
            }
        )
        embs.append(np.array(emb, dtype=np.float32).tolist())
    if ids:
        coll.add(ids=ids, documents=docs, metadatas=metas, embeddings=embs)
    return len(ids)


def query_top_k(query_embedding: list[float], top_k: int) -> list[dict]:
    coll = _collection_handle()
    result = coll.query(
        query_embeddings=[np.array(query_embedding, dtype=np.float32).tolist()],
        n_results=top_k,
        include=["documents", "metadatas", "distances"],
    )
    hits: list[dict] = []
    ids = (result.get("ids") or [[]])[0]
    docs = (result.get("documents") or [[]])[0]
    metas = (result.get("metadatas") or [[]])[0]
    distances = (result.get("distances") or [[]])[0]
    for doc_id, doc, meta, dist in zip(ids, docs, metas, distances, strict=True):
        hits.append(
            {
                "id": doc_id if doc_id is not None else "",
                "content": doc,
                "source": (meta or {}).get("source", "unknown"),
                "filename": (meta or {}).get("filename", ""),
                "score": dist,
            }
        )
    return hits
