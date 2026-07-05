# Atlas

**Atlas** is an AI-powered educational platform that helps you learn from YouTube videos and academic papers. Search a topic, pull a transcript, generate a structured study guide, compare how different videos teach the same subject, spin up an assignment, or interrogate a stack of PDFs with retrieval-augmented Q&A — all from one dashboard.

Atlas runs entirely on **free-tier services**. The only LLM provider is the **Google Gemini API** (`gemini-2.5-flash` for generation, `text-embedding-004` for embeddings). There is no OpenAI, OpenRouter, Anthropic, or Azure OpenAI dependency anywhere in this codebase.

---

## Table of Contents

- [Architecture](#architecture)
- [Folder Structure](#folder-structure)
- [Installation](#installation)
- [Environment Variables](#environment-variables)
- [Running the Backend](#running-the-backend)
- [Running the Frontend](#running-the-frontend)
- [API Documentation](#api-documentation)
- [Screenshots](#screenshots)
- [Future Improvements](#future-improvements)

---

## Architecture

Atlas separates concerns into four layers:

```
React Dashboard  →  FastAPI Routers  →  Pipeline Orchestrators (src/)  →  Services (backend/services)
   (frontend/)         (backend/routers)      thin, testable glue           actual I/O: Gemini, YouTube,
                                                                             transcripts, LanceDB, disk
```

- **Routers** (`backend/routers/`) only handle HTTP concerns: validating the request with Pydantic, calling an orchestrator, and mapping domain errors to HTTP status codes.
- **Orchestrators** (`src/`) contain the actual pipeline logic (search → transcript → summary, comparison, assignment generation, papers RAG) as plain async functions with no FastAPI imports, so they're runnable standalone or from a notebook.
- **Services** (`backend/services/`) are the only code allowed to talk to the outside world: the Gemini SDK, the YouTube Data API, `youtube-transcript-api`, LanceDB, and the filesystem. `GeminiService` is the single choke point for every LLM call in the app — this is what makes "Gemini only, no paid APIs" enforceable.
- **Schemas** (`backend/schemas/schemas.py`) define the full request/response contract for the API in one place.

Every module writes its artifacts to `storage/pipeline_output/` (search results as JSON, transcripts as TXT, summaries as JSON, comparisons and assignments as Markdown), so nothing is silently discarded and everything is inspectable outside the app.

### RAG pipeline (Module 6)

```
PDF upload → LlamaIndex SentenceSplitter (chunking)
           → Gemini text-embedding-004 (embedding)
           → LanceDB (vector store, on-disk under storage/lancedb/)
           → top-K similarity search
           → Gemini 2.5 Flash (answer synthesis with citations)
           → answer + source chunks + confidence score
```

---

## Folder Structure

```
atlas/
├── backend/
│   ├── main.py                 # FastAPI app + router registration
│   ├── routers/                # HTTP layer (one file per module)
│   ├── services/                # Gemini, YouTube, transcript, papers, storage
│   ├── schemas/schemas.py       # All Pydantic models
│   └── utils/                   # Settings + logging
├── src/
│   ├── youtube_pipeline.py      # Modules 1-3 orchestration
│   ├── compare.py                # Module 4 orchestration
│   ├── assignment.py             # Module 5 orchestration
│   ├── papers_rag.py             # Module 6 orchestration
│   └── configs/                  # Re-exports backend settings for standalone use
├── frontend/
│   └── src/
│       ├── api/client.ts         # Typed Axios wrapper for every endpoint
│       ├── hooks/useAtlas.ts     # TanStack Query hooks
│       ├── components/           # Sidebar, Loader, MarkdownRenderer, CopyButton, etc.
│       └── pages/                # Dashboard, Search, Transcript, Summary, Comparison,
│                                  # Assignments, Papers, History
├── storage/
│   ├── pipeline_output/          # Search/transcript/summary/comparison/assignment artifacts
│   ├── papers/                   # Uploaded PDFs
│   └── lancedb/                  # Vector store
├── requirements.txt
├── .env.example
└── README.md
```

---

## Installation

### Prerequisites

- Python 3.11+
- Node.js 18+
- A free [Google AI Studio](https://aistudio.google.com/app/apikey) API key (Gemini)
- A free [Google Cloud Console](https://console.cloud.google.com/) project with the **YouTube Data API v3** enabled

### 1. Clone and enter the project

```bash
cd atlas
```

### 2. Backend setup

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # then fill in your keys
```

### 3. Frontend setup

```bash
cd frontend
npm install
```

---

## Environment Variables

Create `.env` in the project root (see `.env.example`):

| Variable | Required | Description |
|---|---|---|
| `GEMINI_API_KEY` | Yes | Free-tier key from Google AI Studio. Used for all text generation and embeddings. |
| `YOUTUBE_API_KEY` | Yes | Free-tier key from Google Cloud Console with YouTube Data API v3 enabled. Used only by Module 1 (Search). |
| `ATLAS_ENVIRONMENT` | No | `development` (default) or `production`. |

---

## Running the Backend

```bash
uvicorn backend.main:app --reload --port 8000
```

- API base: `http://localhost:8000`
- Interactive docs (Swagger): `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Running the Frontend

```bash
cd frontend
npm run dev
```

- Dashboard: `http://localhost:5173`
- The Vite dev server proxies `/api/*` to `http://localhost:8000`, so no CORS configuration is needed in development.

---

## API Documentation

| Method | Endpoint | Module | Description |
|---|---|---|---|
| GET | `/api/health` | — | Health check + active Gemini model |
| POST | `/api/search` | 1 | Search YouTube by natural-language query |
| POST | `/api/transcript` | 2 | Extract a video's transcript |
| POST | `/api/summary` | 3 | Generate a structured study guide from a transcript |
| POST | `/api/comparison` | 4 | Compare 2+ already-summarized videos |
| POST | `/api/assignment` | 5 | Generate MCQs, questions, tasks, and project ideas |
| POST | `/api/papers/upload` | 6 | Upload and index a PDF for RAG |
| POST | `/api/papers/query` | 6 | Ask a question grounded in uploaded PDFs |
| GET | `/api/history` | — | List every artifact ever generated |

Full request/response schemas are available at `/docs` once the backend is running, or in `backend/schemas/schemas.py`.

**Typical flow:** `POST /api/search` → `POST /api/transcript` (with a `video_id` from search) → `POST /api/summary` (with the same `video_id`) → `POST /api/comparison` or `POST /api/assignment` (which read the saved summary).

---

## Screenshots

> _Add screenshots of the Dashboard, Search results, Summary view, and Papers RAG page here once the app is running locally._

- `docs/screenshots/dashboard.png`
- `docs/screenshots/search.png`
- `docs/screenshots/summary.png`
- `docs/screenshots/papers.png`

---

## Future Improvements

- Swap the filesystem-based history for a lightweight embedded database (e.g. SQLite) once artifact volume grows.
- Add streaming responses for summary/assignment generation so the UI can render tokens as they arrive.
- Support multi-file PDF upload with per-collection namespacing in LanceDB.
- Add authentication and per-user artifact scoping for multi-tenant deployments.
- Add automated tests (`pytest` for backend services, `vitest` + React Testing Library for frontend components).
- Add a `Dockerfile` / `docker-compose.yml` for one-command local spin-up of both services.

---

Built with FastAPI, React, LlamaIndex, LanceDB, and Google Gemini — no paid LLM APIs required.
