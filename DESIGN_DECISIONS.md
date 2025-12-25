# Design decisions

## Why Chroma?
- Embedded, lightweight vector store with HNSW and cosine; no extra services to run.
- Simple collection API; good fit for a minimal demo where “it just works” locally.
- Can switch to a hosted/persistent volume model later if needed.

## Setup experience (relative)
- Postgres + pgvector: solid but heavier to configure; indexing/tuning is manual.
- Weaviate/Milvus: feature-rich but local setup can be finicky (extra deps like MinIO/etcd, gRPC ports).
- Redis/RediSearch: fast but adds a separate service.
- Vespa: powerful but highest setup overhead for this scope.

## Why a single FastAPI container?
- Minimizes moving parts for a demo.
- Keeps local + cloud parity high.
- You can add a worker/queue later if needed.

## Why “mock mode”?
- Lets you run end-to-end without an API key.
- Enables deterministic CI tests (hash-based embeddings).

## Why not LangChain?
For a demo repo meant to showcase fundamentals, it's valuable to:
- control chunking explicitly
- see embeddings + retrieval SQL plainly
- avoid framework magic that can obscure the basics

You can always wrap this later with LangChain or an agent framework.
