# Architecture

## Components (minimal RAG)

1. **FastAPI service** (single container)
   - Ingest: chunk → embed → store (Chroma)
   - Ask: embed question → retrieve top-k from Chroma → generate answer → return citations

2. **Chroma**
   - Stores chunks + embeddings in a local persistent collection with metadata (`content`, `source`, `chunk_index`, etc.).
   - Retrieval is a vector similarity query (cosine) via Chroma’s HNSW index.

## Data flow

### Ingest
1. `POST /ingest` (text + optional metadata)
2. Chunking (fixed-size + overlap)
3. Embeddings
4. Upsert N vectors to Chroma with properties/metadata

### Ask
1. `POST /ask` (question)
2. Embed question
3. Retrieve top-k similar chunks from Chroma
4. Build prompt with:
   - instructions
   - retrieved context (with citations)
   - question
5. Call the LLM
6. Return answer + citations (chunk ids + sources)

## Storage (Chroma)
- Document per chunk with fields: `id`, `content`, `source`, `filename`, `chunk_index`, `embedding` (dim 1536).
- Chroma collection uses HNSW cosine similarity; metadata is returned for citations.

## Deployments

### Local dev
- API via `uvicorn`
- Chroma runs embedded; choose a writable `CHROMA_PATH` (default `.chroma`).

### Cloud
- Containerize the FastAPI service (e.g., ECS/Fargate or your platform of choice).
- Use a persistent volume or hosted Chroma-compatible service; configure path/collection via env vars.
