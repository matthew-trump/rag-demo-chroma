# Design decisions

## Why Vespa?
- Mature search engine with built-in vector search, filtering, and ranking.
- Handles text + vector fields, supports schema and deployment descriptors, and scales beyond a single node.
- Good fit when you need more advanced retrieval/ranking control than a lightweight store.

## Setup experience (relative)
- Postgres + pgvector: solid but heavier to configure; indexing/tuning is manual.
- Weaviate/Milvus: feature-rich but local setup can be finicky (extra deps like MinIO/etcd, gRPC ports).
- Redis/RediSearch: fastest for a small local demo.
- Vespa: more setup overhead (schema/deploy/app descriptors), but richer search/ranking features.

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
