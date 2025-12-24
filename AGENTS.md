# Repository Guidelines

## Project Structure & Module Organization
- `app/main.py` is the FastAPI entrypoint; `app/rag/` holds `api.py` (routes), `vector_store.py` (Vespa I/O), `chunking.py`, `embeddings.py`, `retrieval.py`, `llm.py`, `prompts.py`, `settings.py`.
- `data/` contains sample `.txt` files for `/ingest_dir`.
- `docker/` holds the container `Dockerfile`; `infra/` and `scripts/` are scaffolding for deployments (adapt as needed).
- Python 3.13.1 is pinned (`.python-version`); dependencies in `requirements.txt`.

## Build, Test, and Development Commands
- Create venv + install: `python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt` (include `requests` if it failed earlier).
- Run API locally (hot reload): `uvicorn app.main:app --reload --port 8012` (any free port works).
- Vespa setup: start container `docker run -d --name vespa -p 8081:8080 -p 19071:19071 vespaengine/vespa`; deploy `vespa-app/package.zip` via `docker cp vespa-app/package.zip vespa:/tmp && docker exec vespa curl -s -X POST -H "Content-Type: application/zip" --data-binary @/tmp/package.zip http://localhost:19071/application/v2/tenant/default/prepareandactivate`.
- Env needed to leave mock mode: `OPENAI_API_KEY`, `VESPA_ENDPOINT` (default `http://localhost:8081`), `VESPA_SCHEMA=chunk`; optionally namespace/tenant/application/instance.
- Local Docker image (optional): `docker build -t rag-demo .`.

## Coding Style & Naming Conventions
- Python 3.13, PEP 8, 4-space indent; favor type hints and snake_case; constants/env keys in UPPER_SNAKE.
- Keep FastAPI routers thin; put Vespa access in `vector_store.py` and business logic in helpers.
- Imports ordered stdlib → third-party → local. Only comment non-obvious behavior.

## Testing Guidelines
- Use `pytest`; tests live in `tests/` mirroring `app/rag/` modules. Mock mode (no `OPENAI_API_KEY`) yields deterministic embeddings/answers.
- For endpoint checks, hit a running dev server with `curl` (see README) and capture request/response snippets.
- Cover chunking, retrieval, and prompt construction; avoid making tests depend on live OpenAI.

## Commit & Pull Request Guidelines
- History uses short, present-tense messages (e.g., `chore: pin python version 3.13.1`); follow that style and keep scope tight.
- PRs should include a brief summary, commands run (`uvicorn`, `pytest`, etc.), env/config changes, and sample `curl` outputs for API changes. Link issues/tasks where relevant.

## Security & Configuration Tips
- Never commit secrets; use `.env` locally and env vars in deployments. Mock mode protects against accidental OpenAI spend.
- Vespa document API runs on the container’s HTTP port (mapped to host 8081 here); adjust if 8081 is busy. Configure endpoint/schema/auth per environment. Do not send sensitive content to external services unless policy allows.
