# ArtikuloUNOAPI

AI-driven legal information API for Philippine laws and jurisprudence with semantic search and RAG.

## Quickstart

1. Create and activate a virtual environment (recommended)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies

```powershell
pip install -r requirements.txt
```

3. Copy example environment and adjust if needed

```powershell
copy .env.example .env
```

4. Run the API in development

```powershell
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open http://localhost:8000/docs for Swagger UI.

## Project Structure

```
app/
  api/
    routes/
  core/
  models/
  services/
    llm/
    vectorstore/
    web_search/
  utils/
scraper/
scripts/
tests/
```

## Environment

Configure the following in `.env` (see `.env.example`):

- ARTIKULOUNO_EMBEDDING_MODEL
- ARTIKULOUNO_FAISS_INDEX_PATH
- ARTIKULOUNO_CHUNK_MAP_PATH
- ARTIKULOUNO_DATA_DIR
- ARTIKULOUNO_RAG_PROVIDER (gemini | perplexity)
- ARTIKULOUNO_GEMINI_API_KEY
- ARTIKULOUNO_PERPLEXITY_API_KEY
- ARTIKULOUNO_GOOGLE_CSE_CX
- ARTIKULOUNO_GOOGLE_CSE_API_KEY

Note: API keys are required for the `/api/answer` endpoint when using Gemini/Perplexity and Google CSE (optional but recommended).

## Endpoints

- `GET /api/health` — health check
- `POST /api/search` — semantic retrieval over Lawphil corpus (requires built FAISS index)
- `POST /api/answer` — RAG answer generation using retrieved context and optional Google CSE web snippets. Provider selectable via `ARTIKULOUNO_RAG_PROVIDER`.

Example `/api/answer` request:

```json
{
  "question": "What is the doctrine of hierarchy of courts in the Philippines?",
  "top_k": 5,
  "use_cse": true,
  "web_k": 3
}
```

## Data Pipeline

1) Scrape sample pages from Lawphil (robots-aware, polite rate limit):

```powershell
python scripts/scrape_lawphil.py
```

2) Build FAISS index and chunk mapping:

```powershell
python scripts/build_index.py
```

This creates `data/index/faiss.index` and `data/index/chunks.jsonl`.

## Docker

Build and run locally:

```bash
docker build -t artikulounoapi:local .
docker run --rm -p 8000:8000 --env-file .env artikulounoapi:local
```

## Docker Compose (Dev)

Start only the API (default profile):

```bash
docker compose up --build
```

Start API + Postgres with pgvector (db profile):

```bash
docker compose --profile db up --build
```

Postgres connection (optional) is available at `localhost:5432` with user `artikulu`, password `artikulu`, db `artikulu`. The `vector` extension is pre-enabled.

## CI (GitHub Actions)

A workflow at `.github/workflows/ci.yml` will:

- Install dependencies
- Run tests
- Build the Docker image

To publish to GHCR or a registry, add a job step to `docker/login-action` and `docker/build-push-action` with appropriate secrets.

This repo already publishes to GHCR on push to `main`/`master` using `GITHUB_TOKEN`. Images are tagged as:

- `ghcr.io/OWNER/REPO:latest`
- `ghcr.io/OWNER/REPO:GITHUB_SHA`

## Google CSE UI

If you want a client-side search box, you can embed the CSE widget in a web client:

```html
<script async src="https://cse.google.com/cse.js?cx=YOUR_CX"></script>
<div class="gcse-search"></div>
```

This repository integrates the server-side Google Custom Search JSON API via `app/services/web_search/google_cse.py`.

## Streaming Answers (SSE)

You can stream answers incrementally from the model via Server-Sent Events.

- Endpoint: `POST /api/answer/stream`
- Body: same as `/api/answer`

Example with `curl`:

```bash
curl -N -X POST \
  -H "Content-Type: application/json" \
  -d '{"question": "Doctrine of hierarchy of courts?", "top_k": 5, "use_cse": true, "web_k": 3}' \
  http://localhost:8000/api/answer/stream
```

JavaScript example using `EventSource` is similar; note that SSE uses a POST here, which may require a fetch-based stream client instead of `EventSource` (which only supports GET). For web clients, create a small proxy endpoint or switch to GET with query parameters if needed.

## Next Steps

- Improve Lawphil parsing with per-section CSS selectors and content cleaners
- Add Docker Compose for dev (API + Postgres + pgvector optional)
- Add GHCR publish in CI
- Add answer streaming support
