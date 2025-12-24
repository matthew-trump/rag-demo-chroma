from __future__ import annotations

import uuid
from typing import Iterable

import numpy as np
import requests

from app.rag.schema import EMBEDDING_DIM
from app.rag.settings import settings
from app.rag.chunking import ChunkedText


class VespaNotConfiguredError(RuntimeError):
    pass


def _endpoint(path: str) -> str:
    base = settings.vespa_endpoint.rstrip("/")
    return f"{base}{path}"


def _headers() -> dict:
    hdrs = {"Content-Type": "application/json"}
    if settings.vespa_api_key:
        hdrs["Authorization"] = f"Bearer {settings.vespa_api_key}"
    return hdrs


def _app_path() -> str:
    # Default doc API: /document/v1/<namespace>/<doctype>/docid/...
    return f"/document/v1/{settings.vespa_namespace}/{settings.vespa_schema}"


def _doc_id(source: str, chunk: ChunkedText) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"{source}-{chunk.index}-{chunk.text}"))


def _ensure_schema() -> None:
    # For simplicity, assume schema is deployed outside this code path.
    if not settings.vespa_endpoint:
        raise VespaNotConfiguredError("VESPA_ENDPOINT is not set")


def upsert_chunks(chunks: Iterable[ChunkedText], embeddings: list[list[float]], source: str, metadata: dict) -> int:
    _ensure_schema()
    count = 0
    for chunk, emb in zip(chunks, embeddings, strict=True):
        doc_id = _doc_id(source, chunk)
        # Document API: /document/v1/<namespace>/<doctype>/docid/<id>
        url = _endpoint(f"{_app_path()}/docid/{doc_id}")
        body = {
            "fields": {
                "id": doc_id,
                "content": chunk.text,
                "source": source,
                "filename": metadata.get("filename", ""),
                "chunk_index": chunk.index,
                "embedding": np.array(emb, dtype=np.float32).tolist(),
            }
        }
        resp = requests.post(url, json=body, headers=_headers(), timeout=10)
        if resp.status_code not in (200, 201):
            raise RuntimeError(f"Vespa upsert failed: {resp.status_code} {resp.text}")
        count += 1
    return count


def query_top_k(query_embedding: list[float], top_k: int) -> list[dict]:
    _ensure_schema()
    yql = f"select id,content,source,filename,chunk_index from {settings.vespa_schema} where ([{{\"targetHits\":{top_k}}}]nearestNeighbor(embedding, query_embedding))"
    body = {
        "yql": yql,
        "ranking": {
            "profile": "vector-sim",
            # Vespa expects query(query_embedding) to be a tensor feature.
            "features": {"query(query_embedding)": query_embedding},
        },
        "hits": top_k,
    }
    resp = requests.post(_endpoint("/search/"), json=body, headers=_headers(), timeout=10)
    if resp.status_code != 200:
        raise RuntimeError(f"Vespa query failed: {resp.status_code} {resp.text}")
    data = resp.json()
    hits: list[dict] = []
    for h in data.get("root", {}).get("children", []) or []:
        fields = h.get("fields", {}) or {}
        hits.append(
            {
                "id": fields.get("id", ""),
                "content": fields.get("content", ""),
                "source": fields.get("source") or fields.get("filename") or "unknown",
                "filename": fields.get("filename", ""),
                "score": h.get("relevance"),
            }
        )
    return hits
