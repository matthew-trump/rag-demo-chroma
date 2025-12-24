# Architecture

## Components (minimal RAG)

1. **FastAPI service** (single container)
   - Ingest: chunk → embed → store (Vespa)
   - Ask: embed question → retrieve top-k from Vespa → generate answer → return citations

2. **Vespa**
   - Stores chunks + embeddings as documents with vector fields and properties (`content`, `source`, `chunk_index`, metadata).
   - Retrieval is a vector similarity query (cosine) via Vespa search.

## Data flow

### Ingest
1. `POST /ingest` (text + optional metadata)
2. Chunking (fixed-size + overlap)
3. Embeddings
4. Upsert N vectors to Vespa with properties/metadata

### Ask
1. `POST /ask` (question)
2. Embed question
3. Retrieve top-k similar chunks from Vespa
4. Build prompt with:
   - instructions
   - retrieved context (with citations)
   - question
5. Call the LLM
6. Return answer + citations (chunk ids + sources)

## Storage (Vespa)
- Document per chunk with fields: `id`, `content`, `source`, `filename`, `chunk_index`, `embedding` (dim 1536).
- Vespa schema with vector field and cosine similarity; text/numeric fields for returning citations.

## Deployments

### Local dev
- API via `uvicorn`
- Vespa locally (e.g., Vespa quickstart container on 8080) or a managed Vespa deployment (set endpoint/schema accordingly).

### Cloud
- Containerize the FastAPI service (e.g., ECS/Fargate or your platform of choice).
- Use a managed Vespa deployment or your own Vespa cluster; configure endpoint/schema/auth via env vars.
